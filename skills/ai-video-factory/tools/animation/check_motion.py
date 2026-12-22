"""Review a shot-by-shot drawing-space animation trace with the Python standard library."""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path


def project(matrix, xyz, size):
    """Project a world point using the column-major projection times view matrix."""
    if len(matrix) != 16 or len(xyz) != 3:
        raise ValueError("Expected 16 matrix and 3 anchor values")
    p = [sum(matrix[4*j+i]*v for j, v in enumerate([*xyz, 1])) for i in range(4)]
    if p[3] <= 0:
        raise ValueError("Planted point behind camera")
    return [0.5*size[0]*(1+p[0]/p[3]), 0.5*size[1]*(1-p[1]/p[3])]


def measure(rows, size=(1080, 1920), fps=30):
    """Audit continuity, camera motion, contact and front-view arms. Missing coverage is explicit."""
    if not rows or min(*size, fps) <= 0:
        raise ValueError("Need at least one frame, positive FPS and raster size")
    flagged, shots, counts = [], [], Counter()
    limits = dict(projectionPx=2*size[0]/1080, wristDegrees=1, isolatedAngularStepDeg=.1)
    for j, row in enumerate(rows):
        f = row["f"]
        if type(f) is not int or f != rows[0]["f"] + j:
            raise ValueError(f"Missing or reordered frame at index {j}")
        if not j or row["i"] != rows[j-1]["i"]:
            shot = dict(id=row["i"], name=row.get("cut", ""), first=f, last=f, maxAnchorPx=0.,
                        maxWristDegrees=0., minInward=None, maxSpeed=0., maxAccel=0.,
                        maxJerk=0., maxAngleStep=0., maxAngularResidual=0., counts=Counter())
            shots.append(shot)
            plants, angles, previous, velocity, accel, quat = {}, [], None, None, None, None
        shot["last"] = f

        def mark(kind, **data):
            flagged.append(dict(frame=f, shot=row["i"], kind=kind, **data))

        def count(k):
            counts[k] += 1
            shot["counts"][k] += 1

        def peak(k, value):
            shot[k] = max(shot[k], round(value, 7))

        p = row["camera"][:3]
        q = row["q"]
        if len(p) != 3 or len(q) != 4 or abs(math.hypot(*q)-1) > .001:
            raise ValueError(f"Invalid camera or quaternion on frame {f}")
        if previous is not None:
            count("cameraSteps")
            v = [(x-y)*fps for x, y in zip(p, previous)]
            peak("maxSpeed", math.hypot(*v))
            if velocity is not None:
                a = [(x-y)*fps for x, y in zip(v, velocity)]
                peak("maxAccel", math.hypot(*a))
                if accel is not None:
                    peak("maxJerk", math.dist(a, accel)*fps)
                accel = a
            velocity = v
            dot = abs(sum(x*y for x, y in zip(q, quat))) / (math.hypot(*q)*math.hypot(*quat))
            angle = math.degrees(2*math.acos(min(1., dot)))
            angles.append(angle)
            peak("maxAngleStep", angle)
            if len(angles) >= 3:
                residual = abs(angles[-2] - (angles[-3]+angles[-1])/2)
                peak("maxAngularResidual", residual)
                if residual > limits["isolatedAngularStepDeg"]:
                    flagged.append(dict(frame=f-1, shot=row["i"], kind="inspect_rotation",
                                        residual=round(residual, 4)))
        previous, quat = p, q
        active, actor_ids = set(), set()
        for actor in row.get("actors", []):
            aid = actor["id"]
            if aid in actor_ids:
                raise ValueError(f"Duplicate actor on frame {f}")
            actor_ids.add(aid)
            feet = actor.get("feet", [])
            stance = actor.get("planted", [False]*len(feet))
            if len(feet) != len(stance):
                raise ValueError("One planted flag per foot required")
            for i, foot in enumerate(feet):
                if actor.get("maskLegs") or not stance[i] or not all(0 <= v < b for v, b in zip(foot, size)):
                    count("feetSkipped")
                    continue
                key = (aid, i)
                active.add(key)
                point = plants.setdefault(key, actor["anchors"][i])
                error = math.dist(project(row["matrix"], point, size), foot)
                peak("maxAnchorPx", error)
                count("plantedSamples")
                if error >= limits["projectionPx"]:
                    mark("foot_slide", actor=aid, foot=i, px=round(error, 4))
            for i, arm in enumerate(actor.get("arms", [])):
                a, e, w, t = (arm[k] for k in ("shoulder", "elbow", "wrist", "palm"))
                unit = actor["s"]
                if unit <= 0 or min(math.dist(a, e), math.dist(e, w), math.dist(w, t), math.dist(a, t)) < 1e-6:
                    mark("degenerate_arm", actor=aid, arm=i)
                    continue
                count("arms")
                fore = math.atan2(w[1]-e[1], w[0]-e[0])
                palm = math.atan2(t[1]-w[1], t[0]-w[0])
                angle = abs(math.degrees(math.remainder(palm-fore, 2*math.pi)))
                peak("maxWristDegrees", angle)
                if angle > arm.get("maxWrist", limits["wristDegrees"]):
                    mark("wrist", actor=aid, arm=i, deg=round(angle, 4))
                side = arm.get("poleSign")
                if side is None:
                    count("polesSkipped")
                    continue
                if side not in (-1, 1):
                    raise ValueError("poleSign must be -1 or 1")
                pole = side*((t[0]-a[0])*(e[1]-a[1])-(t[1]-a[1])*(e[0]-a[0]))/(math.dist(a, t)*unit)
                count("poles")
                shot["minInward"] = round(min(pole, shot["minInward"] if shot["minInward"] is not None else pole), 5)
                if pole < -.001:
                    mark("reversed_elbow", actor=aid, arm=i, pole=round(pole, 4))
        plants = {k: v for k, v in plants.items() if k in active}
    needed = ("cameraSteps", "arms", "poles", "plantedSamples")
    missing = [k for k in needed if not counts[k]]
    return dict(status="REVIEW" if flagged else "PARTIAL" if missing else "CHECKED",
                frames=len(rows), raster=size, fps=fps, limits=limits, counts=counts, unmeasured=missing,
                manual=["occlusion", "eyes and mouth", "head silhouette", "rim", "contact and cut continuity", "sound"],
                flags=flagged, shots=shots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--size", type=int, nargs=2, default=[1080, 1920])
    parser.add_argument("--fps", type=float, default=30)
    args = parser.parse_args()
    try:
        rows = [json.loads(s) for s in args.trace.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
        json.dumps(rows, allow_nan=False)
        result = measure(rows, args.size, args.fps)
        data = json.dumps(result, indent=2, allow_nan=False)
        if args.out:
            args.out.write_text(data+"\n", encoding="utf-8")
            print(result["status"], result["frames"], "frames", len(result["flags"]), "flags", result["counts"])
        else:
            print(data)
        return 1 if result["flags"] else 0
    except (ValueError, OSError, TypeError, IndexError, KeyError, ArithmeticError) as exc:
        print("Invalid trace:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
