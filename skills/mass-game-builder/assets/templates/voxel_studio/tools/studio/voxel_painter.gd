# voxel_painter.gd - The part of the studio where a voxel model is painted and built, cube by cube.
# WHAT:      left: all models. Middle: the model, to turn and to paint. Right: tools, colour, surface and the parts.
#            Every stroke is one step of undo. "Save" keeps the change as a list of cubes, "Apply to game" writes it into the model
#            that the game loads, "Original" takes the first model back.
# TALKS TO:  voxel_file.gd (the cubes, saving), studio.gd (reads the model into the game again), scene_editor.gd (shows it too).
# EDIT HERE: TOOLS: names, keys and explanations.
extends HBoxContainer

const Files := preload("files.gd")
const Kit := preload("ui_kit.gd")
const Glb := preload("glb.gd")
const Registry := preload("registry.gd")
const VoxelFile := preload("voxel_file.gd")
const PAINT_LOOK := preload("voxel_paint.gdshader")
const PLAIN_LOOK := preload("voxel_preview.gdshader")
const TOOLS := {
	"paint": ["Paint", KEY_B, "Colours the cubes under the mouse (B)"],
	"add": ["Add", KEY_A, "Puts new cubes on the side under the mouse (A)"],
	"remove": ["Remove", KEY_X, "Takes cubes away (X)"],
	"fill": ["Fill", KEY_G, "Colours all touching cubes of the same colour (G)"],
	"replace": ["Replace colour", KEY_T, "Colours every cube of this colour in the whole model (T)"],
	"pick": ["Pick colour", KEY_I, "Takes the colour and surface of a cube (I, or hold Alt with any tool)"],
}

var studio: Node
var file := VoxelFile.new()
var history := UndoRedo.new()
var tool := "paint"
var tint := Color("#d04040")
var layer: String = Files.config.layers[0]
var flags := 0
var brush := 1
var is_mirrored := false

var _saved_version := 1
var _stroke := {}
var _is_stroking := false
var _next_look := 0
var _changed_parts := {}
var _nodes := {}
var _hidden := {}
var _hover := {}
var _middle := Vector3.ZERO
var _far := 10.0
var _paint_look := ShaderMaterial.new()
var _game_look := ShaderMaterial.new()
var _is_game_look := false

var _models := ItemList.new()
var _search: LineEdit
var _view := SubViewport.new()
var _camera := Camera3D.new()
var _holder := Node3D.new()
var _screen := SubViewportContainer.new()
var _over := Control.new()
var _picker: ColorPicker
var _layers: OptionButton
var _glow: CheckBox
var _metal: CheckBox
var _crew: CheckBox
var _tool_buttons := {}
var _parts_box: VBoxContainer
var _palette: HFlowContainer
var _about: Label


func title() -> String:
	return "Models"


func _ready() -> void:
	name = "Models"
	_paint_look.shader = PAINT_LOOK
	_game_look.shader = load(Files.config.model_shader) if Files.config.get("model_shader") else PLAIN_LOOK
	for key: String in Files.config.get("model_shader_pictures", {}):
		_game_look.set_shader_parameter(key, load(Files.config.model_shader_pictures[key]))
	_build_left()
	_build_middle()
	_build_right()
	history.version_changed.connect(func() -> void: studio.refresh_title())
	studio.thumbs.made.connect(_on_thumb)
	studio.library_changed.connect(fill_models)
	fill_models()


# --- building ---

func _build_left() -> void:
	var left := Kit.panel(self, 250)
	Kit.heading(left, "Models")
	_search = Kit.text(left, "", "Search the models", func(_text: String) -> void: fill_models())
	_models.size_flags_vertical = SIZE_EXPAND_FILL
	_models.focus_mode = FOCUS_NONE
	_models.fixed_icon_size = Vector2i(44, 44)
	_models.item_selected.connect(func(index: int) -> void: _on_model_chosen(_models.get_item_metadata(index)))
	left.add_child(_models)
	var row := Kit.flow(left)
	Kit.button(row, "Copy as new model", "Saves this model under a new name. The game does not use the new one by itself, but the pictures can.", _save_as_new)


