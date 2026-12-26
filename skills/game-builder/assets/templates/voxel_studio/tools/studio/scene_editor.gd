# scene_editor.gd - The part of the studio for banners, store pictures, logos and any other scene.
# WHAT:      owns the scene that is open and its undo steps. Left: the scenes, the things in this one, and everything that can be
#            added. Middle: scene_view.gd. Right: scene_panel.gd with all numbers.
#            A change always makes a new copy of the scene (long lists are shared), so undo only puts the old copy back.
# TALKS TO:  files.gd (reads and writes scenes), registry.gd (the library), renderer.gd (final render).
# EDIT HERE: NEW_THINGS: what a new light, box, text or cloud of crumbs starts with. NEW_SCENE: an empty picture.
extends HBoxContainer

const Files := preload("files.gd")
const Kit := preload("ui_kit.gd")
const Registry := preload("registry.gd")
const Stage := preload("scene_stage.gd")
const View := preload("scene_view.gd")
const Panel_ := preload("scene_panel.gd")
const Renderer_ := preload("renderer.gd")
const Composer := preload("composer.gd")

const NEW_THINGS := {
	"Lamp": {type = "light", kind = "lamp", turn = [0, 0, 0], colour = "#ffe8c4", power = 120.0, soft = 0.8},
	"Sun": {type = "light", kind = "sun", turn = [-45, 30, 0], colour = "#fff7ea", power = 0.6, soft = 18.0},
	"Box": {type = "box", turn = [0, 0, 0], size = [2, 2, 2], colour = "#909090", metal = 0.0, glow = 0.0, rough = 0.7, bevel = 0.08},
	"Words": {type = "words", turn = [0, 0, 0], text = "HELLO", size = 0.4, seed = 1},
	"Flying crumbs": {type = "crumbs", turn = [0, 0, 0], size = 1.0, count = 30, seed = 1},
}
const NEW_SCENE := {
	name = "New picture", size = [1280, 720], files = [], scale = 2.0, background = {kind = "colour", colour = "#202228"}, title = null,
	post = {glow = 0.55, edges = 0.3, blur = 0, veil = 0, veil_colour = "#101014"}, soft_light = {colour = "#d0d0d0", power = 0.5},
	camera = {place = [0, 2, 24], turn = [-3, 0, 0], lens = 50.0},
	objects = [
		{id = "o1", type = "light", name = "Main sun", kind = "sun", place = [0, 0, 0], turn = [-42, -32, 0], colour = "#fff7ea", power = 2.4, soft = 18},
		{id = "o2", type = "light", name = "Edge light", kind = "sun", place = [0, 0, 0], turn = [-35, 150, 0], colour = "#ffffff", power = 1.2, soft = 18},
	]}

var studio: Node
var scene_name := ""
var scene := {}
var history := UndoRedo.new()
var selected := ""
var part := ""
var view := View.new()
var renderer := Renderer_.new()
var panel: Panel_

var _saved_version := 1
var _before_drag := {}
var _copied_pose := {}
var _scene_choice: OptionButton
var _things := ItemList.new()
var _library := ItemList.new()
var _search: LineEdit
var _free_button: Button
var _modes := {}
var _is_rendering := false


func title() -> String:
	return "Scenes"


func _ready() -> void:
	name = "Scenes"
	_build_left()
	_build_middle()
	panel = Panel_.new()
	panel.editor = self
	add_child(panel)
	add_child(renderer)
	renderer.said.connect(func(text: String) -> void: studio.say(text))
	history.version_changed.connect(func() -> void: studio.refresh_title())
	studio.thumbs.made.connect(_on_thumb)
	studio.library_changed.connect(fill_library)
	fill_library()


# --- building ---

