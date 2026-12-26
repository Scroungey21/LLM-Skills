# voxel_file.gd - One voxel model as cubes that can be painted, added and taken away, and its way back into the game.
# WHAT:      opens a .glb, finds the cubes behind its rectangles, and builds the same rectangles from cubes again (the method
#            of _project/art/voxels.py, step by step, so that a model nobody touched comes out the same).
#            Changes are kept as a list of cubes in <edit folder>/<model>.json: save(). apply() writes them into the .glb that
#            the game loads and keeps the first file in <edit folder>/originals. revert() puts that file back.
#            _project/art/edits.py reads the same lists, so a change survives when a script makes the models anew.
# TALKS TO:  glb.gd, files.gd. voxel_painter.gd edits, scene_stage.gd shows, _project/art/edits.py is the Python side.
# EDIT HERE: SHADE: how dark corners are (the same numbers as in voxels.py).
extends RefCounted

const Glb := preload("glb.gd")
const Files := preload("files.gd")
const SHADE: Array[float] = [0.42, 0.64, 0.83, 1.0]
const CREW := 16
const GLOW := 32
const METAL := 64
## The six ways out of a cube: axis 0 to 2, first to the plus side.
const WAYS: Array[Vector3i] = [Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]


class Part:
	var name := ""
	var at := Vector3.ZERO
	var per_cell := 4
	var has_shade := true
	## False for floors: nobody sees them from below, so they have no lower side.
	var has_underside := true
	## Corners that lie a hair beside their place, so that two models that touch do not flicker: corner -> how far beside.
	var nudges := {}
	## The cube with the smallest numbers in the box, and how many cubes the box has each way.
	var low := Vector3i.ZERO
	var size := Vector3i.ZERO
	## The number of the material of every cube, 0 for none: now, and as the model came.
	var cubes := PackedInt32Array()
	var first := PackedInt32Array()

	func index(cube: Vector3i) -> int:
		var at_box := cube - low
		return at_box.x + size.x * (at_box.y + size.y * at_box.z)

	func has(cube: Vector3i) -> bool:
		var at_box := cube - low
		return at_box.x >= 0 and at_box.y >= 0 and at_box.z >= 0 and at_box.x < size.x and at_box.y < size.y and at_box.z < size.z

	func get_cube(cube: Vector3i) -> int:
		return cubes[index(cube)] if has(cube) else 0

	func cube_at(number: int) -> Vector3i:
		@warning_ignore("integer_division")
		return low + Vector3i(number % size.x, number / size.x % size.y, number / (size.x * size.y))

	func set_cube(cube: Vector3i, material: int) -> void:
		if not has(cube):
			_make_room(cube)
		cubes[index(cube)] = material

	func _make_room(cube: Vector3i) -> void:
		var new_low := low.min(cube - Vector3i.ONE * 4)
		var new_size := (low + size).max(cube + Vector3i.ONE * 5) - new_low
		for list: String in ["cubes", "first"]:
			var old: PackedInt32Array = get(list)
			var made := PackedInt32Array()
			made.resize(new_size.x * new_size.y * new_size.z)
			var shift := low - new_low
			for z in size.z:
				for y in size.y:
					var from := size.x * (y + size.y * z)
					var to := shift.x + new_size.x * (y + shift.y + new_size.y * (z + shift.z))
					for x in size.x:
						made[to + x] = old[from + x]
			set(list, made)
		low = new_low
		size = new_size

	## True if a side of this cube can be seen.
	func is_open(cube: Vector3i, list: PackedInt32Array) -> bool:
		for way in WAYS:
			var near := cube + way
			if not has(near) or list[index(near)] == 0:
				return true
		return false


## Path from the project folder, for example models/crate.glb.
var path := ""
var name := ""
var parts := {}
## Number of a material -> {code, tint (three numbers of 16 bits, linear light)}. Number 0 is no cube.
var materials: Array[Dictionary] = [{}]

var _numbers := {}
var _source := {}


static func edit_path(model: String) -> String:
	return Files.path(Files.config.edit_folder).path_join(model + ".json")


static func original_path(short: String) -> String:
	return Files.path(Files.config.edit_folder).path_join("originals").path_join(short.get_file())