func _build_middle() -> void:
	var middle := VBoxContainer.new()
	middle.size_flags_horizontal = SIZE_EXPAND_FILL
	add_child(middle)
	var bar := Kit.flow(middle)
	var group := ButtonGroup.new()
	for key: String in TOOLS:
		_tool_buttons[key] = Kit.toggle(bar, TOOLS[key][0], TOOLS[key][2], func(is_on: bool) -> void:
			if is_on:
				tool = key, group)
	_tool_buttons.paint.button_pressed = true
	Kit.button(bar, "Undo", "One step back (Ctrl+Z)", undo)
	Kit.button(bar, "Redo", "One step forward (Ctrl+Y)", redo)
	Kit.toggle(bar, "As in the game", "Shows the model with the shader of the game (V)", func(is_on: bool) -> void:
		_is_game_look = is_on
		_show_all())
	Kit.button(bar, "Save", "Keeps your change in the project. The game does not show it yet (Ctrl+S).", save)
	Kit.button(bar, "Apply to game", "Saves, and puts the change into the model that the game shows", apply)
	Kit.button(bar, "Original", "Takes your changes away, here and in the game", revert)
	_screen.stretch = true
	_screen.size_flags_vertical = SIZE_EXPAND_FILL
	_screen.size_flags_horizontal = SIZE_EXPAND_FILL
	middle.add_child(_screen)
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_screen.add_child(_view)
	_view.add_child(_holder)
	_camera.fov = 35.0
	_camera.far = 500.0
	_camera.near = 0.02
	_camera.basis = Basis.from_euler(Vector3(-0.3, 0.5, 0.0))
	_view.add_child(_camera)
	var around := WorldEnvironment.new()
	around.environment = Environment.new()
	around.environment.background_mode = Environment.BG_COLOR
	around.environment.background_color = Color("#3a3f50")
	around.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	around.environment.ambient_light_color = Color.WHITE
	around.environment.ambient_light_energy = 0.75
	_view.add_child(around)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.light_energy = 0.55
	_view.add_child(sun)
	_over.set_anchors_preset(PRESET_FULL_RECT)
	_over.mouse_filter = MOUSE_FILTER_STOP
	_over.draw.connect(_draw_over)
	_over.gui_input.connect(_on_mouse)
	_over.mouse_exited.connect(func() -> void:
		_hover = {}
		_over.queue_redraw())
	_screen.add_child(_over)
	_about = Kit.note(middle, "")


func _build_right() -> void:
	var right := Kit.long_panel(self, 360)
	Kit.heading(right, "Colour")
	_picker = Kit.picker(right, tint, func(colour: Color) -> void: tint = colour)
	_picker.sampler_visible = true
	Kit.note(right, "The small pipette in the picker takes a colour from anywhere on the screen.")
	var row := Kit.row(right, "Surface", "What the cube is made of")
	var names := {}
	for one: String in Files.config.layers:
		names[one] = Files.config.layer_names.get(one, one)
	_layers = Kit.choice(row, names, layer, "What the cube is made of. You see it with \"As in the game\".", func(value: String) -> void: layer = value)
	var marks := Kit.flow(right)
	_glow = Kit.check(marks, "Glows", "The cube gives light", false, _set_flag.bind(VoxelFile.GLOW))
	_metal = Kit.check(marks, "Metal", "The cube shines like metal. Together with Glows it is a gem.", false, _set_flag.bind(VoxelFile.METAL))
	_crew = Kit.check(marks, "Team colour", "The game gives this cube the colour of its character or team", false, _set_flag.bind(VoxelFile.CREW))
	Kit.heading(right, "Brush")
	row = Kit.row(right, "Size")
	Kit.slider(row, 1, 1, 8, "How many cubes wide", func(value: float) -> void:
		brush = roundi(value)
		_over.queue_redraw()).step = 1
	Kit.check(right, "Both sides at once", "What you do on the left also happens on the right (M)", false, func(is_on: bool) -> void: is_mirrored = is_on)
	Kit.heading(right, "Colours in this model")
	_palette = Kit.flow(right)
	Kit.heading(right, "Parts")
	_parts_box = VBoxContainer.new()
	right.add_child(_parts_box)


func _set_flag(is_on: bool, flag: int) -> void:
	flags = flags | flag if is_on else flags & ~flag


