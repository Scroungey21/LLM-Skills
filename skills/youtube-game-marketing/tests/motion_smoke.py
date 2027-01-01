"""Read-only smoke check against provided or already recorded gameplay files."""
import argparse
import collections
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from motion_qc import review


def check_metrics():
    # Exercise thresholds on numeric measurements. No video synthesis or encoding.
    rows = [dict(s=i/30, y=70, top=70, step=4, across=5, motion=None, relative=None)
            for i in range(36)]
    rows[6]['step'] = rows[7]['step'] = 0
    rows[21].update(y=100, top=100, step=30)
    rows[22].update(step=30, across=1)
    found = {e['frame']: e for e in review(rows, 30)}
    assert found[6]['flags'] == ['duplicate_or_hold'] and found[6]['last_frame'] == 7
    assert {'one_frame_return', 'one_frame_brightness_spike', 'brightness_step'} <= set(found[21]['flags'])
    print('PASS  Held frame range, one-frame return, brightness step and spike')


def analyze(src, reference):
    cmd = [sys.executable, '-B', str(Path(__file__).resolve().parents[1]/'scripts/motion_qc.py'), src]
    if reference:
        cmd += ['--reference', reference]
    data = json.loads(subprocess.check_output(cmd, text=True))
    counts = collections.Counter(flag for e in data['events'] for flag in e['flags'])
    print(f"READ  {data['decoded_frames']} frames, {data['fps']:g} fps, {dict(counts)}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recording', nargs='?', help='optional local recording')
    parser.add_argument('--reference', help='same-timeline source')
    parser.add_argument('--expect', nargs='+', type=int, default=[], help='framing change indexes, zero based')
    args = parser.parse_args()
    check_metrics()
    if not args.recording:
        if args.reference or args.expect:
            parser.error('a recording is required for --expect or --reference')
        return
    report = analyze(args.recording, args.reference)
    for i in args.expect:
        event = next((e for e in report['events'] if e['frame'] == i), None)
        key = 'framing_change_vs_reference' if args.reference else 'possible_framing_pop'
        if event is None or key not in event['flags']:
            raise SystemExit(f'Expected {key} at frame {i}')
        print(f"PASS  {i} ({event['seconds']:.4f}s) {key}")


if __name__ == '__main__':
    main()
