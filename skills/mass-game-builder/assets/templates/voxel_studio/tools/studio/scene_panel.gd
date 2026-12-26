# scene_panel.gd - The right side of the scene editor: every number and choice of the selected thing and of the picture.
# WHAT:      page "Selected" shows the fields that fit the thing: a character has a face, colours, a pose and a tool, a lamp has a power.
#            Page "Picture" has the size, the view, the background, the title and the light. Each field changes the scene through
#            scene_editor.gd put(), and refresh() writes the scene's numbers back into the fields.
# TALKS TO:  scene_editor.gd. What a character has comes from "characters" and "tools" in studio_config.json.
# EDIT HERE: _build_selected() and _build_picture(): which fields there are.
extends TabContainer

const Files := preload("files.gd")
const Kit := preload("ui_kit.gd")
const Registry := preload("registry.gd")
const Stage := preload("scene_stage.gd")
const AXIS_NAMES: Array[String] = ["left / right", "down / up", "back / front"]
const TURN_NAMES: Array[String] = ["nod (forward / back)", "look left / right", "lean left / right"]

var editor: Control

var _pages: Array[VBoxContainer] = []
## What the fields were built for. If it changes, they are built again.
var _built := ["", ""]
## [field, function that gives its value now]
var _fields := [[], []]


func _ready() -> void:
	custom_minimum_size.x = 350
	for name_: String in ["Selected", "Picture"]:
		var page := VBoxContainer.new()
		page.name = name_
		add_child(page)
		var inside := Kit.long_panel(page, 340)
		inside.get_parent().get_parent().get_parent().get_parent().size_flags_vertical = SIZE_EXPAND_FILL
		_pages.append(inside)
	refresh()


func refresh() -> void:
	if editor.scene.is_empty() or _pages.is_empty():
		return
	var row: Dictionary = editor.row_of(editor.selected) if editor.selected else {}
	var held: Variant = row.get("held")
	var kind := str([editor.selected, editor.part, row.get("type"), held != null, row.get("kind")])
	if kind != _built[0]:
		_built[0] = kind
		_start(0)
		_build_selected(row)
	var background: Dictionary = editor.scene.background
	kind = str([editor.scene_name, background.kind, editor.scene.get("title") != null])
	if kind != _built[1]:
		_built[1] = kind
		_start(1)
		_build_picture()
	for list: Array in _fields:
		for pair: Array in list:
			_show_value(pair[0], pair[1].call())


func _start(page: int) -> void:
	_fields[page] = []
	for child in _pages[page].get_children():
		_pages[page].remove_child(child)
		child.queue_free()


static func _show_value(field: Control, value: Variant) -> void:
	if value == null:
		return
	if field is SpinBox:
		if not is_equal_approx(field.value, value) and not field.get_line_edit().has_focus():
			field.set_value_no_signal(value)
	elif field is HSlider:
		field.set_value_no_signal(value)
	elif field is ColorPickerButton:
		if field.color.to_html(false) != Color(value).to_html(false):
			field.color = Color(value)
	elif field is CheckBox:
		field.set_pressed_no_signal(value)
	elif field is LineEdit:
		if not field.has_focus() and field.text != str(value):
			field.text = value
	elif field is OptionButton:
		for index in field.item_count:
			if field.get_item_metadata(index) == value and field.selected != index:
				field.select(index)


# --- makers of fields that belong to a value of the scene ---

func _at(id: String, way: Array) -> Variant:
	var holder: Variant = editor.row_of(id) if id else editor.scene
	for step: Variant in way:
		if holder is Dictionary:
			holder = holder.get(step)
		elif holder is Array and holder.size() > int(step):
			holder = holder[step]
		else:
			return null
	return holder


func _bind(page: int, field: Control, id: String, way: Array, fallback: Variant) -> void:
	_fields[page].append([field, func() -> Variant:
		var now: Variant = _at(id, way)
		return now if now != null else fallback])


func _numbers(page: int, parent: Node, text: String, id: String, way: Array, step: float, names: Array[String], fallback := 0.0) -> void:
	var row := Kit.row(parent, text)
	for axis in 3:
		_bind(page, Kit.number(row, fallback, step, names[axis], func(value: float) -> void: editor.put(id, way + [axis], value)), id, way + [axis], fallback)


func _slider(page: int, parent: Node, text: String, id: String, way: Array, low: float, high: float, tip: String, fallback := 0.0) -> void:
	var row := Kit.row(parent, text, tip)
	var act := func(value: float) -> void: editor.put(id, way, snappedf(value, 0.001))
	_bind(page, Kit.slider(row, fallback, low, high, tip, act), id, way, fallback)
	var number := Kit.number(row, fallback, (high - low) / 40.0, tip, act)
	number.step = 0.001 if high <= 5.0 else 0.1
	number.size_flags_stretch_ratio = 0.7
	_bind(page, number, id, way, fallback)