func _build_left() -> void:
	var left := Kit.panel(self, 300)
	Kit.heading(left, "Picture")
	_scene_choice = Kit.choice(left, {}, "", "Which picture you edit", _on_scene_chosen)
	var row := Kit.flow(left)
	Kit.button(row, "Save", "Save this scene (Ctrl+S). It does not change the finished picture: Final render does.", save)
	Kit.button(row, "New", "Start a new picture", func() -> void: _save_as(NEW_SCENE.duplicate(true), "New picture"))
	Kit.button(row, "Copy", "Save this scene under a new name and go on with the copy", func() -> void:
		if _has_scene():
			_save_as(scene, scene.name + " 2"))
	Kit.button(row, "Original", "Back to the scene as it was before the studio changed it. You can undo this.", _to_original)
	Kit.heading(left, "Things in it")
	_things.size_flags_vertical = SIZE_EXPAND_FILL
	_things.focus_mode = FOCUS_NONE
	_things.item_selected.connect(func(index: int) -> void: select(_things.get_item_metadata(index)))
	left.add_child(_things)
	row = Kit.flow(left)
	Kit.button(row, "Double", "Make a second one of the selected thing (Ctrl+D)", double_selected)
	Kit.button(row, "Remove", "Take the selected thing out of the scene (Delete)", remove_selected)
	Kit.button(row, "Hide / show", "A hidden thing is not in the finished picture (H)", hide_selected)
	Kit.heading(left, "Add")
	row = Kit.flow(left)
	for kind: String in NEW_THINGS:
		Kit.button(row, kind, "Add: " + kind.to_lower(), add_new.bind(kind))
	_search = Kit.text(left, "", "Search the models", func(_text: String) -> void: fill_library())
	_library.size_flags_vertical = SIZE_EXPAND_FILL
	_library.focus_mode = FOCUS_NONE
	_library.size_flags_stretch_ratio = 1.3
	_library.max_columns = 0
	_library.icon_mode = ItemList.ICON_MODE_TOP
	_library.fixed_column_width = 74
	_library.fixed_icon_size = Vector2i(60, 60)
	_library.add_theme_font_size_override("font_size", 11)
	_library.tooltip_text = "Double-click a model to put it into the scene"
	_library.item_activated.connect(func(index: int) -> void: add_model(_library.get_item_metadata(index)))
	left.add_child(_library)


func _build_middle() -> void:
	var middle := VBoxContainer.new()
	middle.size_flags_horizontal = SIZE_EXPAND_FILL
	add_child(middle)
	var bar := Kit.flow(middle)
	var group := ButtonGroup.new()
	for one: Array in [["move", "Move", "Drag the arrows, or drag the thing itself (W)"], ["turn", "Turn", "Drag a ring to turn (E). Click a character twice to turn one arm, leg or the head."],
			["size", "Size", "Drag the square to make it bigger or smaller (R)"]]:
		_modes[one[0]] = Kit.toggle(bar, one[1], one[2] + "\nHold Ctrl for even steps.", func(is_on: bool) -> void:
			if is_on:
				view.mode = one[0]
				view.refresh(), group)
	_modes.move.button_pressed = true
	Kit.button(bar, "Undo", "One step back (Ctrl+Z)", undo)
	Kit.button(bar, "Redo", "One step forward (Ctrl+Y)", redo)
	_free_button = Kit.toggle(bar, "Look around", "On: right mouse button turns the view, middle button moves it, wheel comes closer.\nOff: you see the picture as it will be (C).", view.set_free)
	Kit.button(bar, "Go to selected", "Look at the selected thing from near (F)", view.look_at_selected)
	Kit.button(bar, "Use this view", "The picture takes the view that you see now", _use_view)
	Kit.button(bar, "Quick picture", "Blender makes a fast, rough picture. It changes no file.", render.bind("quick"))
	Kit.button(bar, "Final render", "Blender makes the finished picture in its exact size and writes it to the project", render.bind("final"))
	view.size_flags_vertical = SIZE_EXPAND_FILL
	view.size_flags_horizontal = SIZE_EXPAND_FILL
	middle.add_child(view)
	view.picked.connect(select)
	view.dragged.connect(_on_dragged)
	view.drag_ended.connect(_on_drag_ended)
	view.title_dragged.connect(_on_title_dragged)
	view.view_changed.connect(func(is_free: bool) -> void: _free_button.set_pressed_no_signal(is_free))


