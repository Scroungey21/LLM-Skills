# studio.gd - The studio's window: its three parts, the line that says what happened, and the question about new files.
# WHAT:      a tool of its own, started with _project/studio.cmd. The game never opens it and no export holds it.
#            Scenes (scene_editor.gd), Models (voxel_painter.gd) and Pictures (pixel_editor.gd) each have title(), is_changed(),
#            save(), undo(), redo(), on_key() and on_model_changed().
#            Without a window to click: studio.cmd --render <scene> <scene> ... or --render all.
# TALKS TO:  registry.gd (what is in), renderer.gd (--render). Everything of the game is in studio_config.json.
# EDIT HERE: HELP: the text behind the Help button.
extends Control

const Files := preload("files.gd")
const Kit := preload("ui_kit.gd")
const Registry := preload("registry.gd")
const Thumbs := preload("thumbs.gd")
const Stage := preload("scene_stage.gd")
const Renderer_ := preload("renderer.gd")
const EDITORS: Array[GDScript] = [preload("scene_editor.gd"), preload("voxel_painter.gd"), preload("pixel_editor.gd")]
const HELP := "Everywhere: Ctrl+Z undo, Ctrl+Y redo, Ctrl+S save. Hold the mouse over a button to read what it does.

SCENES
Click a thing to take it, drag it to move it. W move, E turn, R size, Ctrl for even steps.
Click a character twice on an arm, a leg, the head or the tool to pose that part.
Right mouse button: look around. C: back to the picture. F: go to the selected thing.
Ctrl+D doubles, Delete removes, H hides, arrow keys nudge.

MODELS
B paint, A add, X remove, G fill, T replace a colour, I pick a colour (or Alt and click).
Right mouse button: turn the view. Wheel: closer.

PICTURES
B pencil, E eraser, G fill, T replace a colour, L line, R box, S select, I pick a colour.
Right mouse button: move the picture. Wheel: closer. F: whole picture."

signal library_changed

var thumbs := Thumbs.new()
var editors: Array[Control] = []

var _tabs := TabContainer.new()
var _status := Label.new()


func _ready() -> void:
	for name_: String in Files.config.switch_off:
		if get_node_or_null("/root/" + name_):
			get_node("/root/" + name_).queue_free()
	var window := get_window()
	window.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	window.content_scale_size = Vector2i.ZERO
	window.content_scale_factor = clampf(DisplayServer.screen_get_dpi() / 96.0, 1.0, 2.0)
	var words := Array(OS.get_cmdline_user_args())
	if "--render" in words:
		_render_all(words.slice(words.find("--render") + 1))
		return
	# The game's own letters and buttons stay in the game.
	if ThemeDB.get_project_theme():
		ThemeDB.get_project_theme().clear()
	theme = Kit.theme(1.0)
	window.theme = theme
	if DisplayServer.get_name() != "headless":
		window.min_size = Vector2i(1200, 700)
		if not "--small" in words:
			window.mode = Window.MODE_MAXIMIZED
	get_tree().auto_accept_quit = false
	window.close_requested.connect(_leave)
	_build()
	_ask_about_news()


func _build() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	var ground := ColorRect.new()
	ground.color = Kit.GROUND
	ground.set_anchors_preset(PRESET_FULL_RECT)
	add_child(ground)
	add_child(thumbs)
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 6)
	add_child(column)
	var bar := HBoxContainer.new()
	column.add_child(bar)
	var group := ButtonGroup.new()
	for index in EDITORS.size():
		var editor: Control = EDITORS[index].new()
		editor.studio = self
		editors.append(editor)
		var tab := Kit.toggle(bar, "  %s  " % editor.title(), ["Banners, store pictures and logos", "Every voxel model", "All flat pictures"][index],
				func(is_on: bool) -> void:
					if is_on:
						_tabs.current_tab = index
						refresh_title(), group)
		tab.add_theme_font_size_override("font_size", 18)
		tab.name = "Tab%d" % index
	_status.size_flags_horizontal = SIZE_EXPAND_FILL
	_status.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bar.add_child(_status)
	Kit.button(bar, "Help", "All keys on one page", func() -> void: Kit.ask(self, "Help", HELP, ["Close"]))
	_tabs.tabs_visible = false
	_tabs.size_flags_vertical = SIZE_EXPAND_FILL
	_tabs.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	column.add_child(_tabs)
	for editor in editors:
		_tabs.add_child(editor)
	bar.get_child(0).button_pressed = true
	refresh_title()


func open_tab(index: int) -> void:
	find_child("Tab%d" % index, true, false).button_pressed = true


func editor_now() -> Control:
	return editors[_tabs.current_tab]


func say(text: String, is_problem := false) -> void:
	_status.text = text
	_status.tooltip_text = text
	_status.mouse_filter = MOUSE_FILTER_PASS
	_status.add_theme_color_override("font_color", Kit.WARNING if is_problem else Kit.QUIET)


