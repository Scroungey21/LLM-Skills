# edits.py - Puts the changes that were painted in the studio onto the models that a script makes.
# WHAT:      edits/<model>.json lists cubes: [x, y, z, layer, flags, colour] for a cube that is painted or added, [x, y, z] for
#            one that is taken away. changed() gives the parts of a model with that list on them.
#            edits/originals holds the same models without the changes: the studio's "Original" button needs them.
# TALKS TO:  your script that makes the models calls changed(). tools/studio/voxel_file.gd writes the lists and has the same rules.
# EDIT HERE: nothing. The lists are made with the voxel painter of the studio.
import json
import os

import numpy as np

from voxels import LAYERS, Grid, Material

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
with open(os.path.join(ROOT, "tools", "studio", "studio_config.json"), encoding="utf-8") as _file:
    FOLDER = os.path.join(ROOT, json.load(_file)["edit_folder"])
ORIGINALS = os.path.join(FOLDER, "originals")


def changed(name, parts):
    """The parts of the model with the painted changes, or None if there are none. `parts` stays as it is."""
    path = os.path.join(FOLDER, name + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as file:
        lists = json.load(file)["parts"]
    return {part: (paint(grid, lists[part]), pivot) if part in lists else (grid, pivot) for part, (grid, pivot) in parts.items()}


def paint(grid, rows):
    places = np.array([row[:3] for row in rows])
    low = np.minimum(grid.low, places.min(0))
    high = np.maximum(grid.low + grid.cubes.shape, places.max(0) + 1)
    made = Grid(low, high, grid.per_cell)
    at = grid.low - low
    made.cubes[tuple(slice(a, a + size) for a, size in zip(at, grid.cubes.shape))] = grid.cubes
    known = {}
    for row, (x, y, z) in zip(rows, places - low):
        look = tuple(row[3:])
        if look and look not in known:
            tint = tuple(int(look[2][i:i + 2], 16) for i in (1, 3, 5))
            known[look] = Material(LAYERS[LAYERS.index(look[0])], tint, look[1]).number
        made.cubes[x, y, z] = known[look] if look else 0
    return made
