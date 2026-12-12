# The logic and entertainment gate

Each second of the video has to make sense and has to earn its place. One illogical second (a
switch that turns into a chair, cars melting through each other) reads as careless AI output and
sinks the whole video, however good the texture. Run the gate three times:

| Pass | On what | When |
|---|---|---|
| 1 | The per-second script and shot plan | Before any spend, shown with the plan |
| 2 | Each keyframe, prompt and generated clip, second by second | Before anything goes into the edit |
| 3 | The final cut, second by second at full size | Before handing it over |

## How: the plain-sentence log

Write `<work>/logic.md`: one plain sentence per second saying what happens on screen, the way you
would tell a friend ("12 s: the boy flips the switch and the switch becomes a chair"). Read the log
aloud in your head. **A sentence that sounds absurd fails the logic rules; a sentence that adds
nothing fails the entertainment rules.** Then check each second against both lists below and
record pass, fail and the fix. In pass 3, write the log from the rendered frames (extract at 2 fps
or more, and more around each move), never from the plan.

## Logic rules

1. **Persistence.** Everything that exists keeps existing and stays where it was. Entrances and exits are visible. Nothing re-spawns.
2. **No morphs.** One object never turns into another. A change of place is a cut or a visible move. A video model's flash transition is allowed only when the story itself is a transformation.
3. **Cause before effect.** Each change has a visible cause in the same second or the one before.
4. **The world's physics hold.** Cars don't pass through cars. Lanes don't dissolve. Liquids fall. People hold props the way people do. Counts stay right (three thieves stay three, and someone drives).
5. **Measured metaphors stay measured.** If size, height or count stands for a number, it is proportional, it is the same in each shot, and it changes only when the story says the number changed.
6. **Words equal picture, in the same second.** Each noun and number spoken or captioned is on screen, on the thing it describes. A counter never disagrees with its caption.
7. **The camera has a reason.** It moves only to answer what the story just raised and holds while information lands. A real crew could put it there.
8. **Identity holds.** The hero has the same face, clothes and colour in each shot.
9. **Time and light.** Time of day changes only with a cue. Each location has one light source.
10. **Text is ours.** Models draw no text, numbers or logos. Everything readable comes from `build.py` or code.

## Entertainment rules

1. **Something new every 2 to 3 seconds**: a number, a reveal or a visible change. No second where nothing was learned and nothing moved.
2. **Each beat opens or pays off a question.** List the open loops with plant and payoff times, and pay each one.
3. **Escalate.** Each rung beats the last: a bigger number, bigger stakes, or closer to the viewer's life.
4. **Put the viewer in it**: second person ("the cat on your keyboard"), a unit from their life ("a thousand nights of your sleep"), a choice at the end.
5. **Make the surprise fair.** Set it up before it lands (a shadow, a source card, a silhouette).
6. **It reads with the sound off.** The captions carry the story, and each frame can be understood in one second.

## Tool per beat

Logic fails most when the wrong tool makes a beat. Decide per beat in the shot plan.

| Build deterministically (code, headless 3D, `build.py`) | Generate (a video model found with `recommend`) |
|---|---|
| Measurements, rankings, charts, counters | One subject's organic motion in one place |
| Exact quantities and growth (a stack that grows by an amount) | One camera move through a static world |
| Text, numbers, labels, annotations | Physical texture: water, smoke, cloth, crowds with no rule to obey |
| Crowds or traffic that must follow a rule (a zipper merge, a queue) | Performances: a face, a gesture, a reaction |
| A character moving between places | Weather, light and time-lapse in one place |

## Failures from our own films, so they never ship again

All from Scenario's Content Engine (2 November 2026) and the ranking film made the same night.

| Film | Second | What happened | Rule broken | Correct approach |
|---|---|---|---|---|
| 03 No Sleep | 5.7 to 6.0 | The boy lunges off the light switch and lands seated at a desk; the switch area morphs into the chair | 2, 3 | A cut: switch flip, then a new shot already at the desk; or a visible walk in one shot |
| 06 Zipper | 10 to 14 | The late merge turns into grey cars sliding through each other while the lane line dissolves | 4, 5 | Build the traffic deterministically (simple 3D cars on a lane rig that follows the merge rule), or show the result as a top-down diagram |
| 11 Magnet | 11 to 15 | A car pulled to the sphere reappears parked on the road: a later keyframe still held it | 1 | Remove the object from each later keyframe, or chain from the real last frame with no `lastFrameImage`. The fix that shipped: an impact cut past the re-spawn plus a clean-plate patch from the same clip |
| 07 Tap | one frame at a beat boundary | The card status read "Signedd" for one frame | 10 | Hard-switch text values, never cross-fade two strings. The cause was a rounding error: a beat's end ran past the next beat's start, so both strings were drawn on the same frame. `build.py` now ends each beat exactly where the next starts and warns about overlapping text |
| Ranking v1 | 40 to 60 | Counter, labels and pills ran into the Reels UI at the bottom and right | 6 | The safe-zone check below; clamp moving labels and add a leader line back to the thing they describe |
| Ranking v1 | whole film | Captions drifted up to 0.4 s late after the voice was tightened with crossfades | 6 | Tighten the voice with hard cuts inside measured silences only, then run the sync check below |

The 07 frame was first passed as "fine" in a contact-sheet review. A contact sheet and a few
full-size spot checks do not catch one-frame faults: that is why pass 3 reads the frames.

## Two mechanical checks in pass 3

1. **Safe zone, second by second.** For Instagram Reels on 1080x1920, all text sits inside x 65 to
   1015, y 269 to 1248, and nothing sits at x 853 or more below y 1152 (the like, comment and
   share column). Media may run under the UI; text may not. `build.py` warns about any text block
   that leaves the zone, and `build.py <episode> --stills 1,2,3,... --show-zone` draws the zone
   over the text layer: look at each still at full size. Labels that ride a moving object get
   clamped to the zone, with a thin leader line back to the object when the clamp moves them more
   than about 10 px.
2. **Voice sync.** If the voice was tightened, cut only inside silences measured on the raw take,
   as hard cuts with 5 ms fades, never crossfades, which shorten the audio and drift each later
   caption. Then cross-correlate a 0.5 s window around each word in the tight file against the raw
   take, shifted by the cuts before it. Each word must land within 0.04 s of its caption time.

## When a second fails

Fix it, in this order of preference:
1. Re-prompt with the broken rule stated in the prompt.
2. Split the beat into two shots with a motivated cut.
3. Cut around the bad frames (an impact cut).
4. Patch with a clean plate from the same shot.
5. Rebuild the beat deterministically.
6. Rewrite the beat.

Never ship a failing second, and never explain it away in the handover. List each fix in
`logic.md`.
