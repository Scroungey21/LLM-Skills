# Styles: visual craft, one folder each

Three separate things, never mixed:
- FORMAT (formats/): length, structure, cadence. Example: documentary-long-form, short-vertical.
- STYLE (here): how the picture is made. Example: detective-board, data-and-geo-graphics.
- CHANNEL (channels/): brand rules, voice, thumbnail grammar, the owner's decisions.

A project is one format, up to three styles, an optional analogy-layer composer, and one channel.

## Non-overlap rules
1. A prompt recipe ID appears in exactly one STYLE.md (see sources/prompt-library/RECIPE-INDEX.md).
   A check for this is in the changelog.
2. Shared rules (camera, render budget, thumbnails, voice, QA, rights) are referenced, never
   restated here.
3. A style lists what it does NOT do. If a request falls outside its "not for", pick another
   style or write a new one.
4. Every style states its status: ready, prototype-needed, pending-input or spec-only.

## Index
| Style | Status | Recipes | Look |
|---|---|---|---|
| evidence-object-callouts | ready | 01-05 | single hero object, callouts, chapter title |
| blender-object-explainer | ready | 06, 28, 29, 42 | real object in 3D, parts, mechanisms |
| worlds-and-landscapes | ready | 38-41, 45 | terrain, cities, abstract space, loop backgrounds |
| data-and-geo-graphics | ready | 07, 22-27, 37, 43 | charts, maps, timelines, comparisons |
| detective-board | ready | 08, 13 | pinned evidence, string, light table |
| miniature-sets | ready | 10, 44 | handmade model rooms, metaphor sets |
| archive-photo-motion | ready | 12, 34-36 | real pictures, parallax, grain, archive TV |
| character-scenes | ready (low-poly adaptation) | 11, 14, 15, 21 | low-poly figures, camera-directed moments |
| [2-5d-comedy](2-5d-comedy/STYLE.md) | tested in three screening cuts | none | fully drawn actors, 3D sets and prop performance |
| [3d-narrated-comedy](3d-narrated-comedy/STYLE.md) | ready | none | semi-real 3D people, one narrator, a shot per clause |
| interface-widgets | ready | 09, 17-19, 33 | UI cards, screens, scans |
| typography-and-brand | ready | 16, 30-32 | titles, logo, kinetic type, lower thirds |
| whiteboard-ink | spec-only | none | drawn ink, vector strokes |
| [papercraft-ink](papercraft-ink/STYLE.md) | prototype-needed | none | hinged paper sets and ink accents |
| analogy-layer | composer | none | big-picture metaphor that grows |

## Adding a style
Copy any STYLE.md, change the front matter, cite sources by path, claim only recipe IDs that
are unclaimed, and write at least three gates, one of which has a bite test (a deliberately
wrong input the gate must reject).
