# Overlap merge log (v3)

## What was measured
- Identical long lines across legacy files: essentially none (one line in two files). The overlaps are topical, not copy-paste.
- LUFS or loudness mentions: qa-gates 27, ambient qc 21, audio-captions-music 20, physics research 12, new-channel playbook 11.
- Voice or TTS mentions: voice-tts 193, everyday operations 86, everyday production-3d 54, environment-setup 49.

## What was merged (one canonical owner per concern)
| Concern | Canonical file | Pointers added in |
|---|---|---|
| Topic novelty and repeat checks | references/topic-history.md (new) | everyday topic-selection, physics scenario-families |
| Information verification and two-source rule | references/information-verification.md (new) | qa-gates section 3 |
| Release, metadata, tags, titles, manifest, ledger | references/release-and-metadata.md (new) | release-calendar sections 3 and 5 |
| Loudness and caption procedure | references/audio-captions-music.md (existing) | qa-gates section 12, ambient qc, physics audio |
| Voice rules | references/voice-tts.md (existing) | news audio-tts |
| Ownership of the skill | SKILL.md section 1a, DECISIONS.md | channels/README.md, new-channel-playbook section 1 |

## Deliberately NOT merged
- Loudness targets, caption styles and tempo-stretch policy differ by channel on purpose (references/new-channel-playbook.md, section 2). They stay in each channel file.
- Novelty numbers and pillars differ by channel. They stay in each channel file.
- Legacy subskill pipelines stay as they are. Their channel history is the evidence for the rules.

## New tools with tests (tests/fixtures, run before trusting them)
- tools/topic/novelty_check.py: four bite cases (duplicate, shared source plus same place and actor, exclusion, clean pass).
- tools/verify/check_claims.py: a clean fixture passes; a bad fixture fails all five rules.
- tools/release/build_metadata.py: a clean meta.json passes; a bad one fails on title length, description length, tag length and a forbidden term.
- tools/release/ledger.py: duplicate slug refused; released status refused without confirmation.
- tools/index/build_index.py: regenerates INDEX.md and diagrams/. Output parses as valid XML.
