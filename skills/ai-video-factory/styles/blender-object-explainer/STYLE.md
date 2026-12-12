---
id: blender-object-explainer
status: ready
recipes: [06, 28, 29, 42]
formats: [documentary-long-form, short-vertical]
---
# Blender object explainer

## Can do
Real objects in 3D: exploded parts sliding apart on one axis, a turntable product, a see-through
anatomy, a physical chain reaction (dominoes, mechanisms).

## Not for
Anatomy or machinery guessed from memory. Recipe 06's own note: an earlier hand-built shark looked childish.

## Directives
1. Models are measured, sourced (manufacturer specification or CC0 scan), or the user's own. Log each in CREDITS.md.
2. Exploded view (29): parts move along one axis with even gaps. Nothing passes through another part.
   Label text comes from a spec sheet, not from memory.
3. Physics (42): bake the simulation before rendering, and show the playback to the user first.
   The render must match the approved bake.
4. Turntable (28): the label must read the right way round from the camera. Check it with a still.
5. X-ray shells (06): real transparent material, not a flat overlay. The inside is a real model.

## Camera
Orbit up to 40 degrees, push-in on the detail, impact only for a real physical event.

## Gates
- MODEL-1: model source and licence logged.
- PHYS-1: bake hash recorded and playback shown before render.
- LABEL-1: labels read correctly in the approval still.

## Render
Blender (Cycles for stills and hero shots, EEVEE for simple parts). Shared render rules apply (references/render-budget.md).