func refresh_title() -> void:
	for index in editors.size():
		var tab: Button = find_child("Tab%d" % index, true, false)
		if tab:
			tab.text = "  %s%s  " % [editors[index].title(), " *" if editors[index].is_changed() else ""]
	var changed := editors.filter(func(editor: Control) -> bool: return editor.is_changed()).map(func(editor: Control) -> String: return editor.title())
	get_window().title = "%s studio%s" % [Files.config.game, "  (not saved: %s)" % ", ".join(changed) if changed else ""]


## Asks before unsaved work goes away. False: the person wants to stay.
func may_leave(editor: Control) -> bool:
	if not editor.is_changed():
		return true
	match await Kit.ask(self, "Not saved yet", "Your last changes in \"%s\" are not saved." % editor.title(), ["Save", "Throw away", "Stay here"]):
		"Save": return editor.save()
		"Throw away": return true
	return false


func _leave() -> void:
	for editor in editors:
		if not await may_leave(editor):
			return
	for editor in editors:
		if "renderer" in editor:
			editor.renderer.stop()
	get_tree().quit()


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.pressed or editors.is_empty():
		return
	var editor := editor_now()
	var is_used := true
	if event.ctrl_pressed and event.keycode == KEY_Z:
		if event.shift_pressed:
			editor.redo()
		else:
			editor.undo()
	elif event.ctrl_pressed and event.keycode == KEY_Y:
		editor.redo()
	elif event.ctrl_pressed and event.keycode == KEY_S:
		editor.save()
	else:
		is_used = editor.on_key(event)
	if is_used:
		get_viewport().set_input_as_handled()


# --- between the parts ---

func paint_model(path: String) -> void:
	if path and await may_leave(editors[1]):
		editors[1].open(path)
		open_tab(1)


func model_changed() -> void:
	for editor in editors:
		editor.on_model_changed()


## Godot reads the changed file in the background, so that the game shows it at its next start.
func read_into_game(path: String, text: String) -> void:
	if not Files.config.game_folders.any(func(folder: String) -> bool: return path.begins_with(folder)):
		say(text)
		return
	say("Reading it into the game ...")
	var process := OS.create_process(OS.get_executable_path(), ["--headless", "--path", Files.path(""), "--import"])
	while OS.is_process_running(process):
		await get_tree().create_timer(0.3).timeout
	say(text)


func show_picture(path: String, name_: String) -> void:
	var window := AcceptDialog.new()
	window.title = name_
	window.ok_button_text = "Close"
	window.add_button("Open the folder", true, "folder")
	window.custom_action.connect(func(_name: StringName) -> void: OS.shell_open(path.get_base_dir()))
	var picture := TextureRect.new()
	picture.texture = ImageTexture.create_from_image(Image.load_from_file(path))
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var room := size * 0.8
	var shape := picture.texture.get_size()
	picture.custom_minimum_size = shape * minf(1.0, minf(room.x / shape.x, room.y / shape.y))
	window.add_child(picture)
	window.visibility_changed.connect(func() -> void:
		if not window.visible:
			window.queue_free())
	add_child(window)
	window.popup_centered()


# --- new files ---

## Files that are in no list yet: the person says which ones the studio should hold.
func _ask_about_news() -> void:
	var news := Registry.news()
	if news.is_empty():
		return
	var inside := VBoxContainer.new()
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(620, 360)
	inside.add_child(scroll)
	var rows := VBoxContainer.new()
	scroll.add_child(rows)
	var ticks := {}
	for path: String in news:
		ticks[path] = Kit.check(rows, "%s  (%s, %s)" % [Registry.nice_name(path), news[path], path], "", true, func(_is_on: bool) -> void: pass)
	var answer: String = await Kit.ask(self, "New in the project", "The studio found %d files that it does not hold yet. Which ones do you want to edit here?" % news.size(), ["Add the ticked ones", "Ask me later"], inside)
	if answer != "Add the ticked ones":
		return
	var wanted := {}
	var unwanted := {}
	for path: String in news:
		(wanted if ticks[path].button_pressed else unwanted)[path] = news[path]
	Registry.add_all(wanted, true)
	Registry.add_all(unwanted, false)
	library_changed.emit()
	say("Added %d. The others are not asked about again: they are in registry.json under \"never\"." % wanted.size())


# --- without a window ---

func _render_all(names: Array) -> void:
	if "all" in names:
		names = Files.config.title_scenes + Array(Files.list(Files.config.scene_folder, ".json")).map(func(path: String) -> String: return path.get_file().get_basename()).filter(func(name_: String) -> bool: return name_ not in Files.config.title_scenes)
	var stage := Stage.new()
	var renderer := Renderer_.new()
	add_child(stage)
	add_child(renderer)
	stage.visible = false
	var problems := 0
	for name_: String in names:
		var scene: Variant = Files.read_json(Files.path(Files.config.scene_folder).path_join(name_ + ".json"))
		if scene == null:
			printerr("No such scene: ", name_)
			problems += 1
			continue
		stage.show_scene(scene)
		var done: Dictionary = await renderer.render(name_, scene, stage)
		print("%s: %s" % [name_, done.problem if done.problem else ", ".join(done.files)])
		problems += int(done.problem != "")
	get_tree().quit(problems)
