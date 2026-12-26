# blender_render.py - Renders what the studio's scene editor shows, with real light: soft shadows, soft cube edges, light that bounces.
# WHAT:      knows nothing of the game. scene_stage.gd has already worked out where every shape, box, lamp and the camera are, and
#            this script draws exactly that. So the picture has the same frame as the preview.
# RUN:       blender --background --factory-startup --python tools/studio/blender_render.py -- <render.json>     (the studio does it)
# TALKS TO:  scene_stage.gd write_render_file() describes the file. composer.gd puts glow, title and background to the picture.
# EDIT HERE: SAMPLES: more is cleaner and slower. voxel_look(): plastic, metal and glow of the cubes.
import json
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

SAMPLES = {"final": 160, "quick": 24}
# Godot has y up, Blender z.
SWAP = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
CORNERS = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
SIDES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def place(numbers, looks=False):
    """The 12 numbers of a Transform3D (three columns, then the place). `looks`: a camera or sun, which look along -z in both programs."""
    turn = Matrix(np.array(numbers[:9]).reshape(3, 3).T.tolist())
    made = (SWAP @ turn @ (Matrix.Identity(3) if looks else SWAP.transposed())).to_4x4()
    made.translation = SWAP @ Matrix.Translation(numbers[9:]).translation
    return made


