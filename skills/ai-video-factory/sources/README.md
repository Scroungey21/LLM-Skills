# sources/ : the single copy of imported material

Rule: every imported body of work lives here exactly once. Styles, formats and channels
point at these files by path and distil only the directives they need. Never copy a
source's text into a style or format file, because that creates the overlap this layer
was built to remove.

| Folder | Origin | Used by | Status |
|---|---|---|---|
| kreelux/ | Kreelux 3D documentary workflow (full folder: guide, 23 prompts, checklists, templates, commands) | formats/documentary-long-form | Full copy |
| scenario-remake/ | scenario-remake skill (SKILL.md, references, build.py, measure.py, examples) | formats/short-vertical, styles/data-and-geo-graphics, shared gates | breakdown.sh REMOVED: it downloads from page URLs with yt-dlp, which this layer does not permit |
| prompt-library/ | 45-prompt Blender cinema library (PDF + prompts.txt text extract) | every style via RECIPE-INDEX.md | Single source for all 45 prompts |
| finn-x/ | Finn x Blender MCP bundle, selected sections only | styles, blender-object-explainer, formats | See finn-x/README.md for what was left out and why |
| ricksclipkit-extract/ | Ricks Clips kit: camera-motion study (docs/07), word timing, motion QA script, ElevenLabs adapter reference | references/camera-and-motion.md, shared gates, voice adapter reference | MIT licence (LICENSE included). The characters and reference/ folder are NOT imported |

Not imported on purpose: the Ricks character renderer and its look (rick.js, rick_ext.js),
the reference/ frames and transcripts from another creator's channel (study-only, and the
kit itself says so), the Finn Ricks studio code (a duplicate of toolkit/renderer, tied to
one look), the Finn W01-W09 workflows (unverified marketing wrappers), and the Finn hooks
library (out of scope).