func fill_models() -> void:
	_models.clear()
	for path in Registry.of_kind("model"):
		if _search.text and not Registry.nice_name(path).containsn(_search.text):
			continue
		var has_edits := FileAccess.file_exists(VoxelFile.edit_path(path.get_file().get_basename()))
		_models.add_item(Registry.nice_name(path) + ("  (changed)" if has_edits else ""), studio.thumbs.want(path))
		_models.set_item_metadata(-1, path)
		if path == file.path:
			_models.select(_models.item_count - 1)


func _on_thumb(path: String, picture: Texture2D) -> void:
	for index in _models.item_count:
		if _models.get_item_metadata(index) == path:
			_models.set_item_icon(index, picture)


# --- opening and saving ---

func _on_model_chosen(path: String) -> void:
	if path != file.path and not await studio.may_leave(self):
		fill_models()
		return
	open(path)


func open(path: String) -> void:
	file = VoxelFile.new()
	if not file.open(path):
		studio.say("This model cannot be read: " + path, true)
		return
	history.clear_history()
	_saved_version = history.get_version()
	_hidden = {}
	# A character wears one of its heads. The others wait in the list of parts.
	for head: String in Files.config.characters.get(path.get_file().get_basename(), {}).get("heads", {}).keys().slice(1):
		_hidden[head] = true
	_hover = {}
	var box := AABB()
	for part: VoxelFile.Part in file.parts.values():
		var here := AABB(Vector3(part.low) / part.per_cell, Vector3(part.size) / part.per_cell)
		box = here if box.size == Vector3.ZERO else box.merge(here)
	_middle = box.get_center()
	_far = maxf(box.size.length() * 1.7, 0.6)
	_show_all()
	_fill_parts()
	_fill_palette()
	_look_from()
	fill_models()
	studio.refresh_title()


func is_changed() -> bool:
	return history.get_version() != _saved_version


func save() -> bool:
	var failed := file.save()
	if failed:
		studio.say("Not saved: " + error_string(failed), true)
		return false
	_saved_version = history.get_version()
	fill_models()
	studio.refresh_title()
	studio.say("Saved. The game shows it after \"Apply to game\".")
	return true


func apply() -> void:
	if await Kit.ask(self, "Put it into the game?", "The game will show your version of \"%s\". \"Original\" takes it back at any time." % Registry.nice_name(file.path), ["Apply", "Cancel"]) == "Apply":
		var failed := file.apply()
		if failed:
			studio.say("The model could not be written: " + error_string(failed), true)
			return
		_saved_version = history.get_version()
		_after_file_change("The game shows your version now.")


func revert() -> void:
	if await Kit.ask(self, "Back to the original?", "All your changes to \"%s\" go away, here and in the game. This cannot be undone." % Registry.nice_name(file.path), ["Take the original", "Cancel"]) == "Take the original":
		var failed := file.revert()
		if failed:
			studio.say("The original could not be written: " + error_string(failed), true)
			return
		open(file.path)
		_after_file_change("The original is back.")


func _after_file_change(text: String) -> void:
	studio.refresh_title()
	fill_models()
	studio.model_changed()
	studio.read_into_game(file.path, text)


func _save_as_new() -> void:
	if not file.path:
		return
	var typed: String = await Kit.ask_text(self, "New model", "The name of the new model", Registry.nice_name(file.path) + " 2")
	var new_name := typed.to_lower().replace(" ", "_").validate_filename()
	if not new_name:
		return
	var path: String = Files.config.own_model_folder.path_join(new_name + ".glb")
	if FileAccess.file_exists(Files.path(path)):
		studio.say("There is already a model with this name.", true)
		return
	var shapes := {}
	for part_name: String in file.edits():
		shapes[part_name] = file.shape_of(file.parts[part_name])
	Glb.write(Files.path(path), Glb.read(VoxelFile.original_path(file.path) if FileAccess.file_exists(VoxelFile.original_path(file.path)) else Files.path(file.path)), shapes)
	Registry.add(path, "model")
	studio.library_changed.emit()
	open(path)


# --- showing the model ---

func _show_all() -> void:
	for child in _holder.get_children():
		child.queue_free()
	_nodes = {}
	for part_name: String in file.parts:
		var node := MeshInstance3D.new()
		node.position = file.parts[part_name].at
		node.visible = not _hidden.has(part_name)
		_holder.add_child(node)
		_nodes[part_name] = node
		_show_part(part_name)


