---
name: ai-video-factory
description: Plan, produce, QA and schedule AI-assisted faceless videos in any style. For Orynidium use the cinematic 3D channel brief. Select a FORMAT, one to three STYLES and a CHANNEL. Supports documentaries and Shorts using Blender, animated diagrams, object explainers, archive, miniature sets, character scenes, typography and other styles. Includes Abstract and five legacy presets, a bundled toolkit (dots.tts narration server, Remotion renderer, VoiceStudio client), and a release-calendar/ledger system. Use whenever the user wants to make, script, voice, render, review, schedule or upload a video or Short, asks which style fits a topic, starts a new channel or video format, or asks about narration, captions, thumbnails, camera moves, render budget, release scheduling or video QA, even if no channel or tool is named.
---

# AI Video Factory

**Orynidium** · [Current cinematic 3D brief](channels/orynidium/CHANNEL.md) · [Reuse engine and review](references/orynidium-engine.md) · [Picture and sound](styles/3d-narrated-comedy/STYLE.md)

**Earlier animated comedy and 2.5D work** · [2.5D desk](references/animated-comedy.md) · [Gates](references/animated-comedy-qa.md) · [Research and data](references/animated-comedy-research.md) · [Motion tool](tools/animation/README.md) · [Orynidium](channels/orynidium/CHANNEL.md)

One skill for making faceless AI-assisted video. It separates three things that earlier versions mixed together:
a **format** (length and structure), **styles** (how the picture is made) and a **channel** (brand rules). Pick
one of each, load their files, and follow the gates. Shared rules live in `references/`. Runnable tools live in
`toolkit/`. Imported source material lives once in `sources/`.

## 1. Choose format, style and channel

Step 1 — the format:

| Request | Format file |
|---|---|
| Long-form documentary, 10 to 15 minutes by default | `formats/documentary-long-form/SUBSKILL.md` |
| Vertical Short, up to 3 minutes, separate from long videos | `formats/short-vertical/SUBSKILL.md` |
| A legacy channel's existing work (see table below) | that channel's `subskills/*/SUBSKILL.md` |
| Something that fits none of these | `references/video-type-selector.md`, then `references/new-channel-playbook.md` |

Step 2 — the style(s), one to three, plus an optional composer. Read only the ones the storyboard calls for:

| Style | Use it for | File |
|---|---|---|
| evidence-object-callouts | one hero object with labelled parts and a chapter title | `styles/evidence-object-callouts/STYLE.md` |
| blender-object-explainer | a real object or mechanism in 3D (parts, turntable, anatomy, physics) | `styles/blender-object-explainer/STYLE.md` |
| worlds-and-landscapes | terrain, cities, abstract space, loop backgrounds | `styles/worlds-and-landscapes/STYLE.md` |
| data-and-geo-graphics | charts, maps, timelines, comparisons, sourced positions | `styles/data-and-geo-graphics/STYLE.md` |
| detective-board | pinned evidence, string, light table | `styles/detective-board/STYLE.md` |
| miniature-sets | handmade model rooms as metaphor or workspace | `styles/miniature-sets/STYLE.md` |
| archive-photo-motion | real pictures, parallax, grain, archive TV | `styles/archive-photo-motion/STYLE.md` |
| character-scenes | low-poly figures in frozen, camera-directed moments | `styles/character-scenes/STYLE.md` |
| 2-5d-comedy | drawn people acting in 3D sets, comedic timing, contact and light | [Style](styles/2-5d-comedy/STYLE.md) |
| 3d-narrated-comedy | semi-real 3D people, one deadpan narrator, a shot per clause | [Style](styles/3d-narrated-comedy/STYLE.md) |
| interface-widgets | UI cards, screens, scans (concept only for scam and hacking topics) | `styles/interface-widgets/STYLE.md` |
| typography-and-brand | titles, logo reveal, kinetic type, lower thirds | `styles/typography-and-brand/STYLE.md` |
| whiteboard-ink | drawn ink strokes (spec only; prototype needed) | `styles/whiteboard-ink/STYLE.md` |
| papercraft-ink | paper folds and ink accents (prototype needed) | `styles/papercraft-ink/STYLE.md` |
| analogy-layer | a big-picture metaphor that grows across a film (composer) | `styles/analogy-layer/STYLE.md` |

Full index and the non-overlap rules: `styles/README.md`. Every prompt recipe belongs to exactly one style:
`sources/prompt-library/RECIPE-INDEX.md`.

Step 3 — the channel: `channels/README.md` lists the channels. The Abstract channel is in
`channels/abstract/CHANNEL.md`.

For a standalone test, reference review or unbranded draft, use a separate project workspace. Ask which channel to use if its identity affects the work. Keep every channel's voice, rules, ledger and calendar separate.

## 1a. Ownership
No single owner. This skill is for anyone making any kind of video. Anyone may edit it. Skill-wide decisions go in `DECISIONS.md` with a date. A channel workspace belongs to the person who creates it, and its own decisions stay in its own files.

## 2. Universal workflow
Topic and repeat check → research with claim-to-source mapping → script to the format's length and cadence →
voice → visuals (styles) → render → objective QA plus human viewing and listening → metadata and thumbnail →
release planning → post-release learning. Stop at the requested deliverable. For game footage or a real location, read [capture and evidence](references/capture-and-evidence.md) before choosing shots. The format file gives the exact stage table. A stage whose
gate has not passed is not done: "files exist" is not "done".

