# files.gd - Where things of the game lie, and reading and writing them safely.
# WHAT:      `config` is studio_config.json. path() turns a path of the config into a real one. JSON files are written with
#            whole numbers as whole numbers, and the objects of a scene on one line each, so that Git shows what changed.
# TALKS TO:  every script of the studio.
# EDIT HERE: nothing.
extends RefCounted

static var config: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tools/studio/studio_config.json"))


static func path(short: String) -> String:
	return short if short.is_absolute_path() and not short.begins_with("res://") else ProjectSettings.globalize_path("res://" + short.trim_prefix("res://"))


static func temp(short: String) -> String:
	var whole := path(config.temp_folder).path_join(short)
	DirAccess.make_dir_recursive_absolute(whole.get_base_dir())
	return whole


static func read_json(where: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(where)) if FileAccess.file_exists(where) else null


## 5.0 becomes 5, in everything that is inside.
static func whole(value: Variant) -> Variant:
	if value is Dictionary:
		var made := {}
		for key: Variant in value:
			made[key] = whole(value[key])
		return made
	if value is Array:
		return value.map(whole)
	if value is float and value == floorf(value) and absf(value) < 1e15:
		return int(value)
	return snappedf(value, 0.0001) if value is float else value


static func write_text(where: String, text: String) -> Error:
	DirAccess.make_dir_recursive_absolute(where.get_base_dir())
	var file := FileAccess.open(where, FileAccess.WRITE)
	if not file:
		return FileAccess.get_open_error()
	file.store_string(text)
	return OK


## One key of a dictionary on each line, and one entry of the list `spread` on each line.
static func write_json(where: String, value: Dictionary, spread := "") -> Error:
	var lines := PackedStringArray()
	for key: String in value:
		var inside := JSON.stringify(whole(value[key]), "", false)
		if key == spread:
			var rows := PackedStringArray()
			if value[key] is Dictionary:
				for name: String in value[key]:
					rows.append(JSON.stringify(name) + ": " + JSON.stringify(whole(value[key][name]), "", false))
				inside = "{\n\t\t" + ",\n\t\t".join(rows) + "\n\t}"
			else:
				for one: Variant in value[key]:
					rows.append(JSON.stringify(whole(one), "", false))
				inside = "[\n\t\t" + ",\n\t\t".join(rows) + "\n\t]"
		lines.append("\t" + JSON.stringify(key) + ": " + inside)
	return write_text(where, "{\n" + ",\n".join(lines) + "\n}\n")


## The files of a folder and all folders in it, as paths from the project folder.
static func list(folder: String, ending: String) -> PackedStringArray:
	var found := PackedStringArray()
	var here := DirAccess.open(path(folder))
	if here:
		for file in here.get_files():
			if file.ends_with(ending):
				found.append(folder.path_join(file))
		for inner in here.get_directories():
			found.append_array(list(folder.path_join(inner), ending))
	return found


## The one that exists of the paths in the config, for programs like Blender.
static func program(key: String) -> String:
	for one: String in config[key]:
		if FileAccess.file_exists(one):
			return one
	return ""

## Keeps a copy of a file as it was before the studio changed it for the first time.
static func keep(short: String) -> Error:
	var copy := kept(short)
	if FileAccess.file_exists(copy) or not FileAccess.file_exists(path(short)):
		return OK
	DirAccess.make_dir_recursive_absolute(copy.get_base_dir())
	return DirAccess.copy_absolute(path(short), copy)


static func kept(short: String) -> String:
	return path(config.picture_backup_folder).path_join(short.trim_prefix("res://"))