## `is_raw`: exactly the file as it lies there. Else its first version with the saved changes on it.
func open(short: String, is_raw := false) -> bool:
	path = short
	name = short.get_file().get_basename()
	var file := Files.path(short)
	if not is_raw and FileAccess.file_exists(original_path(short)):
		file = original_path(short)
	_source = Glb.read(file)
	if _source.is_empty():
		return false
	for part_name: String in _source.parts:
		parts[part_name] = _cubes_of(part_name, _source.parts[part_name])
	var edits: Variant = null if is_raw else Files.read_json(edit_path(name))
	if edits:
		_put_edits(edits.parts)
	return true


func _put_edits(edits: Dictionary) -> void:
	for part_name: String in edits:
		if not parts.has(part_name):
			continue
		for row: Array in edits[part_name]:
			var cube := Vector3i(row[0], row[1], row[2])
			parts[part_name].set_cube(cube, material(Files.config.layers.find(row[3]) + int(row[4]), tint_of(Color(row[5]))) if row.size() > 3 else 0)


# --- materials ---

func material(code: int, tint: Vector3i) -> int:
	var key := Vector4i(code, tint.x, tint.y, tint.z)
	if not _numbers.has(key):
		_numbers[key] = materials.size()
		materials.append({code = code, tint = tint})
	return _numbers[key]


## A colour of the screen as the file has it.
static func tint_of(colour: Color) -> Vector3i:
	var tint := Vector3i.ZERO
	for index in 3:
		var share := roundi(colour[index] * 255.0) / 255.0
		share = pow((share + 0.055) / 1.055, 2.4) if share * 255.0 > 10.001 else share / 12.92
		tint[index] = roundi(share * 65535.0)
	return tint


func colour_of(number: int) -> Color:
	var tint: Vector3i = materials[number].tint
	return Color(tint.x / 65535.0, tint.y / 65535.0, tint.z / 65535.0).linear_to_srgb()


# --- from rectangles to cubes ---

func _cubes_of(part_name: String, raw: Dictionary) -> Part:
	var part := Part.new()
	part.name = part_name
	part.at = raw.at
	var points: PackedVector3Array = raw.points
	var normals: PackedVector3Array = raw.normals
	var codes: PackedVector2Array = raw.codes
	var colours: PackedInt32Array = raw.colours
	var corners: PackedInt32Array = raw.corners
	if points.is_empty():
		part.size = Vector3i.ONE
		part.cubes.resize(1)
		part.first.resize(1)
		return part
	part.per_cell = roundi(codes[0].y)
	var box := AABB(points[0], Vector3.ZERO)
	for point in points:
		box = box.expand(point)
	part.low = Vector3i(((box.position + part.at) * part.per_cell).round())
	part.size = Vector3i(((box.end + part.at) * part.per_cell).round()) - part.low
	var wide := part.size.x
	var layer := part.size.x * part.size.y
	var steps: Array[int] = [1, wide, layer]
	var cubes := PackedInt32Array()
	cubes.resize(layer * part.size.z)
	var open_left := PackedByteArray()
	open_left.resize(cubes.size())
	var open_right := open_left.duplicate()
	part.has_shade = false
	var scale := part.per_cell
	var base := part.at * scale - Vector3(part.low)
	part.has_underside = false
	var is_nudged := false
	for index in points.size():
		var corner := (points[index] * scale + base).round()
		var beside := points[index] - (corner - base) / scale
		part.nudges[Vector3i(corner) + part.low] = beside
		is_nudged = is_nudged or beside.length() > 0.0001
		part.has_underside = part.has_underside or (normals[index].y < -0.5 and corner.y == 0.0)
	if not is_nudged:
		part.nudges.clear()
	for at in range(0, corners.size(), 6):
		var first := corners[at]
		var least := points[first]
		var most := least
		for step in range(1, 6):
			var point := points[corners[at + step]]
			least = least.min(point)
			most = most.max(point)
		var from := Vector3i((least * scale + base).round())
		var to := Vector3i((most * scale + base).round())
		var out := normals[first]
		var axis := out.abs().max_axis_index()
		var is_plus := out[axis] > 0.0
		if is_plus:
			from[axis] -= 1
		to[axis] = from[axis] + 1
		var number := material(roundi(codes[first].x), Vector3i(colours[first * 4], colours[first * 4 + 1], colours[first * 4 + 2]))
		part.has_shade = part.has_shade or colours[first * 4 + 3] < 65000
		for z in range(from.z, to.z):
			for y in range(from.y, to.y):
				var spot := from.x + wide * y + layer * z
				for x in to.x - from.x:
					cubes[spot + x] = number
					if axis == 0:
						if is_plus:
							open_right[spot + x] = 1
						else:
							open_left[spot + x] = 1
	# Between an open left side and the next open right side everything is full. Nobody saw the inside: it takes the colour
	# of the last cube that was seen.
	for row in range(0, cubes.size(), wide):
		var is_full := false
		var last := 0
		for spot in range(row, row + wide):
			is_full = is_full or open_left[spot] == 1
			if is_full:
				last = cubes[spot] if cubes[spot] else last
				cubes[spot] = last
			is_full = is_full and open_right[spot] == 0
	part.cubes = cubes
	part.first = cubes.duplicate()
	return part


