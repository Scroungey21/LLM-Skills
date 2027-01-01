# Capture and edit

## Crop the video, preserve the game

Default to existing Windows gameplay. Keep the unedited source in place. Work only in a separate editorial folder. To remove a HUD, **crop the recorded video only**. No HUD switch, launch flag, game file edit, blur, mask, inpaint, replacement, decorative cover or recapture hack. Inspect the complete interval, including expanding alerts. Draw a safe rectangle just inside the last obstructed row or column. Use a fixed crop across a continuous take whenever possible. When movement is essential, hold the scale constant, limit travel, and inspect the background at every boundary. Never snap to the full frame for one frame between crops.

Example for a 1080 × 1920 frame with prompts ending at source row 336. A crop of 864 × 1536 starting at (108, 370) excludes the prompt and retains 9:16. Check every lane before using it. A narrow crop that cuts off the second driver fails. Use a different source take, two synchronized crops, or a square composition where width matters. Protect natural proportions. Do not imply separate times are simultaneous. Describe hands, positions or outcomes only if the new crop still shows them.

A visible button can be essential if a hire, price or selected strategy is the question. Isolate it by cropping the recorded frame for the shortest readable interval, then return to the action. The player’s physical dashboard or a marker in the world can stay if it carries information the viewer needs. Avoid persistent decorative interface graphics.

Use a large silhouette and readable short phrases. Test a bright frame and a dark one at about 360 px display width. As a starting point aim for roughly 20–30 px actual visible letter height there, then judge the font in motion. Preserve the focal point and action-safe space. Use the game's type and palette without copying navigation bars. An eye trace, a match on pick contact or a sound crossing the cut can move attention. Use one clear detail per beat, a moment to predict and a pause at the reveal. This helps a distractible viewer follow the action without constant flashing, zooms or bouncing text.

For an explanation, stay in the game first. Match two existing attempts or zoom into the relevant material. If the world must change, follow the [separate permission question](channel-plan.md). Use any approved copy only for its specific teaching shot. When a simple visual is essential, use one object, one change and a return to the same gameplay landmark. Keep the same scale, light, motion and timing.

## Check actual motion before editing

The default is ordinary, real-time gameplay. Let the viewer see decisions at the recorded speed. Preserve the camera, motion direction and audio continuity. Prefer a wider output if a portrait crop forces a chase or loses important hazards. No surprise rewinds, repeated zooms or cuts that simulate a different result. A deliberately chosen comparison or slow replay needs a clear label. Never use generated frames to replace missing proof.

1. Watch the source at its original cadence. Check the exact interval of any reported world shifts. Distinguish camera movement, light pulses or capture defects from crop motion and UI bands. Check real-time playback against individual frames. A successful container check says nothing about visual comfort.
2. Compare the same timestamps in the source, clean edit and delivery encode. Check 0.5 seconds either side of every cut, zoom and caption. Look at the horizon and a stationary landmark as well as the character. Check frame order, duplicates, jumps, brightness spikes and erratic changes in scale.
3. Run [the motion scan](motion.md) with a comparable source when possible. These are review candidates. If a source has an abrupt change inside a shot, choose a continuous part or ask for another approved take. Never quietly smooth away an intentional movement, mask a game issue or imply a repaired camera is the player’s normal view.
4. For the earlier Echo edit, the crop reset at frames 228 and 581, with a new camera at 582. Reject such one-frame flashes. In the Bo edit, a moving crop amplified near-static background travel to 247 pixels. Avoid following a worker that aggressively. The Deep Frontier crew can be seen at full speed in one wide take. The developer does not need a puzzle to explain the ropes.

## Plan the proof

Write a shot list that an unfamiliar teammate can shoot. Record the input, condition, camera, footage origin, thing to watch and useful in/out points. Choose an opening that is understandable before a viewer reads the title. Keep capture handles on both sides of a contact. Look for a clean full take without narration, music or added graphics. Save the original aspect ratio even if the release is vertical.

| Shot | Source and control | Visible evidence | Sound and words |
|---|---|---|---|
| A | Normal play or identified replay | Problem in a single stable view | Hear the impact. Name the decision. |
| B | Same setup with one changed input | The cause becomes obvious | Pull back music if it hides the cue. Leave space after the reveal. |
| C | Uninterrupted payoff | What the player can do with the rule | End on action or ask one answerable question. |

