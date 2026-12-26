# scene_stage.gd - Turns a scene file into things that stand in a 3D world, and writes the same things down for Blender.
# WHAT:      show_scene() builds what changed since the last time and leaves the rest. Everything in a scene is one of:
#              model    a voxel model. A model named in "characters" of the config has joints, a face, colours and a held tool
#              words    text in thick blocks          box      one block of one colour
#              crumbs   flying bits around a point    scatter  many small models that belong together
#              blocks   blocks made of the tiles of a tile sheet            light    a lamp or a sun
#            write_render_file() lists every shape with the place it has here, so the final render cannot differ from the preview.
#            Lamps are in watts, as in Blender, and are worked out for Godot here.
# TALKS TO:  voxel_file.gd (shapes), scene_editor.gd (calls it), blender_render.py (reads the render file).
# EDIT HERE: how a kind of thing is built: _build_<type>(). What a character can do: "characters" in studio_config.json.
extends Node3D

const Files := preload("files.gd")
const VoxelFile := preload("voxel_file.gd")
const VOXEL_LOOK := preload("voxel_preview.gdshader")
const BOX_LOOK := preload("box_preview.gdshader")
const TOOL := "Tool"
## How much of their light glowing cubes give in a dark scene.
const GLOW_SHARE := 0.45
const SIDES: Array[Vector3] = [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]


class Shown:
	var row := {}
	var root: Node3D
	## Name of a part -> the node of its joint.
	var joints := {}
	## [node, mesh, look, name of the part]: look is voxel, tiles or glowing tiles.
	var shapes := []
	## [node, list of boxes]: a box is [Transform3D, size, colour, metal, glow, rough, bevel].
	var boxes := []


## Id of a thing -> Shown.
var things := {}

var _files := {}
var _meshes := {}
var _letters: Dictionary = Files.read_json(Files.path(Files.config.lettering))
var _voxel_look := ShaderMaterial.new()
var _box_look := ShaderMaterial.new()
var _tile_looks := {}
var _cube := BoxMesh.new()


func _init() -> void:
	_voxel_look.shader = VOXEL_LOOK
	_voxel_look.set_shader_parameter("glow_share", GLOW_SHARE)
	_box_look.shader = BOX_LOOK
	_cube.material = _box_look
	var picture: String = Files.config.get("tiles", {}).get("picture", "")
	if not picture:
		return
	var sheet := ImageTexture.create_from_image(Image.load_from_file(Files.path(picture)))
	for is_glowing: bool in [false, true]:
		var look := StandardMaterial3D.new()
		look.albedo_texture = sheet
		look.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		look.roughness = 0.8
		look.emission_enabled = is_glowing
		look.emission_texture = sheet
		look.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		look.emission = Color.WHITE
		look.emission_energy_multiplier = 1.5
		_tile_looks["glowing tiles" if is_glowing else "tiles"] = look


func show_scene(scene: Dictionary) -> void:
	var wanted := {}
	for row: Dictionary in scene.objects:
		wanted[row.id] = true
		if things.has(row.id) and things[row.id].row == row:
			continue
		_forget(row.id)
		var shown := Shown.new()
		shown.row = copy_of(row)
		shown.root = Node3D.new()
		add_child(shown.root)
		shown.root.visible = not row.get("hidden", false)
		things[row.id] = shown
		call("_build_" + row.type, shown, row)
	for id: String in things.keys():
		if not wanted.has(id):
			_forget(id)


func _forget(id: String) -> void:
	if things.has(id):
		things[id].root.free()
		things.erase(id)


## A copy whose long lists are shared: nobody changes those in place.
static func copy_of(row: Dictionary) -> Dictionary:
	var made := row.duplicate()
	for key: String in made:
		if key != "cubes" and key != "items" and (made[key] is Dictionary or made[key] is Array):
			made[key] = made[key].duplicate(true)
	return made


## Reads the models again that the voxel painter changed.
func forget_models() -> void:
	_files.clear()
	_meshes.clear()
	for id: String in things.keys():
		_forget(id)


