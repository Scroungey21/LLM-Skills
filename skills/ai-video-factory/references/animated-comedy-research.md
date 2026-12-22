# Animated Shorts research and evidence · 20 December 2026

[Production desk](animated-comedy.md) · [QA](animated-comedy-qa.md) · [Shot data](../tests/animation/shot-data.csv) · [Opening audit](../tests/animation/openings.csv) · [Experiments](../tests/animation/experiments.json) · [Observation log](../templates/shorts-observations.csv)

## Decision register

| Evidence | Decision | What remains unknown |
|---|---|---|
| Inspection of the two supplied videos and accessible technical documentation | Add a silent opening test and measured rig/camera checks. Preserve voice-led timing. | How viewers respond on this particular channel |
| Ten previous local opening sequences | Put the specific snag or price conflict in the opening composition. | Whether a faster cut would help. Duration alone did not identify the clearest opening. |
| Three offline studies, 33 shots | Owner selected [A’s opening clarity, B’s lighting and C’s motivated movement](../channels/orynidium/CHANNEL.md#approved-picture-direction-for-new-shorts). | Effect on viewer retention remains unmeasured. |
| One matched elevator shot | Keep the existing WebGL finish. Retain the ModernGL mesh test for future shader work. | Relative engine performance at equivalent image quality |
| One identical picture with three narration tracks | Compare the moment confidence collapses, not the opening phrase alone. | Owner preference for a new default |

## Earlier Ricks study · use as reference

The bundled [19-video camera and sound study](../sources/ricksclipkit-extract/07_RICKS_DEEP_STUDY.md) contains the original measurement table and per-video appendix. [Timing helpers](../sources/ricksclipkit-extract/timing.py) and the [motion study script](../sources/ricksclipkit-extract/study/qa_motion.py) are separate from the new renderer trace tool. Treat that study as historical observations of a different series. Its final creative recommendations do not override the channel brief.

It reports median motion somewhere in the picture on 96.6% of frames and camera motion on 83.5%. The median longest fully still stretch was 0.47 s. Use those observations to investigate a lifeless shot. Do not add a camera drift to meet a percentage. A small change of gaze, a motor taking load or rain on glass can carry the shot while the horizon stays stable. Conversely, visible rain cannot repair an unclear action. The current shot table reports frame differences, which are not those motion percentages.

The study describes a light, mostly continuous musical bed, an estimated music level about 20 dB below speech, roughly 7.7 accents per ten seconds and fewer accents than edits at transitions. Our tested gap measures integrated loudness of voice versus all other stems, so it is not a measurement of that music-only estimate. Keep environmental continuity through rests, make cue density follow physical contacts and let a deliberate pause expose a wrong decision. The recorded elevator ping earns its place at the dock. An extra sweep on the cut to the socket would compete with the explanation.

## Source 1 · production technique

[NoCodeHack video](https://youtu.be/6mzCQOQj4y0) · [workflow](https://github.com/nocodehack/animation-engine/blob/main/docs/workflow.md) · [check implementation](https://github.com/nocodehack/animation-engine/blob/main/engine/checks/__init__.py)

Navigation marks for reinspection — [1m14](https://youtu.be/6mzCQOQj4y0?t=74), [2m02](https://youtu.be/6mzCQOQj4y0?t=122), [3m22](https://youtu.be/6mzCQOQj4y0?t=202), [4m13](https://youtu.be/6mzCQOQj4y0?t=253), [5m14](https://youtu.be/6mzCQOQj4y0?t=314), [5m57](https://youtu.be/6mzCQOQj4y0?t=357), [6m33](https://youtu.be/6mzCQOQj4y0?t=393), [7m32](https://youtu.be/6mzCQOQj4y0?t=452). Upstream main can change. Read the implementation at reuse.

The useful idea is to make a frame inspectable. Take timing from real performance, preserve camera and contact data, test positions geometrically and use rendered pixels to judge lighting. The source checks a character-specific head band, paired edge/cheek luminance, plant slip and isolated camera deviations. Source examples include a 20% rim criterion, approximately 2 px at width 1080, isolated jerk below 5% and isolated rotation below 0.1°. Those are reference-specific. A controlled pan may travel far more than 0.1° per frame.

**Translation into this pipeline.** Keep full 2D people on physical sets. Trace each hand and the projected world contact. Record speed, acceleration and jerk, and flag isolated changes of angular step with a separate local definition. Measure head transforms and compare the same pixels before and after adding a rim. Keep manual face and occlusion checks. The measurements have different definitions from the source. The engine, character kit, synthetic effects and voice workflow were not imported. No external rendering service was needed.

## Source 2 · treating channel results as evidence

[Shorts performance analysis](https://youtu.be/mq-lTGn-ykM) reports 3,098 public Shorts more than seven days old across 47 AI-cartoon channels in a December 6 snapshot. Treat that as the presenter's observational sample. No row-level dataset was available for independent reproduction.

- The reported 77% between-channel variation in log views cannot separate idea quality from audience size, topic mix, channel history, distribution and other factors. It does not assign 77% of a view count to an idea.
- The presentation uses 3× a channel median for a hit and a separate 5× trigger for a streak. Keep those definitions distinct. A public-view plateau near a round number does not establish a universal distribution cap.
- The [title-tag chart around 4m38](https://youtu.be/mq-lTGn-ykM?t=278) shows about 1.01× relative to baseline versus 0.95× without the tag. That is roughly one percent above baseline for the former. An observational difference between groups does not establish the effect of adding a tag. Favor clear titles over a hashtag quota.
- Test premises and series deliberately. Keep archival topics and retired formats out of a new comedy baseline. Do not bulk-delete, reupload an identical test or change the channel solely on these findings.

### Channel experiment

Compare the same content format, age, length band and distribution source. Log 24 h and 168 h separately. Choose the previous 20 eligible observations at that same age if available. Record n, never fabricate a complete cohort, and mark ratios unavailable if the median is zero or unknown. Use engaged views / matched median only as a local descriptive statistic. Store public views separately. Copy the [CSV](../templates/shorts-observations.csv) into the private channel folder.

Review chose-to-view, engaged views, average duration, percent viewed, retention at the opening and either side of the payoff, and shares per engaged view when available. Preserve missing values. For a weak opening with strong later response, test the first frame. If the drop occurs mid-explanation, remove repeated information. If viewers leave before the proof, check whether the solution was obvious too soon or the insert arrived too late. Inspect traffic source and sample size before changing the pipeline. A matched observational comparison is still not a randomized trial.

[YouTube Shorts discovery guidance](https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts&hl=en) describes choice, watch behavior and satisfaction. [Performance guidance](https://support.google.com/youtube/answer/141805?hl=en) distinguishes early audience availability from long-term results. [Shorts counting](https://support.google.com/youtube/answer/10059070?hl=en) changed on March 31, 2025 to include public starts and replays. Do not confuse these with engaged or qualified views. Check the [current program page](https://support.google.com/youtube/answer/12843009?hl=en) and the channel's Earn panel at decision time. Entry, ongoing eligibility, advertising suitability and sponsorship disclosure are separate questions. Avoid hard-coding a changing eligibility threshold into an animation gate.

## Local test results

The [first-cut log](../tests/animation/openings.csv) uses zero-based edit frames at 30 fps. The seven archive shorts cut after 1.00–2.80 s. The strongest visual conflict in that review was a $12 salad beside an $80 share, although the first cut occurred at 2.10 s. The original station shot looked expensive but hid the tiny stuck bar until the next shot. Moving the jam forward lets the audience see a failure immediately. The delivery notice needed a visible contradiction. In the road study, lack of scale made the reflection look like a pond. Put the tire and broken edge in the same plane. These are editorial observations.

| Study | Change tested | What worked | Limitation |
|---|---|---|---|
| A · The $80 Salad | Price contradiction, overhead food track and carton landing order | Seeing both numbers before the explanation. Overhead avoids glasses hiding the food. | The gag depends on reading two prices. Inspect on small screens. |
| B · Night Bites | Jam before station, old soundtrack retained bit for bit | The tilted bar reads before the wide. Wet reflections have a secondary role. | Shot lengths and early context differ too. Compare the older order using the same narration. |
| C · Penthouse, Please | 1% battery, gravity, red button, moving carriage and causal inserts | The dock is followed by an unchanged battery. A tilt from the occupied socket leads to the loose charger. | The machine is built during an implied time jump. It is a compressed demonstration. |

Across 1,637 frames, 1,604 within-shot camera steps and 4,534 arm samples, including offscreen rig samples, the final checks produced no reversed bends or discontinuous wrists under this rig's conventions. In B, 150 in-frame planted points agreed with the retained world projection. The two other stages hide feet. That geometric check shares the projection convention with the drawing code. It cannot establish shoe appearance independently. First, midpoint and last frames yielded 135 head-mask transforms with negligible scale distortion and 57 measurable paired edge samples. The positive linear luminance differences establish that the rim contributed light on the sampled layer. They do not prove the final composite is attractive. [Machine results](../tests/animation/experiments.json) include post-encode LUFS and peak, separate stem measures and coverage.

[Shot CSV](../tests/animation/shot-data.csv) reports inclusive frame numbers. Image changes are mean absolute 8-bit channel differences at 216×384, excluding the cut. Luma span is the midpoint 95th minus 5th percentile, near-black is below 6. Blank contact fields mean unmeasured. A large intentional motion warrants inspection, not automatic rejection. The first static version of C left the motor, outlet and charger completely still. The revised camera settles on the labeled motor, then follows the power route down to the loose prongs. The reaction stays still.

**Renderer comparison.** Frames 309–401 of C were rendered at 540×960 per side. The camera projection-view matrices matched exactly. A custom ModernGL shader received the same visible mesh transforms, 13 textures and 199–224 meshes per frame. WebGL kept shadowing, post and focus. ModernGL approximated material light response and omitted the full post stack, lines and sprites. The original finish better separated the rails, plug and wall. Different readbacks, pass counts, codecs and export work make timing unsuitable for a backend ranking. For another test, match effects, antialiasing, color transforms and readback first. Compare warm frames, end-to-end render time, memory and image differences separately.

## Craft references

- [ASC on camera placement](https://theasc.com/post/shot-craft/where-do-you-put-the-camera/) and [shooting comedy](https://theasc.com/article/artfully-capturing-comedy-will-grace/) informed the decision to establish geography and preserve the reaction frame.
- [Animation Mentor on holding props](https://www.animationmentor.com/blog/how-to-animate-your-character-when-hes-holding-a-prop/) and [gestures](https://www.animationmentor.com/blog/tutorial-how-to-animate-hand-gestures/) are useful for grip staging. [Blender IK](https://docs.blender.org/manual/en/dev/animation/constraints/tracking/ik_solver.html) explains pole targets. The screen-space formula here is a local implementation.
- [GPU Gems on scattering](https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process), [Three.js materials](https://threejs.org/manual/pages/materials.html) and [Pixar lighting](https://prod.renderman.pixar.com/stories/cinematography-with-soul) support the lighting exercises. Use the scene's sources and occlusion.
- [Netflix mixing guidance](https://partnerhelp.netflixstudios.com/hc/en-us/articles/360017944573-Netflix-Mixing-Style-Guide-For-Dubbed-Content) is a useful dialogue perspective reference. The internal audition levels come from these local cuts.