func _show_part(part_name: String) -> void:
	var node: MeshInstance3D = _nodes[part_name]
	node.mesh = VoxelFile.mesh_of(file.shape_of(file.parts[part_name]), null if _is_game_look else Color(Files.config.get("crew_colour", "#4080d0")))
	node.material_override = _game_look if _is_game_look else _paint_look
	node.set_instance_shader_parameter("part_at", file.parts[part_name].at)


func _fill_parts() -> void:
	for child in _parts_box.get_children():
		child.queue_free()
	for part_name: String in file.parts:
		var row := HBoxContainer.new()
		_parts_box.add_child(row)
		Kit.check(row, part_name.capitalize(), "Off: this part is hidden, so that you can reach what is behind it", not _hidden.has(part_name), func(is_on: bool) -> void:
			if is_on:
				_hidden.erase(part_name)
			else:
				_hidden[part_name] = true
			_nodes[part_name].visible = is_on)
	var count := 0
	for part: VoxelFile.Part in file.parts.values():
		count += part.cubes.size() - part.cubes.count(0)
	_about.text = "%s: %d cubes.   Left mouse button: use the tool.   Right: turn the view.   Middle: move the view.   Wheel: closer or farther." % [Registry.nice_name(file.path), count]


func _fill_palette() -> void:
	for child in _palette.get_children():
		child.queue_free()
	var used := {}
	for part: VoxelFile.Part in file.parts.values():
		for number in range(1, file.materials.size()):
			used[number] = used.get(number, 0) + part.cubes.count(number)
	var numbers := used.keys().filter(func(number: int) -> bool: return used[number] > 0)
	numbers.sort_custom(func(a: int, b: int) -> bool: return used[a] > used[b])
	for number: int in numbers.slice(0, 60):
		var look: Dictionary = file.materials[number]
		var paint := StyleBoxFlat.new()
		paint.bg_color = file.colour_of(number)
		paint.set_corner_radius_all(4)
		var dot := Kit.button(_palette, "", "#%s, %s%s\n%d cubes" % [file.colour_of(number).to_html(false), Files.config.layer_names.get(Files.config.layers[look.code & 15], Files.config.layers[look.code & 15]), ", team colour" if look.code & VoxelFile.CREW else "", used[number]], take_material.bind(number))
		dot.custom_minimum_size = Vector2(26, 26)
		for state: String in ["normal", "hover", "pressed"]:
			dot.add_theme_stylebox_override(state, paint)


## The brush takes over the colour and surface of a material.
func take_material(number: int) -> void:
	var code: int = file.materials[number].code
	tint = file.colour_of(number)
	layer = Files.config.layers[code & 15]
	flags = code & 112
	_picker.color = tint
	_layers.select(Files.config.layers.find(layer))
	_glow.set_pressed_no_signal(flags & VoxelFile.GLOW)
	_metal.set_pressed_no_signal(flags & VoxelFile.METAL)
	_crew.set_pressed_no_signal(flags & VoxelFile.CREW)


func set_colour(colour: Color) -> void:
	tint = colour
	_picker.color = colour


func _look_from() -> void:
	_camera.position = _middle + _camera.basis.z * _far
	_over.queue_redraw()


# --- the mouse ---

## The first cube on a line through the picture: {part, cube, side}, or empty.
func cube_at(spot: Vector2) -> Dictionary:
	var share := Vector2(_view.size) / _screen.size
	var from := _camera.project_ray_origin(spot * share)
	var way := _camera.project_ray_normal(spot * share)
	var best := {}
	var nearest := INF
	for part_name: String in file.parts:
		if _hidden.has(part_name):
			continue
		var part: VoxelFile.Part = file.parts[part_name]
		var hit := _walk(part, from * part.per_cell, way)
		if hit and hit.far / part.per_cell < nearest:
			nearest = hit.far / part.per_cell
			best = {part = part_name, cube = hit.cube, side = hit.side}
	return best