This is a possible sequence. A single continuous take can replace all three.

## Explain inside the world

- Track the thing that matters. Repeat a tire trail in the asphalt, an ore glint at a struck cell, the existing focus ring on a selected unit or a change in the rhythm of a machine. Preserve the focal object's position across cuts. If a label is needed, borrow the material, contrast and movement timing of the actual interface. Keep added diagnostics clearly editorial.
- Start a small motion from its physical cause. A marker can compress on contact, overshoot once, settle, and disappear after recognition. Test at normal speed. Repeated bounce on unrelated words competes with the mechanic.
- Only use a match cut for an owner-approved A/B. Use a split screen only when both subjects are legible at phone size. For a portrait crop of a wide racer, preserve the horizon, approach and car. Prefer another existing angle when side hazards disappear. For a vertical digger, preserve pick contact and the changing surface.
- A close-up needs a spatial anchor. Show the lane before the wheel, or the shaft before the pick. Do not cover the key frame with subtitles. Keep captions in short spoken units, with stable placement and a shadow or keyline sampled from the environment. Check on bright and dark frames under current player controls.
- Keep the location sound present. For an engine, match load changes to the turn. For a miner, retain onset, debris and the short silence before the next strike. Reduce ambience under quiet speech. Compare stereo, mono and a phone speaker if available. Keep a sound-off version readable. Record what was actually heard and flag playback checks still pending.
- Native gameplay, staged in-engine action, a recorded replay, a mock-up and a pre-render are different evidence. State which was used. A debug camera, cut between two states, or illustrative diagram cannot establish real-time performance. Never present added indicators as a shipped control.

## Review in this order

1. Watch once muted at phone size. At each cut point, can a new viewer tell what to watch and what changed? Remove any shot that only repeats an adjective.
2. Listen without watching. Do the lines predict, question or clarify, and is a short transient audible exactly where it matters? Avoid a score that smears the timing being taught.
3. Scrub the contact and the first readable frame. Check labels, occlusion, scaling, stutter, changed controls, missing credits and unintended spoilers. Review the last frame against the first. A hard stop can be better than a false loop.
4. Open the exported file. Check stream count, geometry, aspect ratio, frame pacing, caption collisions, clipping, title and destination. Test links as a viewer when available. Note devices, edits, rights and disclosures still pending.

**Useful edit note** — “At 0:08 the label covers the pick when the second miner hits. Move it above the rope and replay that second without audio.” Avoid calling a video AI-made because it has yellow type. Point to the repeated staging, generic narration, timing error or inconsistent material people can actually change.

**Protect a first viewing.** For a guess or mystery, check the title, opening still, filenames shown to viewers, chapter labels, visible captions and the surrounding review page. Keep the answer out of them until the player has a fair chance. On a private review page put the time-coded breakdown and revealing thumbnails behind a clearly marked disclosure. Let the owner switch sound at the same frame.

## Optional cut check

For a timed handoff, run `python scripts/check_cut.py cut.json [render.mp4]` from the skill root. A JSON document needs a positive duration and a shots list. A shot is a time interval, a source label, the viewer's question or evidence, and optionally a time when the action proves it. Use seconds. The proof time is absolute on the exported timeline. For example, if a three-second preview opens on the return of the ghost at source frame 618 in a 30 fps replay, record source frames 618–707 and timeline 0–3. A reveal at source frame 645 is at export time 0.90. Include an optional `take` field to disambiguate reused frame numbers and note the original frame range for an edit or replay. Check that audio covers the intended moments even when the file has a valid audio track. Give editorial overlays their own field notes, separate from the underlying shots. Overlaps may be deliberate dissolves. Missing time or a large export mismatch needs review.

```json
{"duration": 7, "shots": [
  {"start": 0, "end": 3, "source": "play", "evidence": "The car approaches the fork", "proof": 2.4},
  {"start": 3, "end": 7, "source": "replay", "evidence": "The outside wheel crosses the stripe", "proof": 4.8}
]}
```

Use `play`, `replay`, `staged`, `render`, `concept`, or `other` with a note. A missing movie argument checks the plan alone. An optional `aspect` such as `9:16` and `audio` boolean can assert the desired export. A pass checks timing and technical metadata only.
