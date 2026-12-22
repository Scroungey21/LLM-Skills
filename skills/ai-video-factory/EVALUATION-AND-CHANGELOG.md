# AI Video Factory: evaluation of v1, and what v2 changes

## 2026-12-20 · Animated comedy

Added [a production desk](references/animated-comedy.md), a dedicated style, an Orynidium brief, work sheets, research with reproducible shot data and a Python motion checker. Tested on three encoded studies, 33 shots and seven regression cases. Coverage excludes hidden feet. Renderer timings are diagnostic. No audience lift has been measured.

## Original v2 evaluation

Scope of this review: every file in the uploaded package (159 files, 1.8 MB unpacked), plus the new material
imported from the earlier uploads. Nothing was executed: no Remotion render, no TTS, no Blender run. Findings are from
reading files and checking references.

## 1. What v1 is
- A master SKILL.md and 13 shared references (about 238 KB).
- Five channel subskills, each with its own pipeline and references. The largest, everyday-systems-explainer, has about 261 KB of references.
- A toolkit: a Remotion renderer, the dots.tts narration server (Docker, GPU), a VoiceStudio client, JSON manifests for components, and two PowerShell scripts.
- Built from five production channels and compacted, with dated owner decisions.

## 2. Strengths (kept in v2)
1. Rules are owner decisions with a scope, a reason and a date (references/agent-principles.md). That makes them traceable and stops them being quietly overturned.
2. Gates must have a bite test: a deliberately broken input the gate must reject. The HES 3D line requires this. It is the single best practice in the package and v2 applies it to every new style gate.
3. The agent is the LLM layer. Pipelines write hand-off packets and do not call hidden model APIs.
4. Publishing needs explicit authorisation, and "files exist" is not "done". The honest-reporting rule requires stating what was not verified.
5. Claim-to-source mapping, and an ownership rule that stops one channel's agent touching another's files.
6. The camera path design in the HES 3D line (monotone PCHIP, named waypoints, highlight ramp 0.12 s before the spoken word) is a usable reference.
7. The Remotion renderer has working compositions and a set of reusable components (section 4).

## 3. Problems found in v1
P1. Not self-contained. The package cannot run any of its five channels as shipped. About 1,050 path-like references in the legacy files point at the owner's channel folders (technews/, hidden-everyday-systems/, S:/ambient), ledgers, audio and scripts. 576 unique targets are absent from the package.
P2. Blender is described but not shipped. The HES 3D line and the physics channel rely on Blender and Taichi code that is not in the package (a grep finds no Blender script anywhere in it).
P3. Renderer components cite design documents that are not shipped (CisSequence, CisScreenRenderer, LlmAuthoredAnimationRuntime reference design.md and tasks.md). Treat them as unverified.
P4. Hardware lock-in. dots.tts and VoiceStudio are tuned for a 16 GB Blackwell card. The environment docs record an out-of-memory kill of one engine on a 15 GB host. The target machine here is a GTX 1660, 6 GB. The narration server is not a default on this hardware.
P5. Voice reference. The reviewed house-voice audio is not bundled, and one reference is a real person's voice with a consent caveat. Do not ship or reuse it.
P6. Rights rules pull in different directions.
   - clip-card-shorts uses any publicly reachable video, and the owner accepted the rights risk. That conflicts with the rule "never clips" for any new channel. v2 marks it as legacy and says not to use it where clips are forbidden.
   - The "never stock footage" rule (agent-principles section 2) is scoped to the examplechannel channel. Other channels were never covered. v2 sets its own rule per channel (channels/abstract/CHANNEL.md).
   - The voice-licence decisions are in tension (OmniVoice non-commercial versus VoxCPM2 Apache-2.0). The source flags this and leaves it open. v2 leaves it open too.
P7. Diffusion in the renderer. toolkit/renderer/src/hidden-systems/DoodleIcon.tsx loads ComfyUI-generated rasters. That was acceptable for the HES 2D era, but it is the look a non-AI-slop whiteboard style must avoid. v2 forbids generated rasters in whiteboard-ink (rule NODIFF-1).
P8. Overlaps. These are the main thing to clean up, and v2 deliberately does not touch them, because they carry each channel's history.
   - Loudness and LUFS are discussed in 18 places in references/qa-gates.md and 18 in references/audio-captions-music.md, plus 12 in the ambient subskill, 8 in physics audio, 7 in news audio-tts and 4 in the new-channel playbook.
   - Four separate voice write-ups: references/voice-tts.md, the news audio-tts reference, the ambient QC, and the HES 3D voice notes.
   - Release rules in references/release-calendar.md, references/release-catalog.md and in each subskill.
   - Thumbnails are mentioned in 52 files.
   - Gates are catalogued in references/qa-gates.md and restated in each subskill (for example the HES gates_long and post_gates).
   - The skill itself lists contradictions it has not resolved (qa-gates section 17, production-3d section 12). They are marked "ask, do not fix silently", so v2 keeps them as they are.
P9. Size. The everyday-systems references (about 261 KB) are large enough that an agent loading the wrong file pays heavily. Frontmatter descriptions are long.
P10. No documentary coverage. There is no long-form documentary format, no style layer, no camera-led documentary line, no whiteboard, no archive photo motion, no analogy layer, and no Shorts format for dark-corners content. The closest is the everyday-systems mechanism explainer.