# --- from cubes to rectangles ---

## The shape of a part as glb.gd wants it. Flat neighbours of the same material and shade are one rectangle.
func shape_of(part: Part) -> Dictionary:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var codes := PackedVector2Array()
	var colours := PackedInt32Array()
	var corners := PackedInt32Array()
	# One empty cube around everything, so that no neighbour has to be checked for being outside.
	var wide := part.size + Vector3i.ONE * 2
	var full := PackedInt32Array()
	full.resize(wide.x * wide.y * wide.z)
	var steps: Array[int] = [1, wide.x, wide.x * wide.y]
	for z in part.size.z:
		for y in part.size.y:
			var from := part.size.x * (y + part.size.y * z)
			var to := 1 + wide.x * (y + 1 + wide.y * (z + 1))
			for x in part.size.x:
				full[to + x] = part.cubes[from + x]
	var base := Vector3(part.low - Vector3i.ONE) - part.at * part.per_cell
	# The box may have grown since the model was opened: a floor's missing side is where the first cubes were lowest.
	var lowest := -1
	if not part.has_underside:
		for spot in part.first.size():
			if part.first[spot]:
				var layer := part.cube_at(spot).y - part.low.y + 1
				lowest = layer if lowest < 0 else mini(lowest, layer)
	for axis in 3:
		var u_axis := (axis + 1) % 3
		var v_axis := (axis + 2) % 3
		var u_step := steps[u_axis]
		var v_step := steps[v_axis]
		var across := wide[v_axis]
		var key := PackedInt64Array()
		key.resize(wide[u_axis] * across)
		for side: int in [1, -1]:
			var out := steps[axis] * side
			var normal := Vector3.ZERO
			normal[axis] = side
			for layer in range(1, wide[axis] - 1):
				if axis == 1 and side < 0 and layer == lowest:
					continue
				var seen := PackedInt32Array()
				for u in range(1, wide[u_axis] - 1):
					var spot := layer * steps[axis] + u * u_step + v_step
					for v in range(1, across - 1):
						if full[spot] and not full[spot + out]:
							var value := full[spot] * 256 + 255
							if part.has_shade:
								value = full[spot] * 256 + _shade_key(full, spot + out, u_step, v_step)
							key[u * across + v] = value
							seen.append(u * across + v)
						spot += v_step
				for start in seen:
					var value := key[start]
					if value == 0:
						continue
					var a := value & 3
					var b := value >> 2 & 3
					var c := value >> 4 & 3
					var d := value >> 6 & 3
					var tall := 1
					var broad := 1
					if a == d and b == c:
						while key[start + tall] == value:
							tall += 1
					if a == b and c == d:
						var is_same := true
						while is_same:
							for step in tall:
								if key[start + broad * across + step] != value:
									is_same = false
									break
							broad += int(is_same)
					for row in broad:
						for step in tall:
							key[start + row * across + step] = 0
					var look: Dictionary = materials[value >> 8]
					var shades: Array[float] = [SHADE[a], SHADE[b], SHADE[c], SHADE[d]]
					var count := points.size()
					@warning_ignore("integer_division")
					var place := Vector3.ZERO
					place[axis] = layer + int(side > 0)
					@warning_ignore("integer_division")
					place[u_axis] = start / across
					place[v_axis] = start % across
					for corner in 4:
						var point := place
						point[u_axis] += broad if corner == 1 or corner == 2 else 0
						point[v_axis] += tall if corner >= 2 else 0
						var beside := _nudge(part, Vector3i(point) + part.low - Vector3i.ONE) if part.nudges else Vector3.ZERO
						points.append((point + base) / part.per_cell + beside)
						normals.append(normal)
						codes.append(Vector2(look.code, part.per_cell))
						colours.append_array([look.tint.x, look.tint.y, look.tint.z, roundi(shades[corner] * 65535.0)])
					var order: Array[int] = [0, 1, 2, 3]
					if side < 0:
						order = [3, 2, 1, 0]
					# Cut along the diagonal that keeps corner shade smooth.
					if shades[order[0]] + shades[order[2]] < shades[order[1]] + shades[order[3]]:
						order.append(order.pop_front())
					for step: int in [0, 1, 2, 0, 2, 3]:
						corners.append(count + order[step])
	return {at = part.at, points = points, normals = normals, codes = codes, colours = colours, corners = corners}


