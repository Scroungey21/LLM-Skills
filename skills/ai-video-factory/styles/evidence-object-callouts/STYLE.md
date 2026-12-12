---
id: evidence-object-callouts
status: ready
recipes: [01, 02, 03, 04, 05]
formats: [documentary-long-form, short-vertical]
---
# Evidence object with callouts

## Can do
One hero object in a dark, moody setting. Thin leader lines run from parts of the object to
short labels (a bold label with a lighter sub-line). A chapter title sits low in frame: a
Roman numeral, the shot name, up to two lines of narration, and a footer naming the location.

## Not for
Staged or invented narrative presented as documentary evidence. Recipes 01-05 are written as a
fictional case. In a documentary they are rebuilt around real objects with sourced labels.

## Directives
1. Every label is a claim. Its claim ID comes from facts.json, and its sub-line names the source.
2. If any element is staged, the frame carries a "dramatised" or "reconstruction" label.
3. Keep grain minimal. Recipe 02's first render had far too much.
4. Light must reach the readable parts of the object (recipe 02: the dial was lost behind glass).
5. Chapter titles: Roman numeral, shot name, two lines at most, footer with the location.

## Camera
Push-in, 4 to 6 seconds (see references/camera-and-motion.md). Each label held at least one second.

## Gates
- LABEL-1: every label links to a claim ID.
- DOC-1: nothing staged is presented as real evidence. Bite test: a staged prop with no label must fail.
- CAM-1 to CAM-4 from references/camera-and-motion.md.

## Render
Blender for the object, Remotion or Blender for the callout layer, one batch per chapter.