func _scene_names() -> Array:
	return Array(Registry.of_kind("scene")).map(func(path: String) -> String: return path.get_file().get_basename())


func fill_library() -> void:
	_library.clear()
	var main: Array = Files.config.characters.keys() + Files.config.tools.models
	var paths := Array(Registry.of_kind("model")).filter(func(path: String) -> bool: return not path.get_file().begins_with("face_"))
	paths.sort_custom(func(a: String, b: String) -> bool:
		var rank_a := main.find(a.get_file().get_basename())
		var rank_b := main.find(b.get_file().get_basename())
		return (rank_a if rank_a >= 0 else 999) < (rank_b if rank_b >= 0 else 999) if rank_a != rank_b else a.get_file() < b.get_file())
	for path: String in paths:
		if _search.text and not Registry.nice_name(path).containsn(_search.text):
			continue
		_library.add_item(Registry.nice_name(path), studio.thumbs.want(path))
		_library.set_item_metadata(-1, path)
		_library.set_item_tooltip(-1, Registry.nice_name(path) + ": double-click to add")
	var current := scene_name
	_scene_choice.clear()
	for name_ in _scene_names():
		_scene_choice.add_item(Registry.nice_name(name_))
		_scene_choice.set_item_metadata(-1, name_)
		if name_ == current:
			_scene_choice.select(_scene_choice.item_count - 1)
	# The first picture opens by itself, also when it was only just let in.
	if not scene_name and _scene_choice.item_count:
		open(_scene_choice.get_item_metadata(0))


func _on_thumb(path: String, picture: Texture2D) -> void:
	for index in _library.item_count:
		if _library.get_item_metadata(index) == path:
			_library.set_item_icon(index, picture)


# --- opening and saving ---

func _path_of(name_: String) -> String:
	return Files.config.scene_folder.path_join(name_ + ".json")


func open(name_: String) -> void:
	var read: Variant = Files.read_json(Files.path(_path_of(name_)))
	if read == null:
		studio.say("This scene cannot be read: " + _path_of(name_), true)
		return
	scene_name = name_
	history.clear_history()
	_saved_version = history.get_version()
	selected = ""
	part = ""
	view.is_title_picked = false
	_set_scene(read)
	view.set_free(false)
	fill_library()
	studio.refresh_title()


func _on_scene_chosen(name_: String) -> void:
	if name_ != scene_name and await studio.may_leave(self):
		open(name_)
	else:
		fill_library()


func is_changed() -> bool:
	return history.get_version() != _saved_version


func save() -> bool:
	if scene.is_empty():
		return true
	var short := _path_of(scene_name)
	var failed := Files.keep(short)
	if not failed:
		failed = Files.write_json(Files.path(short), scene, "objects")
	if failed:
		studio.say("Not saved: " + error_string(failed), true)
		return false
	_saved_version = history.get_version()
	studio.refresh_title()
	studio.say("Saved the scene \"%s\"." % scene.name)
	return true


func _save_as(new_scene: Dictionary, idea: String) -> void:
	if not await studio.may_leave(self):
		return
	var typed: String = await Kit.ask_text(self, "New scene", "The name of the picture. The file gets the same name.", idea)
	var file := typed.to_lower().replace(" ", "_").validate_filename()
	if not file:
		return
	if FileAccess.file_exists(Files.path(_path_of(file))):
		studio.say("There is already a scene with this name.", true)
		return
	var copy := new_scene.duplicate()
	copy.name = typed
	copy.files = []
	Files.write_json(Files.path(_path_of(file)), copy, "objects")
	Registry.add(_path_of(file), "scene")
	open(file)


func _to_original() -> void:
	var original := Files.kept(_path_of(scene_name))
	if FileAccess.file_exists(original):
		_commit("Back to the original", scene, Files.read_json(original))
	else:
		studio.say("This scene is still as it came.")


