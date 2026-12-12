---
id: archive-photo-motion
status: ready
recipes: [12, 34, 35, 36]
formats: [documentary-long-form, short-vertical]
---
# Archive photo motion

## Can do
The real-pictures style: a still photograph brought to life with parallax, a newspaper or
magazine spread, an archive television playing real footage, all with film grain.

## Not for
Stock imagery of any kind. The channel's default is public domain, licensed or own material only.

## Directives
1. Every picture has a CREDITS.md line: source link, licence and date added, before use.
2. Photo parallax (34): never change what the photo shows. No added people or objects. Keep people flat.
   If an edge stretches, reduce the move rather than hide it.
3. Black and white stays black and white.
4. Newspapers (35): real headlines from a named public archive. An invented paper is allowed
   only inside a labelled dramatisation.
5. Archive TV (36): the clip plays at real speed, uncropped, and must be visibly moving.
   The clip itself needs its own rights entry.
6. Pulp covers (12): original artwork only. No real magazine titles.
7. Grain is added in the finish, not per shot (references/render-budget.md, shared finish).

## Gates
- ARCH-1: every picture has a CREDITS entry.
- EDGE-1: no stretched or doubled edges in the first and last frames.
- GRAIN-1: grain present at the finish stage.

## Render
Remotion or ffmpeg for parallax layers, Blender for the TV and print objects.