func _colour(page: int, parent: Node, text: String, id: String, way: Array, tip: String) -> void:
	var row := Kit.row(parent, text, tip)
	_bind(page, Kit.colour(row, Color.WHITE, tip, func(value: Color) -> void: editor.put(id, way, "#" + value.to_html(false))), id, way, "#ffffff")


func _choice(page: int, parent: Node, text: String, id: String, way: Array, choices: Dictionary, tip: String, fallback: Variant) -> void:
	_bind(page, Kit.choice(Kit.row(parent, text, tip), choices, fallback, tip, func(value: Variant) -> void: editor.put(id, way, value)), id, way, fallback)


func _check(page: int, parent: Node, text: String, id: String, way: Array, tip: String) -> void:
	_bind(page, Kit.check(parent, text, tip, false, func(is_on: bool) -> void: editor.put(id, way, is_on)), id, way, false)


# --- the page "Selected" ---

func _build_selected(row: Dictionary) -> void:
	var page := _pages[0]
	if row.is_empty():
		Kit.note(page, "Click something in the picture, or in the list on the left.\n\nClick a character once to take the whole character. Click again on an arm, a leg, the head or the tool to pose that part.")
		return
	var id: String = row.id
	_bind(0, Kit.text(Kit.row(page, "Name"), row.name, "Its name in the list", func(value: String) -> void: editor.put(id, ["name"], value)), id, ["name"], "")
	_numbers(0, page, "Place", id, ["place"], 0.25, AXIS_NAMES)
	if row.type != "scatter" and not (row.type == "light" and row.kind == "lamp"):
		_numbers(0, page, "Turn", id, ["turn"], 5.0, TURN_NAMES)
	match row.type:
		"model": _build_model(page, row)
		"light": _build_light(page, id, row)
		"box":
			_numbers(0, page, "Size", id, ["size"], 0.1, ["wide", "high", "deep"], 1.0)
			_colour(0, page, "Colour", id, ["colour"], "Its colour")
			_slider(0, page, "Glow", id, ["glow"], 0, 3, "How much light it gives by itself")
			_slider(0, page, "Metal", id, ["metal"], 0, 1, "1 is metal, 0 is not")
			_slider(0, page, "Rough", id, ["rough"], 0, 1, "0 shines like a mirror, 1 is dull")
		"words":
			_bind(0, Kit.text(Kit.row(page, "Text"), row.text, "Letters A to Z", func(value: String) -> void: editor.put(id, ["text"], value.to_upper())), id, ["text"], "")
			var styles := {}
			for style: String in editor.view.stage._letters.styles:
				styles[style] = style.capitalize()
			_choice(0, page, "Look", id, ["style"], styles, "What the letters are made of", styles.keys()[0])
			_slider(0, page, "Size", id, ["size"], 0.05, 2, "How big one block of a letter is", 0.4)
			_slider(0, page, "Pattern", id, ["seed"], 1, 60, "Another number gives other blocks that stand out", 1)
		"crumbs":
			_slider(0, page, "Size", id, ["size"], 0.1, 4, "How far they fly and how big they are", 1)
			_slider(0, page, "How many", id, ["count"], 0, 150, "How many crumbs", 30)
			_slider(0, page, "Pattern", id, ["seed"], 1, 60, "Another number throws them another way", 1)
	_choice(0, page, "Moves with", id, ["with"], _leaders(id), "When that thing moves, this one goes with it", null)
	_check(0, page, "Hidden", id, ["hidden"], "A hidden thing is not in the finished picture")
	_check(0, page, "Locked", id, ["locked"], "A locked thing cannot be taken by a click in the picture, only in the list")


func _leaders(id: String) -> Dictionary:
	var made := {null: "Nothing"}
	for row: Dictionary in editor.scene.objects:
		if row.type == "model" and row.id != id:
			made[row.id] = row.name
	return made


func _build_light(page: Node, id: String, row: Dictionary) -> void:
	_colour(0, page, "Colour", id, ["colour"], "Colour of the light")
	if row.kind == "sun":
		_slider(0, page, "Power", id, ["power"], 0, 6, "How strong the sun is")
		_slider(0, page, "Soft", id, ["soft"], 0, 60, "Bigger gives softer shadows")
	else:
		_slider(0, page, "Power", id, ["power"], 0, 1200, "How strong the lamp is")
		_slider(0, page, "Soft", id, ["soft"], 0, 4, "Bigger gives softer shadows")