# --- changing the scene ---

# A new project has no picture yet.
func _has_scene() -> bool:
	if scene.is_empty():
		studio.say("There is no picture yet. Press \"New\" to start one.", true)
	return not scene.is_empty()


func _set_scene(new_scene: Dictionary) -> void:
	scene = new_scene
	if selected and row_of(selected).is_empty():
		selected = ""
		part = ""
	view.selected = selected
	view.part = part
	view.show_scene(scene)
	_fill_things()
	if panel:
		panel.refresh()


func _commit(label: String, before: Dictionary, after: Dictionary, is_merging := false) -> void:
	history.create_action(label, UndoRedo.MERGE_ENDS if is_merging else UndoRedo.MERGE_DISABLE)
	history.add_do_method(_set_scene.bind(after))
	history.add_undo_method(_set_scene.bind(before))
	history.commit_action()


static func _copy(old: Dictionary) -> Dictionary:
	var made := {}
	for key: String in old:
		made[key] = old[key].map(Stage.copy_of) if key == "objects" else old[key].duplicate(true) if old[key] is Dictionary or old[key] is Array else old[key]
	return made


## Every change goes through here: `act` gets a copy of the scene and changes it. Quick changes of the same name are one step of undo.
func change(label: String, act: Callable) -> void:
	if not _has_scene():
		return
	var after := _copy(scene)
	act.call(after)
	_commit(label, scene, after, true)


## Sets one value: `way` is the path to it, for example ["pose", "Head", 1]. With no `id`, it is a value of the picture.
func put(id: String, way: Array, value: Variant) -> void:
	change("%s %s" % [id, way], func(new_scene: Dictionary) -> void:
		var holder: Variant = new_scene if not id else find_row(new_scene, id)
		if id and way[0] == "place":
			var old := Stage.to_vector(holder.place)
			holder.place[way[1]] = value
			_bring_along(new_scene, id, Stage.to_vector(holder.place) - old)
			return
		for step: Variant in way.slice(0, -1):
			if holder is Dictionary and not holder.has(step):
				holder[step] = [0.0, 0.0, 0.0] if way[0] == "pose" else {}
			holder = holder[step]
		holder[way[-1]] = value)


static func find_row(in_scene: Dictionary, id: String) -> Dictionary:
	for row: Dictionary in in_scene.objects:
		if row.id == id:
			return row
	return {}


func row_of(id: String) -> Dictionary:
	return find_row(scene, id)


# Lights and stones that belong to a thing move with it.
static func _bring_along(new_scene: Dictionary, leader: String, way: Vector3) -> void:
	for row: Dictionary in new_scene.objects:
		if row.get("with") == leader:
			row.place = numbers(Stage.to_vector(row.get("place")) + way)


static func numbers(from: Vector3) -> Array:
	return [snappedf(from.x, 0.001), snappedf(from.y, 0.001), snappedf(from.z, 0.001)]


static func degrees(from: Basis) -> Array:
	return numbers(from.orthonormalized().get_euler() * 180.0 / PI)


func _on_dragged(moved: Dictionary) -> void:
	if not selected:
		return
	if _before_drag.is_empty():
		_before_drag = scene
	var after := _copy(_before_drag)
	var row := find_row(after, selected)
	if row.get("locked", false) and moved.has("move"):
		return
	if not part:
		if moved.has("move"):
			row.place = numbers(Stage.to_vector(row.get("place")) + moved.move)
			_bring_along(after, selected, moved.move)
		elif moved.has("turn") and row.type != "scatter":
			row.turn = degrees(Stage.turn_of(row.get("turn")) * moved.turn)
		elif moved.has("size") and row.get("size") is Array:
			row.size = numbers(Stage.to_vector(row.size) * moved.size)
		elif moved.has("size") and row.has("size"):
			row.size = snappedf(maxf(0.02, row.size * moved.size), 0.001)
	elif part == Stage.TOOL:
		if moved.has("turn"):
			row.held.turn = degrees(Stage.turn_of(row.held.get("turn")) * moved.turn)
		elif moved.has("size"):
			row.held.size = snappedf(maxf(0.05, row.held.size * moved.size), 0.001)
		else:
			# The tool slides in the hand: the place where it is held moves the other way.
			var joint: Node3D = view.stage.things[selected].joints[part]
			row.held.grip = numbers(Stage.to_vector(row.held.get("grip")) - joint.global_basis.inverse() * moved.move)
	elif moved.has("turn"):
		if not row.has("pose"):
			row.pose = {}
		row.pose[part] = degrees(Stage.turn_of(row.pose.get(part)) * moved.turn)
	_set_scene(after)


