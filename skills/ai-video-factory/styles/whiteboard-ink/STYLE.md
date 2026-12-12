---
id: whiteboard-ink
status: spec-only
recipes: []
formats: [documentary-long-form, short-vertical]
---
# Whiteboard ink (new; no prompt recipes exist yet)

## Can do
Ink strokes draw on in time with the narration. The camera follows the pen, and a board wipe
covers hidden cuts. Good for explaining a process, a timeline of events, or a chain of reasoning.

## Build rule
Strokes must be vector paths: SVG path animation in Remotion, or Blender Grease Pencil. Do NOT use
generated raster doodles. toolkit/renderer/src/hidden-systems/DoodleIcon.tsx loads ComfyUI rasters;
this style must not reuse that path, because generated doodles are the look the channel is trying to avoid.

## Directives
1. Strokes are timed to the narration: each stroke starts at its word's timestamp, within 100 ms.
2. One idea per board. A board with more than about seven items is split.
3. Hand lettering uses a real handwriting font (a licensed or open font, named in CREDITS).
4. Drawn diagrams are sourced, the same as any chart (SRC-1).

## Gates
- INK-1: stroke starts within 100 ms of the word. Bite test: a stroke 500 ms late must fail.
- NODIFF-1: no generated raster in the stroke layer.

## Status
A prototype is needed before any production use. Nothing in this package has been built yet.
