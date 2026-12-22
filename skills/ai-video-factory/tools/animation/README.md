# Motion checker

[Production desk](../../references/animated-comedy.md) · [Manual and sound checks](../../references/animated-comedy-qa.md) · [Example trace](example.jsonl)

Python 3.9+ standard library. Run from the skill root. No cloud, install, GPU or video upload. The input is renderer telemetry, not an MP4.

```sh
python -B tools/animation/test_motion.py
python -B tools/animation/check_motion.py tools/animation/example.jsonl
python -B tools/animation/check_motion.py trace.jsonl --fps 30 --size 1080 1920 --out motion.json
```

Export one JSON object per displayed frame. Use the continuous authored frame index, the actual cut ID and the same final camera used by the renderer. The example is a synthetic four-frame fixture with one moving orthographic camera and one cut. It demonstrates units and shape, not production motion.

| Field | Meaning |
|---|---|
| f, i, cut | Integer frame in order, shot ID changing on edits, optional readable shot name |
| camera, q | World XYZ with optional vertical FOV, and unit quaternion XYZW. Translation units must be consistent. |
| matrix | 16 numbers, column-major projection × view, required for stance. NDC maps to top-left image pixels. Account for final crops or reframes before testing. |
| actors | List of unique id objects. Set s to positive drawing scale in raster pixels per authored unit for arms. Positions are [x,y] in output raster space. |
| feet, anchors, planted | Parallel arrays of drawn contact points, world XYZ points and booleans. On each new true interval the first anchor is retained. maskLegs skips hidden feet. Omit planted for unknown stance. Supply separate heel/toe points for rolls. |
| arms | Each requires shoulder, elbow, wrist and palm points. Set poleSign to −1 for screen-left or +1 for screen-right on the tested front rig. Author the intended sign for other views or omit to skip the pole test. Optional maxWrist in degrees overrides the straight tangent criterion. |

**Output** gives frame counts, sample counts, per-shot camera maxima, minima of signed elbow distance, maximum plant discrepancy, residuals, skipped coverage and individual flags. A zero maximum with zero samples is unmeasured. Positions are differenced at the supplied FPS. Speeds, acceleration and jerk use first, second and third differences. Angular step uses twice acos of the absolute normalized quaternion dot. The review residual compares each step magnitude with its two neighbors. It cannot detect every change of rotation axis. Inspect composition, FOV and hero motion separately. Never use geometry alone to certify occlusion or acting.

Exit 0 means no flagged checks, including PARTIAL when a class is absent. Check the status, counts per shot and manual list. Exit 1 requests review. Exit 2 indicates malformed input or I/O failure. The tool does not approve a release. The tests cover camera compensation, retained anchors, missing actors, inverted bend and hand, malformed traces, sign-flipped quaternions, and replanting.
