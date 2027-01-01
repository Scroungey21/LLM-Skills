#!/usr/bin/env python3
"""Review local footage for abrupt changes. Read-only, CPU only, JSON on stdout."""
import argparse
import json
import math
from pathlib import Path

import cv2 as cv
import numpy as np


def open_clip(path):
    if not path.is_file():
        raise ValueError("Expected a local video file")
    cap = cv.VideoCapture(str(path.resolve()))
    fps = cap.get(cv.CAP_PROP_FPS)
    if not cap.isOpened() or not math.isfinite(fps) or fps <= 0:
        cap.release()
        raise ValueError("Could not decode video and frame rate")
    return cap, fps


def gray(image):
    h, w = image.shape[:2]
    scale = min(1.0, 384 / max(h, w))
    if scale < 1:
        image = cv.resize(image, (round(w * scale), round(h * scale)), interpolation=cv.INTER_AREA)
    return cv.cvtColor(image, cv.COLOR_BGR2GRAY)


def transform(a, b, detector):
    """Fit a similarity transform. Return zoom, relative center shift, angle and support."""
    fa, da = detector.detectAndCompute(a, None)
    fb, db = detector.detectAndCompute(b, None)
    if da is None or db is None or len(db) < 2:
        return None
    pairs = [m for m, n in cv.BFMatcher().knnMatch(da, db, k=2)
             if m.distance < 0.75 * n.distance]
    if len(pairs) < 9:
        return None
    x = np.float32([fa[m.queryIdx].pt for m in pairs])
    y = np.float32([fb[m.trainIdx].pt for m in pairs])
    mat, ok = cv.estimateAffinePartial2D(x, y, ransacReprojThreshold=2.5)
    if mat is None or ok.sum() < max(9, len(pairs) * .30):
        return None
    size = np.array(a.shape[::-1], float)
    if np.max(np.ptp(x[ok.ravel() == 1], axis=0) / size) < .20:
        return None
    center = size / 2
    shift = (mat[:, :2] @ center + mat[:, 2] - center) / size
    zoom = np.linalg.norm(mat[:, 0])
    if not .35 < zoom < 3:
        return None
    return np.array([zoom, *shift, math.degrees(math.atan2(mat[1, 0], mat[0, 0])), ok.sum()])