func _build_model(page: Node, row: Dictionary) -> void:
	var id: String = row.id
	_slider(0, page, "Size", id, ["size"], 0.05, 5, "Size of the whole thing", 1.0)
	Kit.button(page, "Paint this model", "Opens it in the voxel painter", func() -> void: editor.studio.paint_model(Stage.model_path(row.face if row.get("face") and editor.part == "Head" else row.held.model if editor.part == Stage.TOOL and row.get("held") else row.model)))
	var character: Dictionary = Files.config.characters.get(row.model, {})
	if character.is_empty():
		_check(0, page, "Without dark corners", id, ["flat"], "Off: the corners of the cubes are a little darker, as in the game")
		return
	var slots: Dictionary = character.get("colour_slots", {})
	if character.has("faces") or slots:
		Kit.heading(page, "Look")
		if character.has("faces"):
			_choice(0, page, "Face", id, ["face"], character.faces, "The face", "")
			_choice(0, page, "Head", id, ["head"], character.heads, "Other heads of this character", "Head")
		for slot: String in slots:
			var way := ["colours", slot]
			_colour(0, page, slots[slot], id, way, "Any colour. The buttons beside it are ready-made colours.")
			for name_: String in character.get("colours", {}):
				var dot := Kit.button(page.get_child(-1), " ", name_, func() -> void: editor.put(id, way, character.colours[name_]))
				var paint := StyleBoxFlat.new()
				paint.bg_color = Color(character.colours[name_])
				paint.set_corner_radius_all(10)
				dot.custom_minimum_size = Vector2(22, 22)
				dot.size_flags_vertical = SIZE_SHRINK_CENTER
				for state: String in ["normal", "hover", "pressed"]:
					dot.add_theme_stylebox_override(state, paint)
	Kit.heading(page, "Pose")
	var parts := Kit.flow(page)
	var group := ButtonGroup.new()
	for part: String in character.parts:
		var button := Kit.toggle(parts, character.parts[part].name, "Pose this part. You can also click it in the picture.", func(is_on: bool) -> void:
			if is_on:
				editor.select.call_deferred(id, part), group)
		button.set_pressed_no_signal(part == editor.part)
	if character.parts.has(editor.part):
		for axis in 3:
			_slider(0, page, ["Nod", "Twist", "Lean"][axis], id, ["pose", editor.part, axis], -180, 180, TURN_NAMES[axis].capitalize())
	else:
		Kit.note(page, "Choose a part to turn it.")
	var row_of_buttons := Kit.flow(page)
	Kit.button(row_of_buttons, "Copy pose", "Take the pose of this character", editor.copy_pose)
	Kit.button(row_of_buttons, "Paste pose", "Give the copied pose to this character", editor.paste_pose)
	Kit.button(row_of_buttons, "Stand straight", "All parts back to the middle", func() -> void: editor.put(id, ["pose"], {}))
	if character.has("rope"):
		_check(0, page, "Hangs on a rope", id, ["rope"], "Shows a rope above the character")
	if character.parts.values().any(func(one: Dictionary) -> bool: return one.has("hand")):
		_build_tool(page, id, row, character)


func _build_tool(page: Node, id: String, row: Dictionary, character: Dictionary) -> void:
	Kit.heading(page, "Tool in the hand")
	var tools: Dictionary = Files.config.tools
	var hands := {}
	for part: String in character.parts:
		if character.parts[part].has("hand"):
			hands[part] = character.parts[part].name
	var choices := {"": "Nothing"}
	for model: String in tools.models:
		choices[model] = Registry.nice_name(model)
	var field := Kit.choice(Kit.row(page, "Tool"), choices, "", "What the character holds", func(model: String) -> void:
		var now: Variant = editor.row_of(id).get("held")
		if not model:
			editor.put(id, ["held"], null)
		elif now:
			editor.put(id, ["held", "model"], model)
		else:
			editor.put(id, ["held"], {model = model, hand = hands.keys()[-1], turn = tools.turn.duplicate(), size = tools.size, grip = tools.grip.duplicate()}))
	_fields[0].append([field, func() -> Variant:
		var held: Variant = editor.row_of(id).get("held")
		return held.model if held else ""])
	if not row.get("held"):
		return
	_choice(0, page, "Hand", id, ["held", "hand"], hands, "Which hand holds it", hands.keys()[-1])
	_slider(0, page, "Tool size", id, ["held", "size"], 0.1, 2, "Size of the tool beside the body. %s is the size of a new one." % tools.size, tools.size)
	_numbers(0, page, "Tool turn", id, ["held", "turn"], 5.0, TURN_NAMES)
	_numbers(0, page, "Held at", id, ["held", "grip"], 0.1, ["left / right on the tool", "down / up on the handle", "back / front on the tool"])


# --- the page "Picture" ---