def new_material(name):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    main = next(node for node in made.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    return made, made.node_tree, main


def soften(tree, main, radius):
    soft = tree.nodes.new("ShaderNodeBevel")
    soft.samples = 6
    soft.inputs["Radius"].default_value = radius
    tree.links.new(soft.outputs[0], main.inputs["Normal"])


def voxel_look(glow_share):
    """One material for every model: colour and corner shade from the corners, metal and glow from the codes."""
    made, tree, main = new_material("voxel")
    link = tree.links.new

    def maths(operation, a, b=None):
        node = tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        for index, value in enumerate((a, b)):
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            elif value is not None:
                link(value, node.inputs[index])
        return node.outputs[0]

    colour = tree.nodes.new("ShaderNodeAttribute")
    colour.attribute_name = "Color"
    codes = tree.nodes.new("ShaderNodeUVMap")
    codes.uv_map = "UV"
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    link(codes.outputs[0], split.inputs[0])
    code = maths("ROUND", split.outputs[0])
    glow, metal = (maths("MODULO", maths("FLOOR", maths("DIVIDE", code, flag)), 2) for flag in (32, 64))
    shade = tree.nodes.new("ShaderNodeVectorMath")
    shade.operation = "SCALE"
    link(colour.outputs["Color"], shade.inputs[0])
    link(maths("ADD", maths("MULTIPLY", colour.outputs["Alpha"], 0.45), 0.55), shade.inputs["Scale"])
    link(shade.outputs[0], main.inputs["Base Color"])
    link(maths("MULTIPLY", metal, maths("SUBTRACT", 1, glow)), main.inputs["Metallic"])
    main.inputs["Roughness"].default_value = 0.42
    link(colour.outputs["Color"], main.inputs["Emission Color"])
    strength = maths("MULTIPLY", glow, maths("SUBTRACT", 2.2, maths("MULTIPLY", metal, 1.8)))
    link(maths("MULTIPLY", strength, glow_share), main.inputs["Emission Strength"])
    soften(tree, main, 0.055)
    return made


def tiles_look(picture, glow):
    made, tree, main = new_material("tiles")
    paint = tree.nodes.new("ShaderNodeTexImage")
    paint.image, paint.interpolation = bpy.data.images.load(picture, check_existing=True), "Closest"
    paint.image.alpha_mode = "CHANNEL_PACKED"
    tree.links.new(paint.outputs["Color"], main.inputs["Base Color"])
    tree.links.new(paint.outputs["Color"], main.inputs["Emission Color"])
    main.inputs["Emission Strength"].default_value = glow
    main.inputs["Roughness"].default_value = 0.8
    soften(tree, main, 0.07)
    return made


def box_look(metal, glow, rough, bevel):
    """For single boxes. Their colour is the colour of the object, so thousands of boxes need only a few materials."""
    made, tree, main = new_material("box")
    colour = tree.nodes.new("ShaderNodeObjectInfo").outputs["Color"]
    tree.links.new(colour, main.inputs["Base Color"])
    tree.links.new(colour, main.inputs["Emission Color"])
    main.inputs["Metallic"].default_value = metal
    main.inputs["Roughness"].default_value = rough
    main.inputs["Emission Strength"].default_value = glow
    soften(tree, main, bevel)
    return made


def show(data, matrix):
    thing = bpy.data.objects.new("thing", data)
    bpy.context.scene.collection.objects.link(thing)
    thing.matrix_world = matrix
    return thing


def shapes(plan):
    """The meshes: for every corner of a triangle its place, colour, shade and the two numbers of the UV."""
    numbers = np.fromfile(plan["shapes"], np.float32).reshape(-1, 9)
    looks = {"voxel": voxel_look(plan["glow_share"])}
    if plan["tiles"]:
        looks.update({"tiles": tiles_look(plan["tiles"], 0.0), "glowing tiles": tiles_look(plan["tiles"], 1.5)})
    made = {}
    for draw in plan["draws"]:
        key = (draw["from"], draw["look"])
        if key not in made:
            rows = numbers[draw["from"]:draw["from"] + draw["count"]]
            mesh = bpy.data.meshes.new("shape")
            # The corners of a front side go the other way round in Godot.
            order = np.arange(len(rows)).reshape(-1, 3)[:, ::-1]
            mesh.from_pydata(rows[:, [0, 2, 1]] * (1, -1, 1), [], order.tolist())
            flat = rows[order.ravel()]
            mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", flat[:, 3:7].ravel())
            uv = flat[:, 7:9] if draw["look"] == "voxel" else flat[:, 7:9] * (1, -1) + (0, 1)
            mesh.uv_layers.new(name="UV").data.foreach_set("uv", uv.astype(np.float32).ravel())
            mesh.materials.append(looks[draw["look"]])
            made[key] = mesh
        show(made[key], place(draw["place"]))


def boxes(plan):
    looks, meshes = {}, {}
    for one in plan["boxes"]:
        size, colour, look = tuple(one[12:15]), one[15:18], tuple(one[18:22])
        if look not in looks:
            looks[look] = box_look(*look)
        if (size, look) not in meshes:
            mesh = meshes[size, look] = bpy.data.meshes.new("box")
            mesh.from_pydata(CORNERS, [], SIDES)
            mesh.transform(Matrix.Diagonal((size[0], size[2], size[1], 1)))
            mesh.materials.append(looks[look])
        show(meshes[size, look], place(one[:12])).color = (*colour, 1)


def lights(plan):
    for one in plan["lights"]:
        data = bpy.data.lights.new("light", "SUN" if one["kind"] == "sun" else "POINT")
        data.energy, data.color = one["power"], one["colour"]
        if one["kind"] == "sun":
            data.angle = np.radians(one["soft"])
        else:
            data.shadow_soft_size = one["soft"]
        show(data, place(one["place"], True))
    world = bpy.data.worlds.new("soft")
    world.use_nodes = True
    back = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
    back.inputs["Color"].default_value = (*plan["soft_light"]["colour"], 1)
    back.inputs["Strength"].default_value = plan["soft_light"]["power"]
    bpy.context.scene.world = world


def use_graphics_card(scene):
    settings = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            settings.compute_device_type = kind
        except TypeError:
            continue
        settings.get_devices()
        if any(device.type == kind for device in settings.devices):
            for device in settings.devices:
                device.use = device.type == kind
            scene.cycles.device = "GPU"
            return


def main():
    began = time.perf_counter()
    with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as file:
        plan = json.load(file)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    use_graphics_card(scene)
    scene.cycles.samples = SAMPLES[plan["quality"]]
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = plan["size"]
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGBA"
    shapes(plan)
    boxes(plan)
    lights(plan)
    camera = bpy.data.cameras.new("eye")
    camera.lens, camera.clip_end = plan["lens"], 2000
    scene.camera = show(camera, place(plan["camera"], True))
    scene.render.filepath = plan["to"]
    built = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {plan['to']} set up in {built - began:.0f} s, rendered in {time.perf_counter() - built:.0f} s", flush=True)


main()