## 3. Shared references (read the one you need)
| Need | File |
|---|---|
| Stage-by-stage pipeline abstracted from all channels | `references/workflow.md` |
| Choosing a video type and deciding whether a new channel is needed | `references/video-type-selector.md` |
| Cross-channel rules: agent is the LLM layer, rights, no unauthorised publishing | `references/agent-principles.md` |
| Consolidated quality gates and thresholds | `references/qa-gates.md` |
| Animated Short story, first second, shot design, sound and measured checks | [Production desk](references/animated-comedy.md) |
| Narration: voice adapters, house voices, GPU rule | `references/voice-tts.md` |
| Rendering: Remotion, ffmpeg, fonts, thumbnails | `references/rendering.md` |
| Captions, loudness, music and SFX policy | `references/audio-captions-music.md` |
| Camera vocabulary, motion rules, the 2.2-second starting target | `references/camera-and-motion.md` |
| Render budget formula and hardware notes | `references/render-budget.md` |
| Documentary thumbnails and titles | `references/thumbnails-and-titles-documentary.md` |
| Release calendar, ledger, uploader | `references/release-calendar.md` |
| The release-catalog desktop app | `references/release-catalog.md` |
| Installing and providing the toolchain | `references/environment-setup.md` |
| Designing a new channel | `references/new-channel-playbook.md` |
| Topic history and novelty (no repeated ideas) | `references/topic-history.md` (tool: `tools/topic/novelty_check.py`) |
| Real locations, game capture, concept footage, references and location sound | [Capture and evidence](references/capture-and-evidence.md) |
| Information verification and the two-source rule | `references/information-verification.md` (tool: `tools/verify/check_claims.py`) |
| Metadata, tags, titles, manifest and ledger (canonical) | `references/release-and-metadata.md` (tools: `tools/release/build_metadata.py`, `tools/release/ledger.py`) |
| Decisions log (skill-wide, dated) | `DECISIONS.md` |
| Overlap merges (what was merged and what was kept on purpose) | `OVERLAP-MERGE-LOG.md` |
| Generated index and pipeline diagram | `INDEX.md`, `diagrams/pipeline.svg` (regenerate: `tools/index/build_index.py`) |
| What was removed from the old repo | `references/legacy-and-removed.md` |
| Imported sources, what was kept and dropped | `sources/README.md` |

## 4. Toolkit and scripts
- `toolkit/tts-dots/`: dots.tts narration server. Needs a 16 GB Blackwell-class GPU; reference voices are not bundled.
  Do not select it on a 6 GB card.
- `toolkit/docker-compose.yml`: `tts` and `tts-hidden` (never both at once, one GPU), and optional `voicestudio`.
- `toolkit/voicestudio/`: VoiceStudio client and notes.
- `toolkit/renderer/` and `toolkit/manifests/`: Remotion project (source only; run `pnpm install` first). Components are
  listed in `EVALUATION-AND-CHANGELOG.md`, section 4.
- `scripts/preflight.ps1`: read-only environment and channel check. Run it on an unfamiliar machine before expensive work.
- `scripts/validate-deliverables.ps1`: ffprobe, CTA and source-URL checks for news-explainer deliverables.
- `sources/`: imported material (Kreelux workflow, scenario-remake, the 45-prompt Blender library, selected Finn sections,
  Ricks camera study and tools). Read the file you need; do not load whole folders.

## 5. Standing rules (apply to every format, style and channel)
1. **Preserve user work.** Never run broad resets or cleanups, and never delete archived assets.
2. **Never publish, upload, schedule-live, delete or overwrite** without explicit authorisation in that turn.
3. **The agent is the LLM layer.** Do not build model-API backends into pipelines. Write hand-off packets and review them.
4. **Gates are not negotiable by stretching.** A failed gate means reject and regenerate. Never time-stretch, speed up,
   or hand-edit provenance to pass.
5. **Report honestly:** what passed, what was rejected, what was not verified (for example, listening still outstanding).
6. **Back up before editing** any state you cannot regenerate (ledgers, voices, the ambient engine).
7. **One GPU:** voice generation, Blender, ComfyUI and VoiceStudio compete for VRAM. Check before starting any of them.
8. **Labelling:** a reconstruction, dramatisation or illustration is labelled on screen. Never present invented imagery
   as documentary evidence (`references/agent-principles.md`, section 4).
9. **Imitation:** copy format mechanics and production logic. Never copy another creator's script, artwork, thumbnail
   or scene sequence.
10. **One owner per concern:** a recipe lives in one style file, a rule in one reference, a source in one folder under `sources/`.
11. **Where sound effects come from is the user's choice** (code, CC0 or a mix, and which leads). Ask when the channel has no rule (`references/audio-captions-music.md`, section 6).

## 6. Legacy channel presets (unchanged; each keeps its own data)
| The user wants… | Subskill | Channel data folder (not in this package) |
|---|---|---|
| Cyber / AI-ML / general tech-news long-form and Shorts with sources and approval gates | `subskills/news-explainer/` | `technews/` |
| "How does this ordinary object work" explainers, 2D or Blender 3D, with Shorts | `subskills/everyday-systems-explainer/` | `hidden-everyday-systems/` |
| Satisfying physics-simulation Shorts and compilations | `subskills/physics-simulation-shorts/` | `material-trials/` |
| Found real-world clips in a fake-post card (Shorts) | `subskills/clip-card-shorts/` | `examplechannel/` |
| 10-hour ambient videos and quizzes | `subskills/ambient-long-form/` | `ambient-channel/` (heavy files on `S:/ambient`) |

Each subskill's entry file is `SUBSKILL.md`, so the package stays a single installable skill. These subskills still
carry their own pipelines, and some duplicate shared rules. `EVALUATION-AND-CHANGELOG.md` lists those overlaps and
what needs deciding before they are merged. Their channel data folders are not in this package.
