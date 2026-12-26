# registry.gd - What the studio holds: every model, flat picture and scene that the owner let in.
# WHAT:      registry.json has two lists: "in" (path -> kind) and "never" (paths that were turned down).
#            news() finds files that are in neither: the studio asks about them at the start.
# TALKS TO:  studio.gd asks the question. The three editors show only what is in.
# EDIT HERE: nothing. The folders are in studio_config.json.
extends RefCounted

const Files := preload("files.gd")

static var _held := {}


static func _file() -> String:
	return Files.path(Files.config.registry)


static func held() -> Dictionary:
	if _held.is_empty():
		var read: Variant = Files.read_json(_file())
		_held = read if read else {"in": {}, "never": {}}
	return _held


static func _save() -> void:
	for list: String in ["in", "never"]:
		held()[list].sort()
	var about := "What the studio shows (in) and what it never asks about again (never). Take a line out and the studio asks about it at the next start."
	# One path on each line in both lists.
	var parts := PackedStringArray()
	for list: String in ["in", "never"]:
		var lines := PackedStringArray()
		for path: String in held()[list]:
			lines.append("\t\t%s: %s" % [JSON.stringify(path), JSON.stringify(held()[list][path])])
		parts.append("\t\"%s\": {\n%s\n\t}" % [list, ",\n".join(lines)])
	Files.write_text(_file(), "{\n\t\"about\": %s,\n%s\n}\n" % [JSON.stringify(about), ",\n".join(parts)])


## Everything that is there now: path -> kind (model, picture or scene).
static func found() -> Dictionary:
	var there := {}
	for folder: String in Files.config.model_folders:
		for path in Files.list(folder, ".glb"):
			if not Files.config.hide_models_ending_in.any(func(end: String) -> bool: return path.get_basename().ends_with(end)):
				there[path] = "model"
	for folder: String in Files.config.picture_folders:
		for path in Files.list(folder, ".png"):
			there[path] = "picture"
	for path in Files.list(Files.config.scene_folder, ".json"):
		there[path] = "scene"
	return there


static func news() -> Dictionary:
	var new_ones := {}
	var there := found()
	for path: String in there:
		if not held()["in"].has(path) and not held()["never"].has(path):
			new_ones[path] = there[path]
	return new_ones


static func add(path: String, kind: String, is_wanted := true) -> void:
	add_all({path: kind}, is_wanted)


static func add_all(paths: Dictionary, is_wanted: bool) -> void:
	for path: String in paths:
		held()["in" if is_wanted else "never"][path] = paths[path]
		held()["never" if is_wanted else "in"].erase(path)
	_save()


## The paths of one kind that are in and still there.
static func of_kind(kind: String) -> PackedStringArray:
	var some := PackedStringArray()
	for path: String in held()["in"]:
		if held()["in"][path] == kind and FileAccess.file_exists(Files.path(path)):
			some.append(path)
	return some


## models/wooden_crate.glb becomes Wooden crate.
static func nice_name(path: String) -> String:
	var words := path.get_file().get_basename().replace("_", " ")
	return words.left(1).to_upper() + words.substr(1)