# From cube to cube along the line until one is full.
static func _walk(part: VoxelFile.Part, from: Vector3, way: Vector3) -> Dictionary:
	var box := AABB(part.low, part.size)
	var far := 0.0
	var side := Vector3i.ZERO
	if not box.has_point(from):
		var entry: Variant = box.intersects_ray(from, way)
		if entry == null:
			return {}
		far = (entry - from).length()
		var middle: Vector3 = (entry - box.get_center()) / (box.size * 0.5)
		side[middle.abs().max_axis_index()] = int(signf(middle[middle.abs().max_axis_index()]))
	var cube := Vector3i((from + way * (far + 0.0005)).floor()).clamp(part.low, part.low + part.size - Vector3i.ONE)
	var next := Vector3.ZERO
	var step := Vector3i(way.sign())
	for axis in 3:
		next[axis] = INF if step[axis] == 0 else (cube[axis] + int(step[axis] > 0) - from[axis]) / way[axis]
	while part.has(cube):
		if part.get_cube(cube):
			return {cube = cube, side = side, far = far}
		var axis := next.min_axis_index()
		far = next[axis]
		next[axis] += absf(1.0 / way[axis])
		cube[axis] += step[axis]
		side = Vector3i.ZERO
		side[axis] = -step[axis]
	return {}


func _on_mouse(event: InputEvent) -> void:
	if not file.path:
		return
	if event is InputEventMouseButton:
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_far = clampf(_far * (0.88 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.136), 0.2, 300.0)
			_look_from()
		elif event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			get_window().gui_release_focus()
			_begin_stroke()
			_use_tool(event.position, event.alt_pressed)
		elif event.button_index == MOUSE_BUTTON_LEFT:
			end_stroke()
	elif event is InputEventMouseMotion:
		if event.button_mask & MOUSE_BUTTON_MASK_MIDDLE or (event.button_mask & MOUSE_BUTTON_MASK_RIGHT and event.shift_pressed):
			var unit := 2.0 * _far * tan(deg_to_rad(_camera.fov) * 0.5) / _screen.size.y
			_middle += (-_camera.basis.x * event.relative.x + _camera.basis.y * event.relative.y) * unit
			_look_from()
		elif event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
			var turn := _camera.basis.get_euler()
			_camera.basis = Basis.from_euler(Vector3(clampf(turn.x - event.relative.y * 0.008, -1.55, 1.55), turn.y - event.relative.x * 0.008, 0.0))
			_look_from()
		elif event.button_mask & MOUSE_BUTTON_MASK_LEFT and _is_stroking:
			if tool in ["paint", "remove"] or event.alt_pressed:
				_use_tool(event.position, event.alt_pressed)
		_hover = cube_at(event.position)
		_over.queue_redraw()


func _draw_over() -> void:
	if _hover.is_empty():
		return
	var part: VoxelFile.Part = file.parts[_hover.part]
	var box := _brush_box(_hover.cube + (_hover.side if tool == "add" else Vector3i.ZERO), _hover.side)
	var shown := AABB(Vector3(box[0]) / part.per_cell, Vector3(box[1] - box[0] + Vector3i.ONE) / part.per_cell)
	var share := _screen.size / Vector2(_view.size)
	for index in 8:
		for axis in 3:
			if not index >> axis & 1:
				var ends: Array[Vector2] = []
				for corner: int in [index, index | 1 << axis]:
					ends.append(_camera.unproject_position(shown.position + shown.size * Vector3(corner & 1, corner >> 1 & 1, corner >> 2)) * share)
				_over.draw_line(ends[0], ends[1], Color(0, 0, 0, 0.5), 4.0, true)
				_over.draw_line(ends[0], ends[1], tint if tool in ["paint", "add"] else Color.WHITE, 2.0, true)


# --- the tools ---

# First and last cube of the brush. It is flat, one cube thick, on the side that was hit.
func _brush_box(cube: Vector3i, side: Vector3i) -> Array[Vector3i]:
	if tool not in ["paint", "add", "remove"]:
		return [cube, cube]
	var wide := Vector3i.ONE * (brush - 1)
	wide[Vector3(side).abs().max_axis_index()] = 0
	@warning_ignore("integer_division")
	var first := cube - wide / 2
	return [first, first + wide]


func _begin_stroke() -> void:
	_stroke = {}
	_changed_parts = {}
	_is_stroking = true