# A corner that a change made anew lies as far beside its place as the nearest old one on the same height.
static func _nudge(part: Part, corner: Vector3i) -> Vector3:
	if part.nudges.has(corner):
		return part.nudges[corner]
	var best := Vector3.ZERO
	var nearest := 3.0
	for known: Vector3i in part.nudges:
		var away := Vector3(known - corner).length()
		if known.y == corner.y and away < nearest and (known.x == corner.x or known.z == corner.z):
			nearest = away
			best = part.nudges[known]
	return best


# How closed in each corner of a side is, two bits each. `spot` is the free cube in front of it.
static func _shade_key(full: PackedInt32Array, spot: int, u_step: int, v_step: int) -> int:
	var left := int(full[spot - u_step] > 0)
	var right := int(full[spot + u_step] > 0)
	var below := int(full[spot - v_step] > 0)
	var above := int(full[spot + v_step] > 0)
	if left + right + below + above + full[spot - u_step - v_step] + full[spot + u_step - v_step] + full[spot + u_step + v_step] + full[spot - u_step + v_step] == 0:
		return 255
	return (0 if left and below else 3 - left - below - int(full[spot - u_step - v_step] > 0)) \
			+ (0 if right and below else 3 - right - below - int(full[spot + u_step - v_step] > 0)) * 4 \
			+ (0 if right and above else 3 - right - above - int(full[spot + u_step + v_step] > 0)) * 16 \
			+ (0 if left and above else 3 - left - above - int(full[spot - u_step + v_step] > 0)) * 64


## The same as a mesh of Godot. `crew`: the colour for the cubes that take the colour of the crew, or null to leave that to the shader.
static func mesh_of(shape: Dictionary, crew: Variant = null, is_flat := false) -> ArrayMesh:
	var colours := PackedColorArray()
	var codes: PackedVector2Array = shape.codes.duplicate()
	colours.resize(codes.size())
	var tone: Color = crew.srgb_to_linear() if crew is Color else Color.WHITE
	for index in codes.size():
		var is_crew := crew is Color and int(codes[index].x) & CREW
		colours[index] = tone if is_crew else Color(shape.colours[index * 4] / 65535.0, shape.colours[index * 4 + 1] / 65535.0, shape.colours[index * 4 + 2] / 65535.0)
		colours[index].a = 1.0 if is_flat else shape.colours[index * 4 + 3] / 65535.0
		if is_crew:
			codes[index].x -= CREW
	# Godot counts the corners of a front side the other way round than .glb files do.
	var corners: PackedInt32Array = shape.corners.duplicate()
	for index in range(0, corners.size(), 3):
		var kept := corners[index + 1]
		corners[index + 1] = corners[index + 2]
		corners[index + 2] = kept
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = shape.points
	arrays[Mesh.ARRAY_NORMAL] = shape.normals
	arrays[Mesh.ARRAY_TEX_UV] = codes
	arrays[Mesh.ARRAY_COLOR] = colours
	arrays[Mesh.ARRAY_INDEX] = corners
	var made := ArrayMesh.new()
	if shape.points.size():
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	# The mesh keeps colours in 8 bits. The final render wants them as they were.
	made.set_meta("arrays", arrays)
	return made


