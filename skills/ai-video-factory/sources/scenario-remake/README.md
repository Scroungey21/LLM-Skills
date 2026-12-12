# scenario-remake: what this copy contains

Copied: SOURCE-SKILL.md (renamed from SKILL.md so it is not registered as a second skill), references/ (episode.md, logic-gate.md, read-the-reference.md, story-engines.md),
scripts/build.py, scripts/measure.py, examples/ (strike.episode.json, strike.jobs.json).

Removed: scripts/breakdown.sh. It downloads a video from a page URL with yt-dlp. This package does
not permit downloading other creators' videos, so the script is not included. Analysis of a
reference is done by watching it and writing the per-second table by hand.

Known gaps in the source itself: SKILL.md refers to scripts and files (for example analysis.md,
concept.md, runs.md, measure.txt) that are templates for an episode folder, not files in this package.