## 4. Renderer components (by file name and header only; not all read in full)
- PaperCard, AssetSting: papercraft-ink (provisional) and typography.
- ChapterCard: documentary chapter titles.
- Captions: caption burn-in, shared.
- SourceCitation, CitationBadge, ClaimEvidenceCompare, VerdictCard, EvidenceMedia: claim and source overlays. These fit DATA-1 and SRC-1 for documentary facts, and should be reused.
- TimelineMarker: timelines in data-and-geo-graphics.
- LoopGauge: gauges in data-and-geo-graphics.
- CyberTerminal: interface-widgets, concept only.
- FailureSchematic, AILogicNode, MangaPanelComposition: unreviewed. Possible use in blender-object-explainer or a later style.
- LlmAuthoredAnimationRuntime, CisSequence, CisScreenRenderer: depend on missing design documents. Unverified.
- DoodleIcon, DoodleVideo, IconAtlas (hidden-systems): generated rasters. Excluded from the new styles.

## 5. What v2 changes
New structure:
- SKILL.md is rewritten around three choices: format, style(s) and channel. The five legacy channels remain as presets.
- sources/: one copy of each imported body of work. Documented in sources/README.md. Left out, and why: the Ricks characters and renderer, the reference/ frames from another creator's channel, the Finn Ricks studio code, the Finn W-series, the hooks library, and the scenario breakdown.sh (it downloads other creators' videos).
- formats/documentary-long-form/ and formats/short-vertical/: the pipeline and the Shorts formats, each with its gates.
- styles/: 13 styles, each with its own status, directives, camera defaults, gates and recipe IDs.
- styles/README.md: the non-overlap rules and how to add a style.
- channels/: README and abstract/CHANNEL.md, which holds the owner's decisions and the pending ones.
- references/ (new, no duplication of existing files): camera-and-motion.md, render-budget.md, thumbnails-and-titles-documentary.md.

Left unchanged on purpose: the five legacy subskills and the 13 shared references. Their content records each channel's decisions, and overlapping them is an owner decision (section 6).

Verified in this build:
- All 44 style-owned recipes from the 45-prompt library are claimed exactly once. Recipe 20 is a shared render step. Check: sources/prompt-library/RECIPE-INDEX.md against the styles/*/STYLE.md front matter.
- Every path cited by the new files resolves, after the citation fixes made during the build.

## 6. Where each concern lives now (single owner)
| Concern | Owner |
|---|---|
| Documentary pipeline | formats/documentary-long-form |
| Shorts formats and rules | formats/short-vertical |
| Each visual look | styles/<id>/STYLE.md |
| Each prompt recipe | one style, per sources/prompt-library/RECIPE-INDEX.md |
| Camera and motion | references/camera-and-motion.md |
| Render budget | references/render-budget.md |
| Documentary thumbnails and titles | references/thumbnails-and-titles-documentary.md (mechanics stay in references/rendering.md) |
| Brand rules | channels/<id>/CHANNEL.md |
| Imported material | sources/<origin>/ |
| Quality gate catalogue | references/qa-gates.md (legacy; to consolidate, see P8) |
| Loudness and captions | references/audio-captions-music.md (legacy; to de-duplicate) |
| Voice | references/voice-tts.md (adapter contract still to be written) |

## 7. Still to build (honest list)
G1. Blender scripts. None are in the package. The HES camera path and blendlib are the reference, and the scripts need bite tests.
G2. whiteboard-ink needs a prototype: vector strokes in Remotion, timed to word starts.
G3. papercraft-ink waits for the owner's papercraft skill, and must be evaluated against this package before the style is designed.
G4. Voice adapter code. Kokoro and Qwen3-TTS are not tested here, and their licences are unverified in this package. Check each model card.
G5. Render budget numbers for the GTX 1660 must be measured on the machine.
G6. Remotion templates for the Shorts formats.
G7. Bite-test scripts for the gates. The gates are specified; the test harness is not written.
G8. The Abstract channel's working folder (ledger, calendar, CREDITS.md template) is created by the owning conversation.
G9. Legacy overlaps (P8) need a decision from each channel's owner before anything is merged.
G10. Fern format match is a format match. I could not watch Fern's videos, so pacing and style claims for Abstract come from the owner's description and the channel blurb.
G11. Remotion licence terms for commercial use.
G12. The validation design behind LlmAuthoredAnimationRuntime is missing.

## 8. How to use v2
1. Read SKILL.md, then the format file, then only the style files the storyboard calls for, then the channel file.
2. For Abstract: run the pilot in formats/documentary-long-form (a 60-second cold open, every stage), then decide the cadence from the measured render budget.
3. To add a style: copy any STYLE.md, claim only unclaimed recipe IDs, and write at least three gates, one with a bite test.

## 9. Verdict
v1 is a mature operations manual for five owner channels. Its strengths are its gates, its honesty rules and its ownership discipline. It is weak on portability (it cannot run without the owner's repo), on documentary and visual-style coverage, and on fit with a 6 GB card.

v2 gives the package a format, style and channel structure that covers any faceless style, adds the Abstract documentary and Shorts rules, and enforces a no-overlap rule for recipes and new rules. It does not yet have working Blender, voice or whiteboard code. Those are the first build tasks (section 7).

## 10. v3 changes (merge pass and the Abstract kit)
- Overlaps merged by owner, not by copy: canonical files for topic history, information verification, release and metadata, and
  the loudness procedure. Legacy files carry pointers. Channel-specific values stay in their channels (OVERLAP-MERGE-LOG.md).
- Ownership: the skill has no single owner. Skill-wide decisions go in DECISIONS.md.
- New tools with bite tests: topic novelty, two-source fact gate, metadata builder (limits and forbidden terms), release ledger (duplicate guard).
- Generated index and diagrams: INDEX.md, diagrams/pipeline.svg (owner per stage, human gates), diagrams/folders.mmd.
- Abstract workspace and kit: launch guide, master prompt, Opus and Sonnet job lists, Fern research phase, demo spec, hand-off schemas.
- Not verified: rendered output, voice output, the Blender build, the blind comparison with Fern. These are the first run's job.