# --- keeping changes ---

## Part name -> rows of changed cubes. A cube that a change uncovered is in it too: nobody but us knows its colour.
func edits() -> Dictionary:
	var found := {}
	for part_name: String in parts:
		var part: Part = parts[part_name]
		if part.cubes == part.first:
			continue
		var touched := {}
		for spot in part.cubes.size():
			if part.cubes[spot] != part.first[spot]:
				var cube := part.cube_at(spot)
				touched[cube] = true
				if part.cubes[spot] == 0:
					for way in WAYS:
						if part.get_cube(cube + way) and not part.is_open(cube + way, part.first):
							touched[cube + way] = true
		var rows := []
		for cube: Vector3i in touched:
			var number := part.get_cube(cube)
			var row := [cube.x, cube.y, cube.z]
			if number:
				var code: int = materials[number].code
				row.append_array([Files.config.layers[code & 15], code & 112, "#" + colour_of(number).to_html(false)])
			rows.append(row)
		found[part_name] = rows
	return found


func save() -> Error:
	var found := edits()
	if found.is_empty():
		if FileAccess.file_exists(edit_path(name)):
			DirAccess.remove_absolute(edit_path(name))
		return OK
	return Files.write_json(edit_path(name), {model = path, parts = found}, "parts")


## Saves, and writes the changed parts into the file that the game loads (and into its light version).
func apply() -> Error:
	var failed := save()
	if failed:
		return failed
	var found := edits()
	if found.is_empty():
		return revert()
	var light := path.trim_suffix(".glb") + "_low.glb"
	for file: String in [path, light]:
		if FileAccess.file_exists(Files.path(file)) and not FileAccess.file_exists(original_path(file)):
			DirAccess.make_dir_recursive_absolute(original_path(file).get_base_dir())
			failed = DirAccess.copy_absolute(Files.path(file), original_path(file))
			if failed:
				return failed
	var changed := {}
	for part_name: String in found:
		changed[part_name] = shape_of(parts[part_name])
	failed = Glb.write(Files.path(path), _source, changed)
	if failed or not FileAccess.file_exists(original_path(light)):
		return failed
	return _apply_light(light, found)


# The light version has cubes twice as big. Only the big cubes that a change touches are worked out anew.
func _apply_light(light: String, found: Dictionary) -> Error:
	var file: RefCounted = get_script().new()
	var source := Glb.read(original_path(light))
	var changed := {}
	for part_name: String in found:
		var fine: Part = parts[part_name]
		var part: Part = file._cubes_of(part_name, source.parts[part_name])
		var blocks := {}
		for row: Array in found[part_name]:
			blocks[Vector3i((Vector3(row[0], row[1], row[2]) / 2.0).floor())] = true
		for block: Vector3i in blocks:
			var counts := {}
			var total := 0
			for corner in 8:
				var number := fine.get_cube(block * 2 + Vector3i(corner & 1, corner >> 1 & 1, corner >> 2))
				total += int(number > 0)
				if number:
					counts[number] = counts.get(number, 0) + 1
			var best := 0
			for number: int in counts:
				if counts[number] >= 2 and counts[number] > counts.get(best, 0):
					best = number
			var look: Dictionary = materials[best]
			part.set_cube(block, file.material(look.code, look.tint) if best and total >= 2 else 0)
		changed[part_name] = file.shape_of(part)
	return Glb.write(Files.path(light), source, changed)


## The model as it came, in the game too.
func revert() -> Error:
	for file: String in [path, path.trim_suffix(".glb") + "_low.glb"]:
		if FileAccess.file_exists(original_path(file)):
			var failed := DirAccess.copy_absolute(original_path(file), Files.path(file))
			if failed:
				return failed
			DirAccess.remove_absolute(original_path(file))
	if FileAccess.file_exists(edit_path(name)):
		DirAccess.remove_absolute(edit_path(name))
	for part: Part in parts.values():
		part.cubes = part.first.duplicate()
	return OK