# --- small helpers ---

static func to_vector(list: Variant, fallback := Vector3.ZERO) -> Vector3:
	return Vector3(list[0], list[1], list[2]) if list is Array and list.size() == 3 else fallback


static func turn_of(list: Variant) -> Basis:
	return Basis.from_euler(to_vector(list) * PI / 180.0)


static func _put(node: Node3D, row: Dictionary, has_size := true) -> void:
	node.transform = Transform3D(turn_of(row.get("turn")).scaled_local(Vector3.ONE * (float(row.get("size", 1.0)) if has_size else 1.0)), to_vector(row.place))


## The file of a model, by its name.
static func model_path(model: String) -> String:
	for folder: String in Files.config.model_folders:
		if FileAccess.file_exists(Files.path(folder).path_join(model + ".glb")):
			return folder.path_join(model + ".glb")
	return ""


func model_file(model: String) -> VoxelFile:
	if not _files.has(model):
		var file := VoxelFile.new()
		file.open(model_path(model), true)
		_files[model] = file
	return _files[model]


func _mesh(model: String, part: String, crew: Color, is_flat: bool) -> ArrayMesh:
	var key := [model, part, crew, is_flat]
	if not _meshes.has(key):
		var file := model_file(model)
		_meshes[key] = VoxelFile.mesh_of(file.shape_of(file.parts[part]), crew, is_flat)
	return _meshes[key]


func _show_part(shown: Shown, parent: Node3D, model: String, part: String, crew: Color, is_flat: bool, called: String) -> void:
	if not model_file(model).parts.has(part):
		return
	_show_shape(shown, parent, _mesh(model, part, crew, is_flat), "voxel", called)


func _show_shape(shown: Shown, parent: Node3D, mesh: Mesh, look: String, called: String) -> void:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = _voxel_look if look == "voxel" else _tile_looks[look]
	parent.add_child(piece)
	shown.shapes.append([piece, mesh, look, called])


func _show_boxes(shown: Shown, parent: Node3D, list: Array) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = _cube
	many.instance_count = list.size()
	for index in list.size():
		var box: Array = list[index]
		many.set_instance_transform(index, box[0] * Transform3D(Basis.from_scale(box[1]), Vector3.ZERO))
		many.set_instance_color(index, box[2].srgb_to_linear())
		many.set_instance_custom_data(index, Color(box[3], box[4], box[5]))
	var holder := MultiMeshInstance3D.new()
	holder.multimesh = many
	parent.add_child(holder)
	shown.boxes.append([holder, list])


# --- the kinds of things ---

func _build_model(shown: Shown, row: Dictionary) -> void:
	_put(shown.root, row)
	var file := model_file(row.model)
	var character: Dictionary = Files.config.characters.get(row.model, {})
	var is_flat: bool = row.get("flat", false)
	if character.is_empty():
		for part: String in ([row.part] if row.get("part") else file.parts.keys()):
			var joint := Node3D.new()
			shown.root.add_child(joint)
			joint.position = file.parts[part].at if not row.get("part") else Vector3.ZERO
			if row.get("pose", {}).has(part):
				joint.basis = turn_of(row.pose[part])
			shown.joints[part] = joint
			_show_part(shown, joint, row.model, part, Color(row.get("colours", {}).get("main", "#ffffff")), is_flat, part)
		return
	for part: String in character.parts:
		var about: Dictionary = character.parts[part]
		var joint := Node3D.new()
		var parent: String = about.get("on", "")
		(shown.joints[parent] if parent else shown.root).add_child(joint)
		joint.position = file.parts[part].at - (file.parts[parent].at if parent else Vector3.ZERO) + to_vector(about.get("nudge"))
		joint.basis = turn_of(row.get("pose", {}).get(part))
		shown.joints[part] = joint
		var colours: Dictionary = row.get("colours", {})
		var crew := Color(colours.get(about.get("colour", "main"), "#ffffff"))
		if part == "Head" and character.has("heads"):
			_show_part(shown, joint, row.face if row.get("face") else row.model, row.get("head", "Head"), crew, is_flat, part)
		else:
			_show_part(shown, joint, row.model, part, crew, is_flat, part)
	if row.get("held"):
		_hold(shown, row.held, character)
	if row.get("rope", false) and character.has("rope"):
		_show_boxes(shown, _still_node(shown), _rope(to_vector(row.place), row.size, character.rope))


