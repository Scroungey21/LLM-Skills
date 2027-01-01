"""Check an editorial shot list. Usage: python check_cut.py cut.json [movie]"""
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

def number(v):
    return type(v) in (int, float) and math.isfinite(v)

def review(plan, movie=None):
    issues, notes = [], []
    if not isinstance(plan, dict):
        return ["Expected an object"], notes
    duration = plan.get("duration")
    shots = plan.get("shots")
    if not number(duration) or duration <= 0 or not isinstance(shots, list) or not shots:
        return ["Provide a positive duration and a nonempty shots array"], notes
    aspect = plan.get("aspect")
    if "audio" in plan and type(plan["audio"]) is not bool:
        issues.append("Use a boolean for audio")
    if aspect is not None:
        try:
            x, y = map(int, aspect.split(":"))
            if min(x, y) <= 0:
                raise ValueError()
            aspect = x / y
        except (ValueError, AttributeError, OverflowError):
            issues.append("Use a positive aspect such as 9:16")
            aspect = None
    cursor, previous = 0, -1
    for n, shot in enumerate(shots, 1):
        tag = f"Shot {n}"
        if not isinstance(shot, dict):
            issues.append(f"{tag} must be an object")
            continue
        a, b = shot.get("start"), shot.get("end")
        if not number(a) or not number(b) or not 0 <= a < b <= duration:
            issues.append(f"{tag} has invalid time bounds")
            continue
        if a < previous:
            issues.append(f"{tag} starts out of order")
        if a > cursor + .001:
            issues.append(f"Uncovered time {cursor:g} to {a:g}")
        elif a < cursor - .001:
            notes.append(f"{tag} overlaps. Confirm the transition.")
        cursor, previous = max(cursor, b), a
        if not isinstance(shot.get("evidence"), str) or not shot["evidence"].strip():
            issues.append(f"{tag} needs evidence")
        if shot.get("source") not in ("play","replay","staged","render","concept","other"):
            issues.append(f"{tag} needs a source type")
        if shot.get("source") == "other" and not str(shot.get("note") or "").strip():
            issues.append(f"{tag} must explain its source in note")
        if shot.get("source") in ("concept","render","staged","replay"):
            notes.append(f"{tag} uses {shot['source']}. Check labels and claims.")
        if "proof" in shot and (not number(shot["proof"]) or not a <= shot["proof"] < b):
            issues.append(f"{tag} proof outside shot")
    if abs(cursor-duration)>.001:
        issues.append("The ending is uncovered")
    if movie:
        path = Path(movie).resolve(strict=True)
        if not path.is_file():
            raise ValueError("Expected a local movie")
        cmd = ["ffprobe","-v","error","-protocol_whitelist","file","-of","json",
               "-show_entries","format=duration:stream=codec_type,width,height,avg_frame_rate,duration,display_aspect_ratio",str(path)]
        meta = json.loads(subprocess.check_output(cmd,timeout=30))
        streams = meta["streams"]
        v = next((s for s in streams if s.get("codec_type")=="video"),None)
        if not v:
            return issues+["No video stream"], notes
        fps = float(Fraction(v["avg_frame_rate"]))
        seconds = float(v.get("duration") or meta["format"]["duration"])
        if fps <= 0 or not math.isfinite(seconds) or abs(seconds-duration)>max(.04,1.1/fps):
            issues.append("Export and plan duration differ")
        dar = v.get("display_aspect_ratio","")
        ratio = float(Fraction(dar.replace(":","/"))) if ":" in dar else v["width"]/v["height"]
        if aspect and abs(ratio/aspect-1)>.01:
            issues.append("Unexpected display aspect ratio")
        sound = any(s.get("codec_type")=="audio" for s in streams)
        if "audio" in plan and plan["audio"]!=sound:
            issues.append("Audio track presence differs from plan")
        notes.append(f"{v['width']}x{v['height']}  {fps:.3f} fps  {seconds:.3f} s  audio={sound}")
    return issues, notes

def main():
    if len(sys.argv) not in (2,3):
        print(__doc__)
        return 2
    try:
        plan=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        issues, notes=review(plan,sys.argv[2] if len(sys.argv)==3 else None)
    except (KeyError, ValueError, TypeError, OverflowError, ZeroDivisionError, OSError, subprocess.SubprocessError) as e:
        print("Could not verify",e)
        return 2
    print(*notes,sep="\n")
    for issue in issues:
        print("FAIL",issue)
    if not issues:
        print("Timing checks passed. Manual review still required.")
    return int(bool(issues))

if __name__ == "__main__":
    raise SystemExit(main())
