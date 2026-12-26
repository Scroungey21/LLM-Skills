# renderer.gd - The final render: gives a scene to Blender, waits, and writes the finished pictures.
# WHAT:      start() is for the whole way: scene file to Blender, title and glow on top, one .png (and .ico) for every name in "files".
#            It says how it goes with the signal `said`, and ends with `done` (list of files, or empty with a reason).
# TALKS TO:  scene_stage.gd, blender_render.py, composer.gd. scene_editor.gd and studio.gd use it.
# EDIT HERE: nothing. The path of Blender is in studio_config.json, the quality in blender_render.py.
extends Node

signal said(text: String)

const Files := preload("files.gd")
const Stage := preload("scene_stage.gd")
const Composer := preload("composer.gd")

var process := 0


## The names that a scene writes: its own and those in "files".
static func names_of(scene_name: String, scene: Dictionary) -> PackedStringArray:
	var names := PackedStringArray([scene_name])
	names.append_array(scene.get("files", []))
	return names


static func folder_of(scene_name: String) -> String:
	return Files.path(Files.config.title_folder if scene_name in Files.config.title_scenes else Files.config.output_folder)


## Returns {files, problem}. `to`: another folder than the usual one.
func render(scene_name: String, scene: Dictionary, stage: Stage, quality := "final", to := "") -> Dictionary:
	var target := Files.temp("renders/%s.png" % scene_name)
	if FileAccess.file_exists(target):
		DirAccess.remove_absolute(target)
	if scene.objects.all(func(row: Dictionary) -> bool: return row.type == "light"):
		Image.create_empty(int(scene.size[0]), int(scene.size[1]), false, Image.FORMAT_RGBA8).save_png(target)
	else:
		var blender := Files.program("blender")
		if not blender:
			return {files = [], problem = "Blender was not found. Its place is in studio_config.json, line \"blender\"."}
		var plan := stage.write_render_file(scene, target, quality, float(scene.get("scale", 1.0)) if quality == "final" else 1.0)
		process = OS.create_process(blender, ["--background", "--factory-startup", "--python-exit-code", "1", "--python", Files.path("tools/studio/blender_render.py"), "--", plan])
		var began := Time.get_ticks_msec()
		while process > 0 and OS.is_process_running(process):
			said.emit("Blender is rendering \"%s\": %d seconds" % [scene.name, (Time.get_ticks_msec() - began) / 1000.0])
			await get_tree().create_timer(0.4).timeout
		process = 0
	if not FileAccess.file_exists(target):
		return {files = [], problem = "The render stopped before it was done."}
	var picture: Image = await Composer.finish(scene, target, self)
	var folder := to if to else folder_of(scene_name)
	DirAccess.make_dir_recursive_absolute(folder)
	var files := PackedStringArray()
	for name in names_of(scene_name, scene):
		var path := folder.path_join(name)
		var failed: Error
		if name.ends_with(".ico"):
			failed = Composer.save_icon(picture, path)
		else:
			var copy := picture
			if name.contains(":"):
				# "small_icon:184" is the same picture, 184 wide. A name may lead to another folder: "../icons/small:64".
				path = folder.path_join(name.get_slice(":", 0)).simplify_path()
				var wide := name.get_slice(":", 1).to_int()
				copy = picture.duplicate()
				copy.resize(wide, roundi(float(wide) * picture.get_height() / picture.get_width()), Image.INTERPOLATE_LANCZOS)
			path += ".png"
			failed = copy.save_png(path)
		if failed:
			return {files = files, problem = "Could not write %s: %s" % [path, error_string(failed)]}
		files.append(path)
	Composer.forget_pictures()
	return {files = files, problem = ""}


func stop() -> void:
	if process > 0:
		OS.kill(process)
