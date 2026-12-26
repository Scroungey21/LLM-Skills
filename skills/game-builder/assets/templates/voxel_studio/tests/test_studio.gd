# test_studio.gd - The studio must never spoil a model: what nobody changed comes out the same, and every change can be taken back.
# WHAT:      reads all models into cubes and back, paints one in a folder of its own, applies and reverts it, opens every scene.
# TALKS TO:  tools/studio (voxel_file.gd, glb.gd, files.gd, scene_stage.gd). Needs the GUT addon.
# EDIT HERE: nothing.
extends GutTest

const Files := preload("res://tools/studio/files.gd")
const Glb := preload("res://tools/studio/glb.gd")
const Stage := preload("res://tools/studio/scene_stage.gd")
const VoxelFile := preload("res://tools/studio/voxel_file.gd")
const PLAYGROUND := "temp/studio/test"

var _edit_folder: String


func before_all() -> void:
	_edit_folder = Files.config.edit_folder


func after_each() -> void:
	Files.config.edit_folder = _edit_folder


func _models() -> PackedStringArray:
	var found := PackedStringArray()
	for folder: String in Files.config.model_folders:
		found.append_array(Files.list(folder, ".glb"))
	return found


# Every rectangle of a part, in any order: corners, normal, material, tint and shade.
func _rectangles(raw: Dictionary) -> Dictionary:
	var found := {}
	for at in range(0, raw.corners.size(), 6):
		var one := []
		for step in 6:
			var index: int = raw.corners[at + step]
			one.append([(raw.points[index] * 1000.0).round(), raw.normals[index].round(), raw.codes[index], raw.colours.slice(index * 4, index * 4 + 4)])
		found[one] = true
	return found


func test_an_untouched_model_comes_out_the_same() -> void:
	var count := 0
	for path in _models():
		var file := VoxelFile.new()
		assert_true(file.open(path, true), path)
		var source := Glb.read(Files.path(path))
		for part: String in file.parts:
			count += 1
			if _rectangles(source.parts[part]) != _rectangles(file.shape_of(file.parts[part])):
				fail_test("%s, part %s is different" % [path, part])
	assert_gt(count, 0, "the model folders of studio_config.json have models")


func test_a_painted_model_can_be_applied_and_reverted() -> void:
	Files.config.edit_folder = PLAYGROUND + "/edits"
	DirAccess.make_dir_recursive_absolute(Files.path(PLAYGROUND))
	var first := _models()[0]
	var model := first.get_file().get_basename().trim_suffix("_low")
	for name: String in [model + ".glb", model + "_low.glb"]:
		if FileAccess.file_exists(Files.path(first.get_base_dir().path_join(name))):
			DirAccess.copy_absolute(Files.path(first.get_base_dir().path_join(name)), Files.path(PLAYGROUND.path_join(name)))
	var path := PLAYGROUND.path_join(model + ".glb")
	var before := FileAccess.get_md5(Files.path(path))
	var file := VoxelFile.new()
	file.open(path)
	var part: VoxelFile.Part = file.parts.values()[0]
	var cube := part.cube_at(range(part.cubes.size()).filter(func(spot: int) -> bool: return part.cubes[spot] > 0)[0])
	part.set_cube(cube, file.material(0, VoxelFile.tint_of(Color.RED)))
	part.set_cube(part.low - Vector3i.ONE, file.material(VoxelFile.GLOW, VoxelFile.tint_of(Color.BLUE)))
	assert_eq(file.apply(), OK)
	assert_ne(FileAccess.get_md5(Files.path(path)), before, "the model is changed")
	var again := VoxelFile.new()
	again.open(path)
	assert_eq(again.colour_of(again.parts[part.name].get_cube(cube)).to_html(false), "ff0000", "the change is still there")
	assert_eq(again.edits(), file.edits())
	assert_eq(again.revert(), OK)
	assert_eq(FileAccess.get_md5(Files.path(path)), before, "every byte is as before")
	assert_false(FileAccess.file_exists(VoxelFile.edit_path(model)))


func test_every_scene_can_be_shown() -> void:
	var stage: Stage = add_child_autofree(Stage.new())
	assert_not_null(stage)
	for path in Files.list(Files.config.scene_folder, ".json"):
		var scene: Dictionary = Files.read_json(Files.path(path))
		stage.show_scene(scene)
		assert_eq(stage.things.size(), scene.objects.size(), path)
		for row: Dictionary in scene.objects:
			if row.type == "model":
				assert_ne(Stage.model_path(row.model), "", row.model)


func test_no_export_holds_the_studio() -> void:
	var export_file := ConfigFile.new()
	if export_file.load("res://export_presets.cfg") != OK:
		pass_test("the project has no export presets yet")
		return
	for section in export_file.get_sections():
		if export_file.has_section_key(section, "exclude_filter"):
			assert_string_contains(export_file.get_value(section, "exclude_filter"), "tools/*")