# The tool turns around the point of its handle that is in the hand.
func _hold(shown: Shown, held: Dictionary, character: Dictionary) -> void:
	var joint := Node3D.new()
	shown.joints[held.hand].add_child(joint)
	joint.transform = Transform3D(turn_of(held.get("turn")).scaled_local(Vector3.ONE * held.size), to_vector(character.parts[held.hand].hand))
	shown.joints[TOOL] = joint
	var file := model_file(held.model)
	for part: String in file.parts:
		var piece := Node3D.new()
		joint.add_child(piece)
		piece.position = file.parts[part].at - to_vector(held.get("grip"))
		_show_part(shown, piece, held.model, part, Color.WHITE, false, TOOL)


# A node that does not turn or grow with the thing it belongs to.
func _still_node(shown: Shown) -> Node3D:
	var still := Node3D.new()
	still.top_level = true
	shown.root.add_child(still)
	return still


func _rope(place: Vector3, size: float, about: Dictionary) -> Array:
	var start := place + to_vector(about.from) * size
	var way := to_vector(about.way)
	var thick: float = about.thick * size
	var steps := int(way.length() / (thick * 0.7))
	var lean := atan2(-way.x, way.y)
	var list := []
	var colours: Array = about.get("colours", ["#c0c0c0", "#808080"])
	for step in steps + 1:
		var is_light := step % 2 == 1
		var turn := Basis(Vector3.BACK, lean + deg_to_rad(-14.0 if is_light else 14.0))
		list.append([Transform3D(turn, start + way * step / steps), Vector3(thick, thick * 0.95, thick), Color(colours[0 if is_light else 1]), 0.0, 0.0, 0.8, 0.04])
	return list


func _build_scatter(shown: Shown, row: Dictionary) -> void:
	shown.root.position = to_vector(row.get("place"))
	for item: Array in row.items:
		var piece := Node3D.new()
		shown.root.add_child(piece)
		piece.transform = Transform3D(turn_of(item.slice(5, 8)).scaled_local(Vector3.ONE * float(item[8])), to_vector(item.slice(2, 5)))
		_show_part(shown, piece, item[0], item[1], Color.WHITE, true, "")


func _build_box(shown: Shown, row: Dictionary) -> void:
	_put(shown.root, row, false)
	_show_boxes(shown, shown.root, [[Transform3D.IDENTITY, to_vector(row.size), Color(row.colour), row.metal, row.glow, row.rough, row.bevel]])


func _build_crumbs(shown: Shown, row: Dictionary) -> void:
	_put(shown.root, row, false)
	var dice := RandomNumberGenerator.new()
	dice.seed = int(row.seed)
	var list := []
	var tones: Array = Files.config.get("crumb_colours", ["#d0d0d0", "#a0a0a0", "#707070"])
	for number in int(row.count):
		var way := dice.randf_range(-0.4, PI + 0.4)
		var far: float = dice.randf_range(1.0, 5.2) * row.size
		var place := Vector3(cos(way) * far * 1.35, sin(way) * far * 0.75, dice.randf_range(-2.0, 2.4))
		var big: float = (pow(dice.randf(), 2.0) * 0.34 + 0.12) * row.size
		var turn := Basis.from_euler(Vector3(dice.randf(), dice.randf(), dice.randf()) * PI * 0.5)
		list.append([Transform3D(turn, place), Vector3.ONE * big, Color(tones[dice.randi() % tones.size()]), 0.0, 0.12, 0.7, 0.03])
	_show_boxes(shown, shown.root, list)


