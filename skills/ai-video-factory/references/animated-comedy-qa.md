# Animated comedy QA

[Production desk](animated-comedy.md) · [Visual method](../styles/2-5d-comedy/STYLE.md) · [Reproducible checks](../tools/animation/README.md) · [Evidence and limits](animated-comedy-research.md)

Apply to the chosen scope. A blocking failure means fix and re-render the affected section plus both boundaries, then repeat the check. A review flag calls for a recorded decision. Use **unmeasured** for a missing test and **out of view** for a genuinely hidden contact. Release approval is separate.

## Watch in four passes

1. **Mute at phone size.** Inspect frame 0, 0.5, 1 and 3 seconds with no title card or context. Record what a viewer can actually see. For these openings, require one identifiable physical problem or compelling question by one second. No cut quota. If the failure reads only on the soundtrack, reblock. Do not reveal the solution prematurely.
2. **Sound only.** Identify a point of view, change of mind and final stress. Check for a clipped attack, accumulated dead air, repetitive swearing, fake space or a score telegraphing the twist. Use a mono fold and low-volume speaker check where available. Label the listening method actually used.
3. **Picture in motion.** Play at 1×, then step contact ±3 frames, the highest within-shot change, every turn and both sides of each cut. Review every pose at start, midpoint and end. Scrub the hand, eyes and object backward. Detect a prop that appears already held, hands changing sides, reversed screen direction, waistband gaps and a reaction preceding the cause. If a jump is elapsed time, the changed state must be legible.
4. **Final encode.** Decode the whole file with errors fatal. Verify dimensions, color appearance, frame count, rate, stream duration, channels, audio peaks, loudness, first consonant, last syllable and the actual delivered cover frame. Compare with the timeline at each edit. Check subtitles, platform overlays, source rights, disclosures and consent for a release. Clean comparison excerpts can omit burned captions.

## What to measure

| Check | How to obtain evidence | Action |
|---|---|---|
| Camera | Split by actual cut ID. Sample position and orientation at every frame. Normalize quaternion sign, inspect velocity, acceleration and jerk in world units per second, and screen displacement of the hero. | A local change of step angle over 0.1° draws review at 30 fps. Never treat total pan angle as that residual. Also inspect an angular reversal at constant speed by eye. Intentional cuts reset history. |
| Contact | During stance, save a world point at touchdown. Reproject it with each frame's view-projection matrix and compare the drawn contact. For feet that roll, use separate heel and toe windows. | Review at 2 px or more at width 1080. Scale the pixel threshold by width. Re-solve pelvis or foot until locked. A tracer reading its own projection tests consistency only. Verify the rendered shoe against floor detail. |
| Arms | Check signed shoulder–palm chord distance to the elbow for the authored pole. Measure forearm-to-palm angle and expected palm offset. Review load and release at actual screen scale. | Reject a reversed bend, detached hand, needle forearm, or reach beyond the rig. A negative determinant alone is meaningless without the intended side. In this rig the direction tolerance is 1° unless a pose explicitly articulates the wrist. |
| Profile and face | Capture the neutral head mask without hair, measure its own ratio, then audit transform scale and shear through turns. Check final pixels with hair, accessories, brows, lids, pupils and mouth included. | Reject squash relative to approved art or facial collisions. Cut A has a 97:91 base oval. A successful transform test cannot certify expression clearance. A head behind a foreground object needs the occlusion checked separately. |
| Rim | Compare same pose, lighting and exposure, with and without the edge. Use linear-light luminance 0.2126 R + 0.7152 G + 0.0722 B. Use the silhouette area only. Inspect the graded image against its actual background. | Record metric, region and sample count. Positive edge contribution can still be too bright. Fix a halo, absent light motivation, a blown cheek or flicker. Do not transfer an adjacent-cheek ratio to a paired difference. |
| Continuity | Log contact owner, hand, pose, location, screen direction, power state and sound tail on frames N−1 and N at a cut. | Block a teleport. Bridge a changed state with visible release, an insert, or an unambiguous time jump. |
| Asset fit | Render the exact lens, lighting, pose and prop task. Compare with the versioned source and a proof image. | Reject wrong pivot, clipping, protrusions, ambiguous labels at phone size, mismatched scale, insufficient clearance or uncertain rights. Save revisions separately and rerun affected proofs. |

## Sound

Keep dialogue, ambience, foley and music separate through approval. For this channel use existing licensed recordings for every non-speech cue. Verify the local hash against its manifest. Save exact recording offset, length, fades and credited license. Place physical actions on the contact frame, adjusting for any lead-in in the recording. At 48 kHz and 30 fps there are 1,600 samples per frame. For fractional rates use absolute time conversion to avoid cumulative drift.

| Situation | Mix decision |
|---|---|
| Restaurant | Quiet crowd and street maintain location. Use a small spoon or glass cue on the count. Let jazz drop away for the insult, then return for the menu reversal. Give each carton a different paper attack. |
| Vending | Keep platform space and the machine distinct. Allow the second contact and the spoken reversal to lead. Do not change the audio while comparing opening order. |
| Bedroom | Filter rain behind glass. Keep the motor under the ride, then stop it on arrival. A single recorded glass ping can sell the ridiculous elevator. Leave the outlet explanation open. |
| Close or boxy voice | First audition the untreated stem. Remove unnecessary room effects, proximity boost and competing low mids. Compare at matched level. Preserve breath and consonants. Do not add room reverb to the narrator to match a character's location. |

For these proofs the starting range was around −16 to −15 LUFS integrated after encoding, peak no higher than −2 dBTP and voice at least 10 LU over the combined background when each is measured separately. These are internal screening choices. Use channel delivery specs at release. Averages do not catch one mask on a quiet word. Listen to the actual encoded mix around each cue, including the first and last 250 ms.

```sh
ffprobe -v error -show_streams -of json cut.mp4
ffmpeg -v error -xerror -i cut.mp4 -f null -
ffmpeg -hide_banner -nostats -i cut.mp4 -vn -af ebur128=peak=true:framelog=verbose -f null -
ffmpeg -v error -i cut.mp4 -map 0:a -c copy -f hash -
```

Use 0:v instead of 0:a for picture identity. Packet hashes check exact copies. A remux with different packetization may require decoded sample comparison. A product that decodes without errors still needs editorial review.
