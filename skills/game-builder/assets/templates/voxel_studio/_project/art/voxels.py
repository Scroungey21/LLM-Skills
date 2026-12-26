# voxels.py - A small voxel modeller for Blender: paint cubes in a grid, get a light mesh.
# WHAT:      Grid holds one material number per cube. mesh_data() keeps only faces you can see, joins flat
#            neighbours of the same material into one rectangle, and bakes corner shade into the vertices.
# TALKS TO:  your script that describes the models. The studio (tools/studio) and the shader of the game read what is stored here:
#            COLOR rgb = tint, a = corner shade.  UV.x = texture layer + 16 crew colour + 32 glow + 64 metal (both: a gem).
#            UV.y = cubes per cell. Texture coordinates are not stored: the shader takes them from the position.
# EDIT HERE: nothing. The layers are "layers" in tools/studio/studio_config.json.
import json
import os

import bpy
import numpy as np

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "studio", "studio_config.json"), encoding="utf-8") as _file:
    LAYERS = json.load(_file)["layers"]
CREW, GLOW, METAL = 16, 32, 64
GEM = GLOW + METAL                                      # both together: a clear stone
SHADE = (0.42, 0.64, 0.83, 1.0)


class Material:
    """A texture layer with a tint (0 to 255 like in a paint program) and flags."""
    known = [None]

    def __init__(self, layer, tint=(255, 255, 255), flags=0):
        self.code = LAYERS.index(layer) + flags
        self.tint = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in tint]
        self.number = len(Material.known)
        Material.known.append(self)