func _on_drag_ended() -> void:
	if _before_drag:
		_commit("Drag", _before_drag, scene)
		_before_drag = {}


func _on_title_dragged(moved: Dictionary) -> void:
	if _before_drag.is_empty():
		_before_drag = scene
	var after := _copy(scene)
	if moved.has("size"):
		after.title.width = clampf(after.title.width + moved.size, 0.05, 1.5)
	else:
		after.title.at = [after.title.at[0] + moved.move.x, after.title.at[1] + moved.move.y]
	_set_scene(after)


func undo() -> void:
	studio.say("Undone: one step." if history.undo() else "Nothing to undo.")


func redo() -> void:
	studio.say("Done again: one step." if history.redo() else "Nothing to do again.")


func select(id: String, new_part := "") -> void:
	selected = id
	part = new_part
	view.selected = id
	view.part = part
	if id:
		view.is_title_picked = false
	view.refresh()
	_fill_things()
	panel.refresh()


func _fill_things() -> void:
	if _things.item_count != scene.objects.size():
		_things.clear()
		for row: Dictionary in scene.objects:
			_things.add_item("")
	for index in scene.objects.size():
		var row: Dictionary = scene.objects[index]
		_things.set_item_text(index, row.name + ("  (hidden)" if row.get("hidden", false) else ""))
		_things.set_item_metadata(index, row.id)
		_things.set_item_custom_fg_color(index, Kit.QUIET if row.get("hidden", false) or row.type == "light" else Kit.TEXT)
		if row.id == selected and not _things.is_selected(index):
			_things.select(index)
			_things.ensure_current_is_visible()
	if not selected:
		_things.deselect_all()


# --- adding and removing ---

func _free_id(in_scene: Dictionary) -> String:
	var number: int = in_scene.objects.size() + 1
	while not find_row(in_scene, "o%d" % number).is_empty():
		number += 1
	return "o%d" % number


func add_row(row: Dictionary) -> void:
	if not _has_scene():
		return
	var new_row := row.duplicate(true)
	new_row.id = _free_id(scene)
	new_row.place = numbers(view.middle_of_view())
	change("Add", func(new_scene: Dictionary) -> void: new_scene.objects.push_front(new_row))
	select(new_row.id)


func add_new(kind: String) -> void:
	var row: Dictionary = {name = kind}.merged(NEW_THINGS[kind])
	if row.type == "words":
		row.style = view.stage._letters.styles.keys()[0]
	add_row(row)


func add_model(path: String) -> void:
	var model := path.get_file().get_basename()
	var row := {type = "model", name = Registry.nice_name(path), model = model, turn = [0, 0, 0], size = 1.0}
	row.merge(Files.config.characters.get(model, {}).get("new", {}))
	add_row(row)


func double_selected() -> void:
	if not selected:
		return
	var row := row_of(selected)
	var twin := Stage.copy_of(row)
	twin.id = _free_id(scene)
	twin.name = row.name + " 2"
	twin.erase("locked")
	twin.place = numbers(Stage.to_vector(row.get("place")) + Vector3(1.5, 0, 0))
	change("Double", func(new_scene: Dictionary) -> void: new_scene.objects.insert(new_scene.objects.find_custom(func(one: Dictionary) -> bool: return one.id == selected), twin))
	select(twin.id)