func _use_tool(spot: Vector2, is_picking := false) -> void:
	var hit := cube_at(spot)
	if hit:
		use_tool_on(hit.part, hit.cube, hit.side, "pick" if is_picking else tool)


## What a click does. Also for tests: between _begin_stroke() and end_stroke() it is one step of undo.
func use_tool_on(part_name: String, cube: Vector3i, side: Vector3i, with_tool: String) -> void:
	var part: VoxelFile.Part = file.parts[part_name]
	var number := file.material(Files.config.layers.find(layer) + flags, VoxelFile.tint_of(tint))
	match with_tool:
		"pick":
			take_material(part.get_cube(cube))
		"fill":
			var old := part.get_cube(cube)
			var todo: Array[Vector3i] = [cube]
			var seen := {cube: true}
			while todo:
				var now: Vector3i = todo.pop_back()
				_set_cube(part_name, now, number)
				for way in VoxelFile.WAYS:
					if not seen.has(now + way) and part.get_cube(now + way) == old:
						seen[now + way] = true
						todo.append(now + way)
		"replace":
			var old := part.get_cube(cube)
			for other: String in file.parts:
				var cubes: PackedInt32Array = file.parts[other].cubes
				var at := cubes.find(old)
				while at >= 0:
					_set_cube(other, file.parts[other].cube_at(at), number)
					at = cubes.find(old, at + 1)
		_:
			var box := _brush_box(cube + (side if with_tool == "add" else Vector3i.ZERO), side)
			for x in range(box[0].x, box[1].x + 1):
				for y in range(box[0].y, box[1].y + 1):
					for z in range(box[0].z, box[1].z + 1):
						var one := Vector3i(x, y, z)
						# Paint and Remove touch only cubes that are there, Add only free places that touch the model.
						if with_tool == "add":
							if not part.get_cube(one) and part.get_cube(one - side):
								_set_cube(part_name, one, number)
						elif part.get_cube(one):
							_set_cube(part_name, one, 0 if with_tool == "remove" else number)
	if _changed_parts and (Time.get_ticks_msec() > _next_look or not _is_stroking):
		_show_changed()


func _set_cube(part_name: String, cube: Vector3i, number: int) -> void:
	_set_one(part_name, cube, number)
	if is_mirrored:
		var other := part_name.replace("Left", "#").replace("Right", "Left").replace("#", "Right")
		_set_one(other if file.parts.has(other) else part_name, Vector3i(-1 - cube.x, cube.y, cube.z), number)


func _set_one(part_name: String, cube: Vector3i, number: int) -> void:
	var part: VoxelFile.Part = file.parts[part_name]
	var old := part.get_cube(cube)
	if old == number:
		return
	var key := [part_name, cube]
	_stroke[key] = [_stroke[key][0] if _stroke.has(key) else old, number]
	part.set_cube(cube, number)
	_changed_parts[part_name] = true


# Big models take a moment to show, so while the mouse moves they are shown less often.
func _show_changed() -> void:
	var began := Time.get_ticks_msec()
	for part_name: String in _changed_parts:
		_show_part(part_name)
	_changed_parts = {}
	_next_look = Time.get_ticks_msec() + (Time.get_ticks_msec() - began) * 2


func end_stroke() -> void:
	_is_stroking = false
	_show_changed()
	if _stroke:
		history.create_action("Stroke")
		history.add_do_method(_put_cubes.bind(_stroke, 1))
		history.add_undo_method(_put_cubes.bind(_stroke, 0))
		history.commit_action(false)
		_stroke = {}
		_fill_palette()


func _put_cubes(changes: Dictionary, which: int) -> void:
	for key: Array in changes:
		file.parts[key[0]].set_cube(key[1], changes[key][which])
		_changed_parts[key[0]] = true
	_show_changed()
	_fill_palette()


func undo() -> void:
	studio.say("Undone: one step." if history.undo() else "Nothing to undo.")


func redo() -> void:
	studio.say("Done again: one step." if history.redo() else "Nothing to do again.")


func on_key(key: InputEventKey) -> bool:
	if key.ctrl_pressed:
		return false
	for one: String in TOOLS:
		if TOOLS[one][1] == key.keycode:
			_tool_buttons[one].button_pressed = true
			return true
	return false


func on_model_changed() -> void:
	pass