func _build_picture() -> void:
	var page := _pages[1]
	var scene: Dictionary = editor.scene
	Kit.heading(page, "Size")
	var sizes := {null: "Own size"}
	for name_: String in Files.config.picture_sizes:
		var size_: Array = Files.config.picture_sizes[name_]
		sizes[name_] = "%s  %d x %d" % [name_, size_[0], size_[1]]
	Kit.choice(page, sizes, null, "The exact size that the store asks for", func(name_: Variant) -> void:
		if name_:
			editor.put("", ["size"], Files.config.picture_sizes[name_].duplicate()))
	var row := Kit.row(page, "Pixels")
	for axis in 2:
		_bind(1, Kit.number(row, scene.size[axis], 1.0, ["wide", "high"][axis], func(value: float) -> void: editor.put("", ["size", axis], value), 16, 8192), "", ["size", axis], 1000)
	_slider(1, page, "Fineness", "", ["scale"], 1, 4, "The render is this much bigger and then made smaller: sharper, but slower", 1.0)
	Kit.note(page, "Files: " + ", ".join(Array(editor.renderer.names_of(editor.scene_name, scene)).map(func(one: String) -> String: return one.get_slice(":", 0) + ("" if one.ends_with(".ico") else ".png"))))
	Kit.heading(page, "View")
	_numbers(1, page, "Place", "", ["camera", "place"], 0.5, AXIS_NAMES)
	_numbers(1, page, "Turn", "", ["camera", "turn"], 1.0, TURN_NAMES)
	_slider(1, page, "Lens", "", ["camera", "lens"], 15, 200, "Small: wide view. Big: far things come near and look flat.", 50)
	Kit.heading(page, "Behind everything")
	_choice(1, page, "Background", "", ["background", "kind"], {"colour": "One colour", "image": "A picture", "clear": "Clear (see-through)"}, "What is behind the things", "colour")
	if scene.background.kind == "colour":
		_colour(1, page, "Colour", "", ["background", "colour"], "Colour behind everything")
	elif scene.background.kind == "image":
		Kit.button(page, "Choose the picture", "Any .png or .jpg", _choose_background)
		Kit.note(page, scene.background.get("image", "No picture yet"))
	_build_title(page, scene)
	Kit.heading(page, "Light and finish")
	_colour(1, page, "Soft light", "", ["soft_light", "colour"], "Light that comes from everywhere")
	_slider(1, page, "Its power", "", ["soft_light", "power"], 0, 2, "How bright the shadows are")
	_slider(1, page, "Shine", "", ["post", "glow"], 0, 2, "Bright things shine over their edge")
	_slider(1, page, "Dark corners", "", ["post", "edges"], 0, 1, "The corners of the picture are darker")
	_slider(1, page, "Blur", "", ["post", "blur"], 0, 12, "Everything but the title is soft")
	_slider(1, page, "Veil", "", ["post", "veil"], 0, 1, "Lays a colour over everything but the title")
	_colour(1, page, "Veil colour", "", ["post", "veil_colour"], "The colour of the veil")


func _build_title(page: Node, scene: Dictionary) -> void:
	Kit.heading(page, "Title")
	var titles := {"": "No title"}
	for name_: String in Files.config.title_scenes:
		titles[name_] = Registry.nice_name(name_)
	var field := Kit.choice(Kit.row(page, "Title"), titles, "", "The logo on top. To change its letters, open the scene with its name.", func(name_: String) -> void:
		if not name_:
			editor.put("", ["title"], null)
		elif editor.scene.get("title"):
			editor.put("", ["title", "picture"], name_)
		else:
			editor.put("", ["title"], {picture = name_, width = 0.6, at = [0.5, 0.3], dark = 0.55}))
	_fields[1].append([field, func() -> Variant: return editor.scene.title.picture if editor.scene.get("title") else ""])
	if scene.get("title") == null:
		return
	_slider(1, page, "Width", "", ["title", "width"], 0.05, 1.5, "Share of the picture that it covers. You can also drag its corner.")
	_slider(1, page, "Across", "", ["title", "at", 0], 0, 1, "Its middle, from left to right. You can also drag it.")
	_slider(1, page, "Down", "", ["title", "at", 1], 0, 1, "Its middle, from top to bottom")
	_slider(1, page, "Shadow", "", ["title", "dark"], 0, 1, "How dark the picture is behind the title")


func _choose_background() -> void:
	var window := FileDialog.new()
	window.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	window.access = FileDialog.ACCESS_FILESYSTEM
	window.filters = ["*.png, *.jpg, *.jpeg, *.webp ; Pictures"]
	window.use_native_dialog = true
	window.current_dir = Files.path("")
	window.file_selected.connect(func(path: String) -> void:
		editor.put("", ["background", "image"], path.trim_prefix(Files.path(""))))
	window.visibility_changed.connect(func() -> void:
		if not window.visible:
			window.queue_free())
	add_child(window)
	window.popup_centered_ratio(0.6)