## Which blocks the words are made of: Vector2i(column, row from the top), and how wide they are.
func letters_of(words: String) -> Array:
	var found := {}
	var column := 0
	for letter in words.to_upper():
		var glyph: Array = _letters.glyphs.get(letter, _letters.glyphs[" "])
		for row in glyph.size():
			for index: int in glyph[row].length():
				if glyph[row][index] == "#":
					found[Vector2i(column + index, row)] = true
		column += glyph[0].length() + 1
	return [found, maxi(1, column - 1)]


# Every block of a letter is four small ones, some stand out a little. Behind the face is a darker body, a little down and right.
func _build_words(shown: Shown, row: Dictionary) -> void:
	_put(shown.root, row, false)
	var look: Dictionary = _letters.styles[row.style]
	var letters := letters_of(row.text)
	var wide: int = letters[1]
	var pixel: float = row.size
	var half := pixel * 0.5
	var dice := RandomNumberGenerator.new()
	dice.seed = int(row.seed)
	var specks := {}
	var inner: Array = letters[0].keys().filter(func(spot: Vector2i) -> bool: return spot.y > 1 and spot.y < 10)
	for number in (row.text.length() + 1 if look.gems and inner else 0):
		specks[inner[dice.randi() % inner.size()] * 2 + Vector2i.ONE] = true
	var list := []
	for spot: Vector2i in letters[0]:
		for inside in 4:
			@warning_ignore("integer_division")
			var fine := spot * 2 + Vector2i(inside % 2, inside / 2)
			var is_edge := false
			for way: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var near := fine + way
				is_edge = is_edge or not letters[0].has(Vector2i(floori(near.x / 2.0), floori(near.y / 2.0)))
			var x := (fine.x + 0.5 - wide) * half
			var y := -(fine.y + 0.5) * half
			var tone := Color(look.bands[mini(3, int((fine.y + dice.randf() * 1.6) / 22.0 * 4.0))])
			tone = _shaded(tone, 0.93 + 0.12 * snappedf(dice.randf(), 0.1))
			var jut: float = 0.0 if is_edge else [0.0, 0.0, 0.1, 0.22][dice.randi() % 4] * pixel
			list.append([Transform3D(Basis.IDENTITY, Vector3(x, y, jut * 0.5)), Vector3(half * 1.01, half * 1.01, pixel * 1.6 + jut), tone,
					look.metal, look.glow, look.rough, pixel * 0.07])
			list.append([Transform3D(Basis.IDENTITY, Vector3(x + pixel * 0.2, y - pixel * 0.34, -pixel * 2.0)), Vector3(half * 1.01, half * 1.01, pixel * 2.6),
					_shaded(Color(look.body), 0.9 + 0.2 * snappedf(dice.randf(), 0.1)), 0.0, 0.0, 0.65, pixel * 0.05])
			if specks.has(fine):
				list.append([Transform3D(Basis(Vector3.BACK, PI * 0.25), Vector3(x, y, pixel)), Vector3(half * 1.3, half * 1.3, half * 0.9),
						Color(_letters.gems[dice.randi() % _letters.gems.size()]), 0.0, 0.5, 0.1, pixel * 0.14])
	_show_boxes(shown, shown.root, list)


static func _shaded(tone: Color, share: float) -> Color:
	return Color8(clampi(roundi(tone.r8 * share), 0, 255), clampi(roundi(tone.g8 * share), 0, 255), clampi(roundi(tone.b8 * share), 0, 255))


# Blocks: x, y, front, how deep, number of the tile. Every block shows one of the cells of its tile.
func _build_blocks(shown: Shown, row: Dictionary) -> void:
	_put(shown.root, row, false)
	if _tile_looks.is_empty():
		return
	var key := [row.cubes.size(), row.cubes.hash()]
	if not _meshes.has(key):
		_meshes[key] = _block_meshes(row.cubes)
	for look: String in _meshes[key]:
		_show_shape(shown, shown.root, _meshes[key][look], look, "")