func remove_selected() -> void:
	if not selected:
		return
	var id := selected
	change("Remove", func(new_scene: Dictionary) -> void:
		new_scene.objects = new_scene.objects.filter(func(row: Dictionary) -> bool: return row.id != id and not (row.get("with") == id and row.type != "model")))
	studio.say("Removed, with the lights and stones that belong to it. Ctrl+Z brings it back.")


func hide_selected() -> void:
	if selected:
		put(selected, ["hidden"], not row_of(selected).get("hidden", false))


func copy_pose() -> void:
	_copied_pose = row_of(selected).get("pose", {}).duplicate(true)
	studio.say("Pose copied. Select another character and press \"Paste pose\".")


func paste_pose() -> void:
	if _copied_pose and row_of(selected).has("pose"):
		put(selected, ["pose"], _copied_pose.duplicate(true))


func _use_view() -> void:
	var now := view.camera_place()
	change("View", func(new_scene: Dictionary) -> void:
		new_scene.camera.place = numbers(now.origin)
		new_scene.camera.turn = degrees(now.basis))
	view.set_free(false)


# --- the finished picture ---

func render(quality: String) -> void:
	if not _has_scene():
		return
	if _is_rendering:
		studio.say("A render is running already.", true)
		return
	var to := Files.temp("quick/x").get_base_dir() if quality == "quick" else renderer.folder_of(scene_name)
	if quality == "final":
		var there := Array(renderer.names_of(scene_name, scene)).map(func(one: String) -> String: return one.get_slice(":", 0) if one.ends_with(".ico") else one.get_slice(":", 0) + ".png")
		there = there.filter(func(one: String) -> bool: return FileAccess.file_exists(to.path_join(one)))
		if there and await Kit.ask(self, "Replace the finished picture?", "This writes over: %s\n\nThe old picture is kept in %s." % [", ".join(there), Files.config.temp_folder + "/replaced"], ["Replace", "Cancel"]) != "Replace":
			return
		for one: String in there:
			DirAccess.copy_absolute(to.path_join(one), Files.temp("replaced/" + one.get_file()))
	_is_rendering = true
	var done: Dictionary = await renderer.render(scene_name, scene, view.stage, quality, to)
	_is_rendering = false
	if done.problem:
		studio.say(done.problem, true)
		return
	view.refresh()
	studio.say("Finished: " + ", ".join(done.files))
	studio.show_picture(done.files[0], scene.name)


## A key was pressed and no text field wanted it. True if it meant something here.
func on_key(key: InputEventKey) -> bool:
	if key.ctrl_pressed:
		match key.keycode:
			KEY_D: double_selected()
			_: return false
		return true
	var nudge := 1.0 if key.shift_pressed else 0.1
	match key.keycode:
		KEY_W: _modes.move.button_pressed = true
		KEY_E: _modes.turn.button_pressed = true
		KEY_R: _modes.size.button_pressed = true
		KEY_C: view.set_free(not view.is_free)
		KEY_F: view.look_at_selected()
		KEY_H: hide_selected()
		KEY_DELETE, KEY_BACKSPACE: remove_selected()
		KEY_ESCAPE: select(selected if part else "", "")
		KEY_LEFT: _nudge(Vector3.LEFT * nudge)
		KEY_RIGHT: _nudge(Vector3.RIGHT * nudge)
		KEY_UP: _nudge(Vector3.UP * nudge)
		KEY_DOWN: _nudge(Vector3.DOWN * nudge)
		_: return false
	return true


func _nudge(way: Vector3) -> void:
	if selected and not part:
		change("Nudge", func(new_scene: Dictionary) -> void:
			var row := find_row(new_scene, selected)
			row.place = numbers(Stage.to_vector(row.get("place")) + way)
			_bring_along(new_scene, selected, way))


## A model was changed in the painter: show it as it is now.
func on_model_changed() -> void:
	view.stage.forget_models()
	if scene:
		view.show_scene(scene)
