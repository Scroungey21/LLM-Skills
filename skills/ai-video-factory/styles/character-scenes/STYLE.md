---
id: character-scenes
status: ready
recipes: [11, 14, 15, 21]
formats: [documentary-long-form, short-vertical]
---
# Character scenes (low-poly adaptation)

## Can do
Low-poly figures held in a frozen moment, with the camera doing the directing: an impact, a slow
measured sway for intensity, a card reveal, a figure adrift under a menu.

## Adaptation
The source recipes (11, 14, 15, 21) call for realistic models: a survival character, an astronaut
model, a hand from an arms pack. This style replaces each with a low-poly rigged figure built to one
shared rig standard, with the same polygon budget for every character. Realistic human likeness is
not used.

## Directives
1. Low-poly only. No photoreal faces, and never the likeness of a real person.
2. Any staged moment is labelled "reconstruction" on screen. No invented speech presented as real.
3. Impact moves follow camera-and-motion.md (flash, recoil, shake, ease back).
4. Slow measured sway is at most 1 degree per second.
5. Third-party packs (recipe 21's arms pack, its wooden study) need a licence entry. If the licence
   is unclear, build a low-poly hand and mannequin procedurally.
6. The statue (11) is a sale or product look. Use it only when the subject is a sourced object for sale.

## Gates
- LOWPOLY-1: no photoreal human faces. Bite test: a realistic face must fail.
- RECON-1: reconstruction label present on staged moments.
- ASSET-1: pack licence logged.

## Render
Blender with the shared rig standard. Batch per scene.