func _block_meshes(cubes: Array) -> Dictionary:
	var tiles: Dictionary = Files.config.tiles
	var cells := int(tiles.cells)
	var made := {}
	for is_glowing: bool in [false, true]:
		var points := PackedVector3Array()
		var normals := PackedVector3Array()
		var spots := PackedVector2Array()
		for at in range(0, cubes.size(), 5):
			var tile := int(cubes[at + 4])
			if (tiles.names[tile] in tiles.glowing) != is_glowing:
				continue
			var deep: float = cubes[at + 3]
			var size := Vector3(0.995, 0.995, deep)
			var middle := Vector3(cubes[at], cubes[at + 1], cubes[at + 2] - deep * 0.5)
			for side in SIDES:
				var is_level := side.y != 0.0
				var across := Vector3.RIGHT if side.x == 0.0 else Vector3.BACK
				var up := Vector3.BACK if is_level else Vector3.UP
				var down := floori(-float(cubes[at + 2])) if is_level and is_glowing else floori(-float(cubes[at + 1]))
				@warning_ignore("integer_division")
				var cell := Vector2(tile % int(tiles.columns), tile / int(tiles.columns)) + Vector2(posmod(floori(cubes[at]), cells), posmod(down, cells)) / cells
				for corner: Vector2 in ([Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]
						if across.cross(up).dot(side) > 0.0 else [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, -1)]):
					points.append(middle + (side + across * corner.x + up * corner.y) * 0.5 * size)
					normals.append(side)
					spots.append((cell + (Vector2(corner.x, -corner.y) * 0.48 + Vector2(0.5, 0.5)) / cells) / Vector2(tiles.columns, tiles.rows))
		if points:
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = points
			arrays[Mesh.ARRAY_NORMAL] = normals
			arrays[Mesh.ARRAY_TEX_UV] = spots
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			mesh.set_meta("arrays", arrays)
			made["glowing tiles" if is_glowing else "tiles"] = mesh
	return made


func _build_light(shown: Shown, row: Dictionary) -> void:
	shown.root.transform = Transform3D(turn_of(row.get("turn")), to_vector(row.place))
	var light: Light3D
	if row.kind == "sun":
		light = DirectionalLight3D.new()
		light.light_energy = row.power / PI
		light.light_angular_distance = row.soft
		light.directional_shadow_max_distance = 80.0
	else:
		light = OmniLight3D.new()
		light.light_energy = row.power / (4.0 * PI * PI)
		light.omni_range = 60.0
		light.omni_attenuation = 2.0
		light.light_size = row.soft * 0.5
	light.light_color = Color(row.colour)
	light.shadow_enabled = row.kind == "sun" or row.power >= 60.0
	light.light_specular = 0.4
	shown.root.add_child(light)


# --- finding things ---

## The nearest thing on a line: {id, part, far}, or empty. Locked and hidden things and lights are passed over.
func pick(from: Vector3, way: Vector3, only := "") -> Dictionary:
	var best := {}
	for id: String in things:
		var shown: Shown = things[id]
		if (only and id != only) or not shown.root.visible or (shown.row.get("locked", false) and not only):
			continue
		for shape: Array in shown.shapes:
			var back: Transform3D = shape[0].global_transform.affine_inverse()
			if not shape[1].has_meta("triangles"):
				shape[1].set_meta("triangles", shape[1].generate_triangle_mesh())
			var hit: Dictionary = shape[1].get_meta("triangles").intersect_ray(back * from, (back.basis * way).normalized())
			if hit:
				best = _nearer(best, id, shape[3], from.distance_to(shape[0].global_transform * hit.position))
		for group: Array in shown.boxes:
			for box: Array in group[1]:
				var place: Transform3D = group[0].global_transform * box[0]
				var back := place.affine_inverse()
				var hit: Variant = AABB(-box[1] * 0.5, box[1]).intersects_ray(back * from, back.basis * way)
				if hit != null:
					best = _nearer(best, id, "", from.distance_to(place * hit))
	return best


static func _nearer(best: Dictionary, id: String, part: String, far: float) -> Dictionary:
	return {id = id, part = part, far = far} if best.is_empty() or far < best.far else best


