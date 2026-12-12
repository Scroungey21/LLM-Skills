# Recipe index: each of the 45 prompts belongs to exactly one style

The prompt text is in prompts.txt (extracted from blender-3d-prompts-1.pdf). This index
says which style owns each recipe. A style file lists its own recipe IDs and nothing else.
If a recipe fits two styles, it stays in the one whose look it mainly produces, and the
other style may point to it by ID. It is never copied.

Style IDs match the folders in styles/. The "shared" entry is a render step, not a style.

| ID | Recipe | Owner style |
|---|---|---|
| 01 | Station Nine: The Sky | evidence-object-callouts |
| 02 | Station Nine: The Chronometer | evidence-object-callouts |
| 03 | Station Nine: The Valve | evidence-object-callouts |
| 04 | Station Nine: The Fragment | evidence-object-callouts |
| 05 | Station Nine: The Chair | evidence-object-callouts |
| 06 | Shark X-Ray | blender-object-explainer |
| 07 | Globe, North America | data-and-geo-graphics |
| 08 | Case File | detective-board |
| 09 | Detective HUD | interface-widgets |
| 10 | Maze Searchers | miniature-sets |
| 11 | Statue Price Band | character-scenes |
| 12 | Pulp Magazines | archive-photo-motion |
| 13 | Light Table | detective-board |
| 14 | Astronaut, Game Over | character-scenes |
| 15 | Astronaut Card | character-scenes |
| 16 | Shattered Glass Title Card | typography-and-brand |
| 17 | Fingerprint Scan Widget | interface-widgets |
| 18 | Map Scan Widget | interface-widgets |
| 19 | Six-Digit Code Widget | interface-widgets |
| 20 | Rendering the Three Widgets | shared (render step, see references/render-budget.md) |
| 21 | Puppet Master | character-scenes |
| 22 | Map Route Trace | data-and-geo-graphics |
| 23 | Bar Chart Rise | data-and-geo-graphics |
| 24 | Line Graph Draw | data-and-geo-graphics |
| 25 | Timeline Rail | data-and-geo-graphics |
| 26 | Crowd Statistic | data-and-geo-graphics |
| 27 | Versus Comparison | data-and-geo-graphics |
| 28 | Product Turntable | blender-object-explainer |
| 29 | Exploded View | blender-object-explainer |
| 30 | Logo Reveal | typography-and-brand |
| 31 | Kinetic Quote | typography-and-brand |
| 32 | Lower Third Overlay | typography-and-brand |
| 33 | Phone Screen Mockup | interface-widgets |
| 34 | Photo Parallax | archive-photo-motion |
| 35 | Newspaper Headline | archive-photo-motion |
| 36 | Retro TV with Footage | archive-photo-motion |
| 37 | War Room Table | data-and-geo-graphics |
| 38 | Terrain Flyover | worlds-and-landscapes |
| 39 | City at Night | worlds-and-landscapes |
| 40 | Neural Network | worlds-and-landscapes |
| 41 | DNA Helix | worlds-and-landscapes |
| 42 | Domino Chain | blender-object-explainer |
| 43 | Money Stacks | data-and-geo-graphics |
| 44 | Miniature Room | miniature-sets |
| 45 | Abstract Loop Background | worlds-and-landscapes |

Count check: 44 recipes belong to styles, and recipe 20 is the shared render step. Total 45.
Styles with no recipe: whiteboard-ink, papercraft-ink, analogy-layer (new specs, see their files).
