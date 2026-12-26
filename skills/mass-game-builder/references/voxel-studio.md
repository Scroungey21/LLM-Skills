# Voxel studio: an editor for the owner, inside the game project

A ready editor in `assets/templates/voxel_studio/` (Godot 4.7, GDScript; Blender 5 for the final render). Three tabs:
**Scenes** (place, pose, camera, lights, title, final render), **Models** (paint, add and remove cubes, apply to the game,
go back to the original) and **Pictures** (flat PNG pixel editing). The player of the game never sees it.

## When to offer it

Offer it for a voxel game on Godot, when the owner wants to change models or pictures by hand, or needs store pictures
made from the game's own models. Offer once, in one or two lines. Install only after a yes.

## Ask before adding

Ask the owner before adding any asset, or a version of one, to the editor. This covers a model, picture or scene, a copy,
a recolour and a new variant. Do not write paths into `registry.json` under `in`, and do not answer the studio's
"New in the project" question for the owner. A no stays a no.

## Install

1. Copy what is inside the template folder into the project root: `tools/studio/`, `_project/studio.cmd`,
   `_project/art/voxels.py` and `edits.py`,
   `_project/.gdignore`, `tests/test_studio.gd`. Check first that none of these files exist.
   Delete the test if the project has no GUT addon.
2. Write `tools/studio/studio_config.json` for this game (below). Do not change the scripts for game content.
3. Set the environment variable `GODOT`, or the line `GODOT` in `_project/studio.cmd`.
4. Put an empty `.gdignore` in `temp/`. Add `tools/*, temp/*, _project/*, tests/*` to `exclude_filter` of every export
   preset. Add the folders to `ARCHITECTURE.md`.
5. If Godot never opened the project, run `godot --headless --path . --import` once.
6. Start `_project/studio.cmd`. It lists the files it found. The owner ticks the ones to hold.

The launcher keeps `TEMP`, `TMP` and `APPDATA` of the studio under `temp/studio` in the project.

## What to set in the config

The shipped file is a small working example. All folders count from the project folder.

| Key | Meaning |
|---|---|
| `game`, `blender` | Window title; places where Blender can be |
| `model_folders`, `own_model_folder` | Where `.glb` models are; where "Copy as new model" writes. Model names are unique and lie directly in a folder |
| `picture_folders`, `game_folders` | PNG files to edit; folders that Godot imports again after a save |
| `scene_folder`, `title_folder`, `output_folder`, `title_scenes` | Scene files, title renders, finished pictures, which scenes are titles |
| `layers`, `layer_names` | Surfaces of a cube, at most 16. The order is stored in every model: add at the end only |
| `model_shader`, `model_shader_pictures` | The game's shader for "As in the game". Empty: a plain look |
| `characters` | Per model: `parts` (`on` = parent, `hand` = where a tool sits, `colour` = colour slot), `colour_slots`, `colours`, `new`. Optional: `heads` with `faces` (both or neither), `rope`. Part names match the meshes in the file |
| `tools` | Models a character can hold, with `grip`, `turn`, `size` |
| `picture_sizes`, `crew_colour` | Named output sizes; preview colour of team-colour cubes |
| Optional: `tiles`, `tile_sheets`, `crumb_colours`, `switch_off` | `tiles` (`picture`, `columns`, `rows`, `cells`, `names`, `glowing`, `glow_light`) for block scenes; grid of tile pictures; colours of flying bits; autoloads to stop in the studio |

Fixed names: the head part is `Head`, face models start with `face_`, light versions end in `_low`, and parts with `Left`
and `Right` in the name mirror each other.

## The first model

The studio edits and copies models. It does not start one from nothing. Make it with `voxels.py`, for example as
`_project/art/make_models.py`, and run `blender --background --factory-startup --python _project/art/make_models.py`:

```python
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import edits, voxels as v
v.clear()
brown = v.Material("wood", (180, 120, 70))              # a layer from the config, a colour
grid = v.Grid((-4, 0, -4), (4, 8, 4), 4)                # cubes from low to high, 4 cubes in one world unit
grid.box(brown, -4, 4, 0, 8, -4, 4)
parts = {"Box": (grid, (0, 0, 0))}                      # name -> (cubes, pivot in cubes)
models = os.path.join(HERE, "..", "..", "models")
painted = edits.changed("crate", parts)                 # what was painted in the studio
jobs = [(parts, models)] if painted is None else [(parts, edits.ORIGINALS), (painted, models)]
for made, folder in jobs:
    v.clear()
    for name, (cubes, pivot) in made.items():
        v.make_object(name, cubes, pivot)               # a child part also takes parent and parent_pivot
    os.makedirs(folder, exist_ok=True)
    v.export(os.path.join(folder, "crate.glb"))
```

Keep both exports. The studio compares with the unpainted model in `edits.ORIGINALS`; without it, the next save after a
new run of the script loses the painting.

## What it cannot do

- It opens only `.glb` files in the `voxels.py` format: one mesh per part, rectangles of two triangles, 16-bit vertex
  colour (alpha is the corner shade), `UV.x` = layer and flags, `UV.y` = cubes per unit. MagicaVoxel exports, skinned
  meshes and ordinary modelled meshes do not open. For another format, rewrite `glb.gd` and `voxel_file.gd`.
- No animation timeline, no sound, no level layout for the game itself. Scenes are for pictures.
- Titles have the letters A to Z and the space only.
- `Quick picture` and `Final render` need Blender. A scene of lights only is the one exception.
- The launcher is for Windows. Elsewhere, run Godot on `res://tools/studio/studio.tscn`; that is not tested.

## Other engines

It runs in Godot only. Nothing of it works inside Unity, Unreal or a web engine. The Pictures tab edits plain PNG files,
so a bare `project.godot` next to them could edit another engine's pictures. That setup is not tested.
