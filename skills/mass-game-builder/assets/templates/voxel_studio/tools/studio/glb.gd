# glb.gd - Reads and writes the voxel models as .glb files, without the importer of Godot.
# WHAT:      read() gives the parts of a file with their raw numbers. write() puts new shapes in place of some parts and
#            leaves every other part as it was, byte for byte.
#            Each part is one mesh of rectangles. COLOR is the tint (linear) and the corner shade, UV.x the material code,
#            UV.y the cubes per cell. _project/art/voxels.py explains the numbers.
# TALKS TO:  voxel_file.gd, scene_stage.gd.
# EDIT HERE: nothing for a game that makes its models with voxels.py. This is the place for another file format.
extends RefCounted

const Files := preload("files.gd")

const HEADER := 0x46546C67
const JSON_CHUNK := 0x4E4F534A
const BIN_CHUNK := 0x004E4942


## {json, bytes, parts: name -> {at, points, normals, codes, colours (4 numbers of 16 bits each), corners}}. Empty if it cannot be read.
static func read(path: String) -> Dictionary:
	var file := FileAccess.get_file_as_bytes(path)
	if file.size() < 28 or file.decode_u32(0) != HEADER:
		return {}
	var long := file.decode_u32(12)
	var json: Dictionary = JSON.parse_string(file.slice(20, 20 + long).get_string_from_utf8())
	var bytes := file.slice(28 + long)
	var parts := {}
	for node: Dictionary in json.nodes:
		var primitive: Dictionary = json.meshes[node.mesh].primitives[0]
		var at: Array = node.get("translation", [0, 0, 0])
		var colours := PackedInt32Array()
		var raw := _raw(json, bytes, primitive.attributes.COLOR_0)
		colours.resize(raw.size() / 2)
		for index in colours.size():
			colours[index] = raw.decode_u16(index * 2)
		var corners := PackedInt32Array()
		var numbers := _raw(json, bytes, primitive.indices)
		if json.accessors[primitive.indices].componentType == 5125:
			corners = numbers.to_int32_array()
		else:
			corners.resize(numbers.size() / 2)
			for index in corners.size():
				corners[index] = numbers.decode_u16(index * 2)
		parts[String(node.name)] = {
			at = Vector3(at[0], at[1], at[2]), mesh = int(node.mesh), colours = colours, corners = corners,
			points = _raw(json, bytes, primitive.attributes.POSITION).to_vector3_array(),
			normals = _raw(json, bytes, primitive.attributes.NORMAL).to_vector3_array(),
			codes = _raw(json, bytes, primitive.attributes.TEXCOORD_0).to_vector2_array(),
		}
	return {json = json, bytes = bytes, parts = parts}


static func _raw(json: Dictionary, bytes: PackedByteArray, accessor: int) -> PackedByteArray:
	var view: Dictionary = json.bufferViews[json.accessors[accessor].bufferView]
	return bytes.slice(int(view.get("byteOffset", 0)), int(view.get("byteOffset", 0)) + int(view.byteLength))


## Writes `source` (from read) to `path` with the shapes in `changed` (part name -> the same keys as a part) in place of the old ones.
static func write(path: String, source: Dictionary, changed: Dictionary) -> Error:
	var json: Dictionary = source.json.duplicate(true)
	var views: Array[PackedByteArray] = []
	for view: Dictionary in json.bufferViews:
		views.append(source.bytes.slice(int(view.get("byteOffset", 0)), int(view.get("byteOffset", 0)) + int(view.byteLength)))
	for part: String in changed:
		var shape: Dictionary = changed[part]
		var primitive: Dictionary = json.meshes[source.parts[part].mesh].primitives[0]
		var points: PackedVector3Array = shape.points
		var box := AABB(points[0] if points else Vector3.ZERO, Vector3.ZERO)
		for point in points:
			box = box.expand(point)
		var place: Dictionary = json.accessors[primitive.attributes.POSITION]
		place.min = [box.position.x, box.position.y, box.position.z]
		place.max = [box.end.x, box.end.y, box.end.z]
		_replace(json, views, primitive.attributes.POSITION, points.to_byte_array(), points.size())
		_replace(json, views, primitive.attributes.NORMAL, shape.normals.to_byte_array(), points.size())
		_replace(json, views, primitive.attributes.TEXCOORD_0, shape.codes.to_byte_array(), points.size())
		var colours := PackedByteArray()
		colours.resize(shape.colours.size() * 2)
		for index in shape.colours.size():
			colours.encode_u16(index * 2, shape.colours[index])
		_replace(json, views, primitive.attributes.COLOR_0, colours, points.size())
		json.accessors[primitive.indices].componentType = 5125
		_replace(json, views, primitive.indices, shape.corners.to_byte_array(), shape.corners.size())
	var bytes := PackedByteArray()
	for index in views.size():
		json.bufferViews[index].byteOffset = bytes.size()
		json.bufferViews[index].byteLength = views[index].size()
		bytes.append_array(views[index])
		while bytes.size() % 4:
			bytes.append(0)
	json.buffers[0].byteLength = bytes.size()
	var text := JSON.stringify(Files.whole(json)).to_utf8_buffer()
	while text.size() % 4:
		text.append(32)
	var file := FileAccess.open(path, FileAccess.WRITE)
	if not file:
		return FileAccess.get_open_error()
	for number: int in [HEADER, 2, 28 + text.size() + bytes.size(), text.size(), JSON_CHUNK]:
		file.store_32(number)
	file.store_buffer(text)
	file.store_32(bytes.size())
	file.store_32(BIN_CHUNK)
	file.store_buffer(bytes)
	return OK


static func _replace(json: Dictionary, views: Array[PackedByteArray], accessor: int, bytes: PackedByteArray, count: int) -> void:
	json.accessors[accessor].count = count
	views[int(json.accessors[accessor].bufferView)] = bytes
