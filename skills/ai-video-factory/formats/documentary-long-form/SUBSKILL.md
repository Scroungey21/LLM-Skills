---
name: documentary-long-form
description: Format for long-form faceless documentaries (default 10 to 15 minutes, length set by the subject). Covers the research-to-publish pipeline, question-led chapters, scene planning across one to three visual styles plus an optional analogy layer, the render budget, hidden cuts and camera transits, the finish, and the approval gates. Use it for any documentary, in any channel, with any style.
---

# Documentary, long form (format)

This file owns the pipeline and structure of a long documentary. It owns no visual look: looks come from
styles/, brand rules from channels/. Read this file, the one to three style files the storyboard calls for,
and the channel file.

## Defaults (overridable by the channel file)
- Length: set by the subject. Default 10 to 15 minutes.
- Frame rate and aspect: 16:9 and 24 fps, pending owner confirmation (channels/abstract/CHANNEL.md).
- Cadence: a target set by the measured render budget, not by the calendar.
- Voice: from the channel file. Every audio file gets a voice log entry.

## Pipeline (each stage writes its file before the next starts)
| # | Stage | Output | Gate | Method source |
|---|---|---|---|---|
| 0 | Intake: topic, angle, sensitivity category | intake.md | A: owner approves topic and category | references/new-channel-playbook.md; channel rules |
| 1 | Research | sources.json (two or more per fact), facts.json | a fact with fewer than two sources blocks the script | references/workflow.md; sources/kreelux/prompts/01-research-facts.txt |
| 2 | Outline | outline.json: chapters, one question each, re-hook points, chosen metaphor | none | sources/kreelux/prompts/02-outline.txt |
| 3 | Script | script.md: chapter markers, word count per chapter (about 150 words a minute), hook within 10 seconds | none | sources/kreelux/prompts/03-write-chapters.txt; references/qa-gates.md section 4 |
| 4 | Storyboard | shot_list.json (below), analogy_state.json if used, one design sheet per chapter | none | sources/kreelux/prompts/14-storyboard.txt (check that it covers the animatic step against voice) |
| 5 | Voice | voice/*.wav, timings.json, voice_log.json | clip durations fit the shot word ranges | references/voice-tts.md; channel voice rules |
| 6 | Scenes | per-shot scene files and rendered clips | per-frame time recorded | the chosen style files; references/render-budget.md |
| 7 | Thumbnail | three options: moment, foreshadow, question, text | owner picks one | references/thumbnails-and-titles-documentary.md |
| 8 | Assembly | cut, captions, grain, one grade, loudness, chapter markers | none | sources/kreelux/prompts/20-sound-list.txt, 21-mix.txt, 22-assemble-and-upload.txt; references/audio-captions-music.md |
| 9 | QA | qa/report.md | any failure blocks publish | references/qa-gates.md; checks in each style file |
| 10 | Approval | notes in WORKFLOW.md | C: owner approves cut. D: owner approves publish package | references/agent-principles.md section 5 |
| 11 | Publish package | three titles, description with sources and credits, chapters, thumbnail | D | references/release-calendar.md |

## Shot list (shot_list.json)
Each shot has: id, chapter, word range, style (a style ID from styles/), camera move (from
references/camera-and-motion.md), what moves, claim IDs shown, on-screen text, cut type (cut-on-word,
camera-transit, board-zoom, hidden-cut), and a reconstruction flag where it applies.

## Structure rules
1. A question opens the film within the first 10 seconds.
2. Each chapter answers one question and opens the next. Re-hooks at about two minutes and at the midpoint.
3. Cuts vary: cut-on-word, camera-transit, board-zoom, hidden-cut. Long takes with hidden cuts
   (sources/kreelux/guide) are one option, not the only one.
4. The analogy layer, when used, returns every two or three chapters and previews only the next question.
5. A film uses at most three styles plus the optional composer. Each style keeps its own directives. The finish
   (grade, grain, caption style, loudness) is one setting for the whole film.

## Render and cadence
Measure seconds per frame on the real machine first (references/render-budget.md). Set the cadence from the
measured numbers. Pilot first: a 60-second cold open through every stage before any full film.

## Gates
Catalogue: references/qa-gates.md. Style gates live in each style file. Fact sources, script cadence, caption
sync, composition change, loudness, render time, asset credits, voice log, sensitivity rules, thumbnail moment
check. A gate that cannot be checked is recorded as unchecked, never as passed.

## Not this format
Shorts (formats/short-vertical), news explainers (subskills/news-explainer), ambient video (subskills/ambient-long-form),
clip-card Shorts (subskills/clip-card-shorts).