def sample(cap, fps, ref):
    detector = cv.SIFT_create(nfeatures=450, contrastThreshold=.03)
    rows, previous, earlier = [], None, None
    while True:
        success, raw = cap.read()
        if not success:
            break
        i = len(rows)
        frame = gray(raw)
        stamp = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
        if not math.isfinite(stamp) or stamp < 0 or (rows and stamp <= rows[-1]['s']):
            stamp = i / fps
        row = dict(s=stamp, y=float(frame.mean()), top=float(frame[:len(frame)//4].mean()),
                   step=0., across=0., motion=None, relative=None)
        if previous is not None:
            if previous.shape != frame.shape:
                raise ValueError("Frame dimensions change mid-stream")
            row['step'] = cv.mean(cv.absdiff(frame, previous))[0]
            if earlier is not None:
                row['across'] = cv.mean(cv.absdiff(frame, earlier))[0]
            recent = np.median([v['step'] for v in rows[-10:]])
            if row['step'] >= max(5., 1.30 * recent):
                # Comparing the middle first reduces bias from fixed titles and HUDs.
                band = slice(len(frame) // 5, round(len(frame) * .73))
                row['motion'] = transform(previous[band], frame[band], detector)
                if row['motion'] is None:
                    row['motion'] = transform(previous, frame, detector)
        if ref is not None:
            ok, raw_ref = ref.read()
            if not ok:
                raise ValueError("Reference ends before the video")
            aligned = gray(raw_ref)
            if aligned.shape != frame.shape:
                raise ValueError("Reference must have matching framing dimensions")
            row['relative'] = transform(aligned, frame, detector)
        rows.append(row)
        earlier, previous = previous, frame
    if len(rows) < 2 or (ref is not None and ref.read()[0]):
        raise ValueError("Insufficient pictures or mismatched reference length")
    return rows


def review(rows, fps):
    steps = np.array([x['step'] for x in rows])
    radius = max(5, round(.3 * fps))
    typical = [np.median(steps[max(1, i-radius):i+radius+1]) for i in range(len(rows))]
    big = steps > np.maximum(6., 1.70 * np.asarray(typical))
    events = []
    for i in range(1, len(rows)):
        prev, cur = rows[i-1:i+1]
        dy = cur['y'] - prev['y']
        top = cur['top'] - prev['top']
        flags, details = [], {}
        if steps[i] <= .08:
            if events and events[-1]['flags'] == ['duplicate_or_hold'] and steps[i-1] <= .08:
                events[-1].update(last_frame=i, last_seconds=round(cur['s'], 4))
                continue
            flags.append('duplicate_or_hold')
        if abs(dy) >= 12 or abs(top) >= 24:
            flags.append('brightness_step')
        if i + 1 < len(rows):
            nxt = rows[i+1]
            if dy * (nxt['y'] - cur['y']) < 0 and min(abs(dy), abs(nxt['y']-cur['y'])) >= 7:
                flags.append('one_frame_brightness_spike')
            if big[i] and big[i+1]:
                if nxt['across'] < .76 * min(steps[i], steps[i+1]):
                    flags.append('one_frame_return')
                elif not big[i-1] and (i+2 == len(rows) or not big[i+2]):
                    flags.append('one_frame_between_steps')
        # Sustained camera moves and objects approaching the lens can produce
        # large steps for many frames. Prefer abrupt onsets for the heuristic.
        onset = i == 1 or steps[i] > 1.35 * max(2., steps[i-1])
        motion = cur['motion']
        if onset and motion is not None and (abs(motion[0]-1) >= .075 or
                                   np.max(abs(motion[1:3])) >= .075 or abs(motion[3]) >= 6):
            flags.append('possible_framing_pop')
            details.update(apparent_zoom_ratio=round(float(motion[0]), 4),
                           feature_inliers=int(motion[4]))
        a, b = prev['relative'], cur['relative']
        if a is not None and b is not None and (abs(b[0]/a[0]-1) >= .055 or
                                                np.max(abs(b[1:3] - a[1:3])) >= .05):
            flags.append('framing_change_vs_reference')
            details.update(zoom_before=round(float(a[0]), 4), zoom_after=round(float(b[0]), 4),
                           reference_inliers=int(min(a[4], b[4])))
        if big[i] and onset and (steps[i] >= 15 or steps[i] > max(6, 3*typical[i])):
            flags.append('cut_or_large_step')
        if flags:
            events.append(dict(frame=i, seconds=round(cur['s'], 4), flags=flags,
                               luma_step=round(float(dy), 2), top_step=round(float(top), 2),
                               mean_absolute_change=round(float(steps[i]), 2), **details))
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('--reference', type=Path, help='same-start, same-frame-rate original before crop')
    args = parser.parse_args()
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    cv.setRNGSeed(10)
    opened = []
    try:
        cap, fps = open_clip(args.video)
        opened.append(cap)
        ref = None
        if args.reference:
            ref, ref_fps = open_clip(args.reference)
            opened.append(ref)
            if abs(fps-ref_fps) > .001:
                raise ValueError("Mismatched frame rates")
        rows = sample(cap, fps, ref)
        declared = int(cap.get(cv.CAP_PROP_FRAME_COUNT))
        events = review(rows, fps)
        report = dict(file=args.video.name, fps=round(fps, 6), decoded_frames=len(rows),
                      container_frames=declared, events=events,
                      note="Review candidates only. Cuts, effects and held shots can be intentional.")
        if declared > 0 and declared != len(rows):
            report['warning'] = 'Container and decoded frame counts differ. Check for a partial decode.'
        if ref is not None:
            report['registered_frames'] = sum(r['relative'] is not None for r in rows)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (ValueError, cv.error) as error:
        parser.error(str(error))
    finally:
        for video in opened:
            video.release()


if __name__ == '__main__':
    main()