## The box around a thing, in the space of its own root (part: only that joint and what hangs on it).
func box_of(id: String, part := "") -> AABB:
	var shown: Shown = things[id]
	var root: Node3D = shown.joints[part] if part and shown.joints.has(part) else shown.root
	var back := root.global_transform.affine_inverse()
	var box := AABB()
	for shape: Array in shown.shapes:
		if part and not root.is_ancestor_of(shape[0]):
			continue
		var here: AABB = back * shape[0].global_transform * shape[1].get_aabb()
		box = here if box.size == Vector3.ZERO else box.merge(here)
	for group: Array in shown.boxes:
		if group[0].get_parent() == shown.root and not part:
			var here: AABB = back * group[0].global_transform * group[0].multimesh.get_aabb()
			box = here if box.size == Vector3.ZERO else box.merge(here)
	return box if box.size != Vector3.ZERO else AABB(Vector3.ONE * -0.3, Vector3.ONE * 0.6)


# --- the file for Blender ---

static func _numbers(place: Transform3D) -> Array:
	var made := []
	for vector: Vector3 in [place.basis.x, place.basis.y, place.basis.z, place.origin]:
		made.append_array([vector.x, vector.y, vector.z])
	return made


static func _linear(tone: Color) -> Array:
	var light := tone.srgb_to_linear()
	return [light.r, light.g, light.b]


## `to`: the picture that Blender writes. Returns the path of the render file.
func write_render_file(scene: Dictionary, to: String, quality: String, scale: float) -> String:
	var shapes := PackedFloat32Array()
	var starts := {}
	var draws := []
	var boxes := []
	var lights := []
	for id: String in things:
		var shown: Shown = things[id]
		if not shown.root.visible:
			continue
		for shape: Array in shown.shapes:
			if not starts.has(shape[1]):
				var arrays: Array = shape[1].get_meta("arrays")
				var corners: Variant = arrays[Mesh.ARRAY_INDEX]
				@warning_ignore("integer_division")
				var first := shapes.size() / 9
				var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				var spots: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
				var colours: Variant = arrays[Mesh.ARRAY_COLOR]
				var count: int = corners.size() if corners else points.size()
				for step in count:
					var at: int = corners[step] if corners else step
					var tone: Color = colours[at] if colours else Color.WHITE
					shapes.append_array([points[at].x, points[at].y, points[at].z, tone.r, tone.g, tone.b, tone.a, spots[at].x, spots[at].y])
				starts[shape[1]] = [first, count]
			draws.append({from = starts[shape[1]][0], count = starts[shape[1]][1], look = shape[2], place = _numbers(shape[0].global_transform)})
		for group: Array in shown.boxes:
			for box: Array in group[1]:
				boxes.append(_numbers(group[0].global_transform * box[0]) + [box[1].x, box[1].y, box[1].z] + _linear(box[2]) + [box[3], box[4], box[5], box[6]])
		if shown.row.type == "light":
			lights.append({kind = shown.row.kind, place = _numbers(shown.root.global_transform), colour = _linear(Color(shown.row.colour)), power = shown.row.power, soft = shown.row.soft})
	var file := FileAccess.open(to.get_basename() + ".shapes", FileAccess.WRITE)
	file.store_buffer(shapes.to_byte_array())
	file.close()
	var camera := Transform3D(turn_of(scene.camera.turn), to_vector(scene.camera.place))
	Files.write_text(to.get_basename() + ".json", JSON.stringify({
		to = to, quality = quality, size = [roundi(scene.size[0] * scale), roundi(scene.size[1] * scale)], lens = scene.camera.lens, camera = _numbers(camera),
		soft_light = {colour = _linear(Color(scene.soft_light.colour)), power = scene.soft_light.power}, glow_share = GLOW_SHARE,
		tiles = Files.path(Files.config.tiles.picture) if _tile_looks else "", shapes = to.get_basename() + ".shapes", draws = draws, boxes = boxes, lights = lights}))
	return to.get_basename() + ".json"
