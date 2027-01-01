# Motion review for existing recordings

Run the check against a local recording before approving a clip. It reads video and prints JSON to standard output. It does not inspect audio, launch a game, save frames, change a file or repair an edit. It uses Python 3, NumPy and OpenCV with SIFT and a video decoder. The opencv-python and opencv-python-headless distributions both work when the decoder supports the input.

~~~powershell
python -B scripts/motion_qc.py "cut.mp4"
python -B scripts/motion_qc.py "cut.mp4" --reference "uncropped.mp4"
python -B tests/motion_smoke.py
~~~

Start with the single-file pass. If the original and edit match frame for frame, use the slower reference pass to distinguish an abrupt crop change from movement already in the shot. This requires the same starting frame, frame count, frame rate and aspect ratio. Do not use the reference comparison across a trim, retime, changed shot order or unrelated take.

Read each candidate with about half a second of context on both sides at normal speed. Step through the nearby frames when an angle changes twice in quick succession. Frame indexes start at zero. The timestamp is the first affected picture, using decoder timestamps when available and nominal frame rate as a fallback.

| Signal | Review question |
|---|---|
| possible_framing_pop | Did the edit suddenly jump in scale, position or angle, or was an object moving toward the lens? |
| framing_change_vs_reference | Does this frame change how the same source is cropped? Check zoom_before, zoom_after and registered_frames. Missing matches leave gaps. |
| one_frame_between_steps, one_frame_return | Is one picture stranded between two transitions, or does the view jump away and immediately return? |
| duplicate_or_hold | Is this near-identical picture or held range intentional? |
| brightness_step, one_frame_brightness_spike | Does a flash, effect, cut or HUD cause a distracting brightness change? |
| cut_or_large_step | Does this large image change match a planned cut? |

These signals are candidates. A deliberate cut, rapid motion, hard lighting change, textureless scene, static overlay or animated effect can trigger or hide a change. The detector scales luma to at most 384 pixels on the long edge. Near-holds use a mean absolute difference of at most 0.08 in 8-bit units. Direct motion estimates look for abrupt onsets with at least 7.5% apparent zoom or center shift, or six degrees of roll. The reference check compares successive source-to-edit mappings for at least 5.5% scale change or 5% center shift. A brightness step changes the whole-frame mean by at least 12 codes or the top-quarter mean by at least 24. The one-frame spike check looks for opposite steps of at least seven codes.

A clean report cannot establish camera authenticity, smooth hardware playback, frame-perfect sync or photosensitive safety. Check reported decode counts, registration coverage and the actual clip. Preserve the approved footage and verify fresh exports separately.