class Grid:
    """Cubes from `low` to `high` (x right, y up, z toward the viewer). X, Y, Z are the middles of the cubes."""

    def __init__(self, low, high, per_cell):
        self.low, self.per_cell = np.array(low), per_cell
        self.cubes = np.zeros(np.array(high) - self.low, np.int16)
        self.X, self.Y, self.Z = np.meshgrid(*[np.arange(l, h) + 0.5 for l, h in zip(low, high)], indexing="ij")

    def put(self, material, where):
        self.cubes[where] = material.number if material else 0

    def paint(self, material, where):
        """Changes the material of cubes that are already there."""
        self.cubes[where & (self.cubes > 0)] = material.number

    def box(self, material, x0, x1, y0, y1, z0, z1):
        self.put(material, self.inside(x0, x1, y0, y1, z0, z1))

    def inside(self, x0, x1, y0, y1, z0, z1):
        return ((self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1) & (self.Z > z0) & (self.Z < z1))

    def shell(self, material, where):
        """A layer one cube thick around what is there now, only where `where` is true."""
        full = np.pad(self.cubes > 0, 1)
        around = np.zeros_like(full)
        for axis in range(3):
            around |= np.roll(full, 1, axis) | np.roll(full, -1, axis)
        self.put(material, around[1:-1, 1:-1, 1:-1] & (self.cubes == 0) & where)

    def halved(self):
        """The same model with cubes twice as big, for the low tier."""
        low = np.floor(self.low / 2).astype(int) * 2
        high = np.ceil((self.low + self.cubes.shape) / 2).astype(int) * 2
        full = np.zeros(high - low, np.int16)
        at = self.low - low
        full[at[0]:at[0] + self.cubes.shape[0], at[1]:at[1] + self.cubes.shape[1], at[2]:at[2] + self.cubes.shape[2]] = self.cubes
        blocks = full.reshape(full.shape[0] // 2, 2, full.shape[1] // 2, 2, full.shape[2] // 2, 2).transpose(0, 2, 4, 1, 3, 5)
        blocks = blocks.reshape(*blocks.shape[:3], 8)
        small = Grid(low // 2, high // 2, self.per_cell / 2)
        for number in range(1, len(Material.known)):
            count = (blocks == number).sum(-1)
            small.cubes = np.where((count >= 2) & (count >= (blocks == small.cubes[..., None]).sum(-1) * (small.cubes > 0)), number, small.cubes)
        small.cubes[(blocks > 0).sum(-1) < 2] = 0
        return small


def mesh_data(grid, pivot, with_shade=True):
    """Triangles as plain lists: corner positions, and per corner a tint, a shade and the two UV numbers."""
    full = np.pad(grid.cubes, 1)
    solid = full > 0
    corners, faces, paint, codes = [], [], [], []
    for axis in range(3):
        u_axis, v_axis = (axis + 1) % 3, (axis + 2) % 3
        for side in (1, -1):
            hidden = np.roll(solid, -side, axis)
            shown = solid & ~hidden
            shade = np.full((4, *full.shape), 3, np.int64)
            if with_shade:
                for index, (du, dv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    beside = np.roll(hidden, -du, u_axis)
                    above = np.roll(hidden, -dv, v_axis)
                    corner = np.roll(beside, -dv, v_axis)
                    shade[index] = np.where(beside & above, 0, 3 - beside.astype(np.int8) - above - corner)
            key = full.astype(np.int64) * 256 + shade[0] + shade[1] * 4 + shade[2] * 16 + shade[3] * 64
            key = np.moveaxis(np.where(shown, key, 0), (axis, u_axis, v_axis), (0, 1, 2))
            for layer in np.nonzero(key.any((1, 2)))[0]:
                for u, v, wide, tall, value in join_flat(key[layer].copy()):
                    add_rectangle(grid, pivot, axis, side, layer, u, v, wide, tall, value, corners, faces, paint, codes)
    return corners, faces, paint, codes


def join_flat(key):
    """Rectangles of equal cubes. Joins only along a direction in which the corner shade stays the same."""
    for u, v in zip(*np.nonzero(key)):
        value = key[u, v]
        if value == 0:
            continue
        a, b, c, d = value & 3, value >> 2 & 3, value >> 4 & 3, value >> 6 & 3
        wide = tall = 1
        if a == d and b == c:
            while v + tall < key.shape[1] and key[u, v + tall] == value:
                tall += 1
        if a == b and c == d:
            while u + wide < key.shape[0] and (key[u + wide, v:v + tall] == value).all():
                wide += 1
        key[u:u + wide, v:v + tall] = 0
        yield u, v, wide, tall, int(value)


def add_rectangle(grid, pivot, axis, side, layer, u, v, wide, tall, value, corners, faces, paint, codes):
    material = Material.known[value >> 8]
    shades = [SHADE[value >> shift & 3] for shift in (0, 2, 4, 6)]
    start = len(corners)
    for du, dv in ((0, 0), (wide, 0), (wide, tall), (0, tall)):
        point = np.zeros(3)
        point[axis] = layer + (1 if side > 0 else 0)
        point[(axis + 1) % 3], point[(axis + 2) % 3] = u + du, v + dv
        x, y, z = (point - 1 + grid.low - pivot) / grid.per_cell
        corners.append((x, -z, y))                               # Blender is z up; the exporter turns it back
    order = [0, 1, 2, 3] if side > 0 else [3, 2, 1, 0]
    # Cut the rectangle along the diagonal that keeps corner shade smooth.
    if shades[order[0]] + shades[order[2]] < shades[order[1]] + shades[order[3]]:
        order = order[1:] + order[:1]
    for triangle in ((0, 1, 2), (0, 2, 3)):
        faces.append([start + order[k] for k in triangle])
        for k in triangle:
            paint.append((*material.tint, shades[order[k]]))
            codes.append((material.code, 1 - grid.per_cell))     # the exporter turns v into 1 - v


def make_object(name, grid, pivot, parent=None, parent_pivot=(0, 0, 0), with_shade=True):
    corners, faces, paint, codes = mesh_data(grid, np.array(pivot, float), with_shade)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)
    mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(paint, np.float32).ravel())
    mesh.uv_layers.new(name="Code").data.foreach_set("uv", np.array(codes, np.float32).ravel())
    mesh.materials.append(bpy.data.materials.get("voxel") or bpy.data.materials.new("voxel"))
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    away = (np.array(pivot, float) - np.array(parent_pivot, float)) / grid.per_cell
    thing.location = (away[0], -away[2], away[1])
    thing.parent = parent
    return thing, len(faces)


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False, export_texcoords=True,
                              export_normals=True, export_tangents=False, export_materials="PLACEHOLDER", export_animations=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_skins=False, export_morph=False)


def clear():
    for thing in list(bpy.data.objects):
        bpy.data.objects.remove(thing)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
