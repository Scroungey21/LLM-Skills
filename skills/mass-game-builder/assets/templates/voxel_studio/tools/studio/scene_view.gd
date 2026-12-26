# scene_view.gd - The picture in the middle of the scene editor: shows the scene, and moves, turns and sizes things with the mouse.
# WHAT:      two views. "Picture view" looks through the camera of the picture and shows the title and the glow.
#            "Free view" lets you look around the scene. The right mouse button, the middle one and the wheel lead there.
#            The handles: arrows move, rings turn, the square makes bigger or smaller. A drag is one step of undo.
# TALKS TO:  scene_editor.gd owns the scene and listens to the signals. scene_stage.gd is the 3D world, composer.gd the look.
# EDIT HERE: SNAP_*: the steps while Ctrl is down. GLOW_FROM_TILES: how much light glowing tiles give in the preview.
extends Control

const Files := preload("files.gd")
const Stage := preload("scene_stage.gd")
const Composer := preload("composer.gd")
const SNAP_MOVE := 0.5
const SNAP_TURN := 15.0
const SNAP_SIZE := 0.1
const AXES: Array[Vector3] = [Vector3.RIGHT, Vector3.UP, Vector3.BACK]
const AXIS_COLOURS: Array[Color] = [Color("#ff5a5a"), Color("#7be05a"), Color("#5aa5ff")]
const HANDLE := 78.0
const GLOW_FROM_TILES := 0.4

## Something was clicked: its id and the name of its part, or two empty texts.
signal picked(id: String, part: String)
## While dragging. `change` is {move: Vector3}, {turn: Basis} (seen from the thing itself) or {size: share}.
signal dragged(change: Dictionary)
signal drag_ended
signal title_dragged(change: Dictionary)
signal view_changed(is_free: bool)

var stage := Stage.new()
var mode := "move"
var is_free := false
var is_title_picked := false
var selected := ""
var part := ""
var scene := {}

var _view := SubViewport.new()
var _camera := Camera3D.new()
var _around := Environment.new()
var _bounces: Array[DirectionalLight3D] = []
var _screen := ColorRect.new()
var _over := Control.new()
var _look: ShaderMaterial = Composer.new_look()
var _grabbed := ""
var _grab_start := Vector2.ZERO
var _grab_turn := 0.0
var _is_dragging := false
var _is_second_click := false
var _clicked_part := ""
var _free_middle := Vector3.ZERO
var _free_far := 30.0
var _hover := ""


func _ready() -> void:
	clip_contents = true
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.positional_shadow_atlas_size = 4096
	add_child(_view)
	_view.add_child(stage)
	_view.add_child(_camera)
	var world := WorldEnvironment.new()
	_around.background_mode = Environment.BG_COLOR
	_around.background_color = Color(0, 0, 0, 0)
	_around.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_around.ssao_enabled = true
	world.environment = _around
	_view.add_child(world)
	# In the final render glowing tiles light everything from below. The quick preview has these two lights for it.
	for lean: float in [70.0, 20.0]:
		var bounce := DirectionalLight3D.new()
		bounce.rotation_degrees = Vector3(lean, 0, 0)
		bounce.light_color = Color(Files.config.get("tiles", {}).get("glow_light", "#ffffff"))
		bounce.light_energy = GLOW_FROM_TILES
		bounce.light_specular = 0.0
		_bounces.append(bounce)
		_view.add_child(bounce)
	_screen.material = _look
	add_child(_screen)
	_over.set_anchors_preset(PRESET_FULL_RECT)
	_over.draw.connect(_draw_over)
	_over.gui_input.connect(_on_mouse)
	add_child(_over)
	resized.connect(refresh)


## Shows the scene as it is now.
func show_scene(new_scene: Dictionary) -> void:
	scene = new_scene
	stage.show_scene(scene)
	var has_glow := stage.things.values().any(func(shown: Stage.Shown) -> bool: return shown.shapes.any(func(shape: Array) -> bool: return shape[2] == "glowing tiles"))
	for bounce in _bounces:
		bounce.visible = has_glow
	refresh()


func refresh() -> void:
	if scene.is_empty() or size.x < 8 or size.y < 8:
		return
	var shape := Vector2(scene.size[0], scene.size[1])
	var frame := Rect2(Vector2.ZERO, size)
	if not is_free:
		var room := size - Vector2.ONE * 16.0
		frame.size = (shape * minf(room.x / shape.x, room.y / shape.y)).round()
		frame.position = ((size - frame.size) * 0.5).round()
	_screen.position = frame.position
	_screen.size = frame.size
	_view.size = Vector2i(frame.size * get_window().content_scale_factor).max(Vector2i.ONE * 8)
	_around.ambient_light_color = Color(scene.soft_light.colour)
	_around.ambient_light_energy = scene.soft_light.power
	_camera.far = 500.0
	_camera.fov = rad_to_deg(2.0 * atan(18.0 / scene.camera.lens))
	_camera.keep_aspect = Camera3D.KEEP_WIDTH if frame.size.x > frame.size.y else Camera3D.KEEP_HEIGHT
	var shown := scene
	if is_free:
		_camera.position = _free_middle + _camera.basis.z * _free_far
		shown = scene.duplicate()
		shown.size = [frame.size.x, frame.size.y]
		shown.title = null
		shown.post = {glow = 0, edges = 0, blur = 0, veil = 0, veil_colour = "#000000"}
		if scene.background.kind == "clear":
			shown.background = {kind = "colour", colour = "#3a3d4a"}
	else:
		_camera.transform = Transform3D(Stage.turn_of(scene.camera.turn), Stage.to_vector(scene.camera.place))
	Composer.set_look(_look, shown, _view.get_texture(), false, 1000)
	_over.queue_redraw()


func set_free(is_on: bool) -> void:
	if is_on and not is_free:
		# Look around the point that is in the middle of the picture, at the depth of what is selected.
		var target: Vector3 = stage.things[selected].root.global_position if stage.things.has(selected) else Vector3.ZERO
		_free_far = clampf((target - _camera.position).dot(-_camera.basis.z), 2.0, 300.0)
		_free_middle = _camera.position - _camera.basis.z * _free_far
	is_free = is_on
	refresh()
	view_changed.emit(is_free)


## The free view goes to what is selected.
func look_at_selected() -> void:
	set_free(true)
	if stage.things.has(selected):
		var box: AABB = stage.things[selected].root.global_transform * stage.box_of(selected)
		_free_middle = box.get_center()
		_free_far = maxf(box.size.length() * 1.9, 3.0) * scene.camera.lens / 50.0
	refresh()


func camera_place() -> Transform3D:
	return _camera.transform


## A good place for something new: in the middle of the view, at the depth of the main things.
func middle_of_view() -> Vector3:
	var way := -_camera.basis.z
	var far := _free_far if is_free else (-_camera.position.z / way.z if absf(way.z) > 0.2 else 20.0)
	return (_camera.position + way * clampf(far, 2.0, 200.0)).snappedf(0.01)


# --- where things are on the screen ---

func _to_screen(place: Vector3) -> Vector2:
	return _camera.unproject_position(place) * _screen.size / Vector2(_view.size) + _screen.position


func _to_view(spot: Vector2) -> Vector2:
	return (spot - _screen.position) * Vector2(_view.size) / _screen.size


func _handle_node() -> Node3D:
	if not stage.things.has(selected):
		return null
	var shown: Stage.Shown = stage.things[selected]
	return shown.joints[part] if part and shown.joints.has(part) else shown.root


# How many world units one pixel is, at this place.
func _unit(place: Vector3) -> float:
	var deep := maxf(0.1, (place - _camera.global_position).dot(-_camera.global_basis.z))
	var across := _screen.size.x if _camera.keep_aspect == Camera3D.KEEP_WIDTH else _screen.size.y
	return 2.0 * deep * tan(deg_to_rad(_camera.fov) * 0.5) / across


## Joints can only turn. Only the tool in the hand can also slide and grow.
func shown_mode() -> String:
	return "turn" if part and part != Stage.TOOL else mode


func _ring(node: Node3D, axis: int) -> PackedVector2Array:
	var points := PackedVector2Array()
	var turn := node.global_basis.orthonormalized()
	var far := HANDLE * _unit(node.global_position)
	for step in 41:
		var way := TAU * step / 40.0
		points.append(_to_screen(node.global_position + turn * (AXES[(axis + 1) % 3] * cos(way) + AXES[(axis + 2) % 3] * sin(way)) * far))
	return points


func _title_frame() -> Rect2:
	var box := Composer.title_box(scene, Composer.title_shape(scene), false)
	return Rect2(_screen.position + box.position * _screen.size, box.size * _screen.size)


func _has_title() -> bool:
	return not is_free and scene.get("title") != null


# --- drawing the handles ---

func _draw_over() -> void:
	if scene.is_empty():
		return
	if not is_free:
		_over.draw_rect(Rect2(_screen.position, _screen.size).grow(1), Color(1, 1, 1, 0.25), false, 1.0)
	if is_title_picked and _has_title():
		var frame := _title_frame()
		_over.draw_rect(frame, AXIS_COLOURS[2], false, 2.0)
		_over.draw_rect(Rect2(frame.end - Vector2.ONE * 8, Vector2.ONE * 16), Color.WHITE)
		return
	var node := _handle_node()
	if node == null:
		return
	_draw_box(node)
	var middle := _to_screen(node.global_position)
	match shown_mode():
		"move":
			for axis in 3:
				var end := _to_screen(node.global_position + AXES[axis] * HANDLE * _unit(node.global_position))
				var tone := AXIS_COLOURS[axis] if _hover != str(axis) else Color.WHITE
				_over.draw_line(middle, end, Color(0, 0, 0, 0.5), 6.0, true)
				_over.draw_line(middle, end, tone, 3.0, true)
				_over.draw_circle(end, 7.0, tone)
			_over.draw_rect(Rect2(middle - Vector2.ONE * 7, Vector2.ONE * 14), Color.WHITE if _hover == "free" else Color("#ffb52e"))
		"turn":
			for axis in 3:
				var ring := _ring(node, axis)
				_over.draw_polyline(ring, Color(0, 0, 0, 0.45), 6.0, true)
				_over.draw_polyline(ring, AXIS_COLOURS[axis] if _hover != str(axis) else Color.WHITE, 3.0, true)
			_over.draw_circle(middle, 4.0, Color("#ffb52e"))
		"size":
			var corner := middle + Vector2(1, -1) * HANDLE * 0.7
			_over.draw_line(middle, corner, Color("#ffb52e"), 3.0, true)
			_over.draw_rect(Rect2(corner - Vector2.ONE * 9, Vector2.ONE * 18), Color.WHITE if _hover == "size" else Color("#ffb52e"))


func _draw_box(node: Node3D) -> void:
	if stage.things[selected].row.type in ["blocks", "light"]:
		return
	var box := stage.box_of(selected, part)
	for index in 8:
		for axis in 3:
			if not index >> axis & 1:
				var from := node.global_transform * box.get_endpoint(_corner(index))
				var to := node.global_transform * box.get_endpoint(_corner(index | 1 << axis))
				if not _camera.is_position_behind(from) and not _camera.is_position_behind(to):
					_over.draw_line(_to_screen(from), _to_screen(to), Color(1, 0.71, 0.18, 0.55), 1.0, true)


# Godot counts the corners of a box with z first.
static func _corner(index: int) -> int:
	return (index & 1) << 2 | (index & 2) | index >> 2 & 1


# Which handle is under the mouse.
func _handle_at(spot: Vector2) -> String:
	if is_title_picked and _has_title():
		var frame := _title_frame()
		return "title size" if spot.distance_to(frame.end) < 14.0 else "title" if frame.has_point(spot) else ""
	var node := _handle_node()
	if node == null:
		return ""
	var middle := _to_screen(node.global_position)
	match shown_mode():
		"move":
			for axis in 3:
				var end := _to_screen(node.global_position + AXES[axis] * HANDLE * _unit(node.global_position))
				if end.distance_to(middle) > 12.0 and Geometry2D.get_closest_point_to_segment(spot, middle + (end - middle) * 0.2, end).distance_to(spot) < 9.0:
					return str(axis)
			return "free" if middle.distance_to(spot) < 12.0 else ""
		"turn":
			var best := 10.0
			var found := ""
			for axis in 3:
				var ring := _ring(node, axis)
				for index in ring.size() - 1:
					var far := Geometry2D.get_closest_point_to_segment(spot, ring[index], ring[index + 1]).distance_to(spot)
					if far < best:
						best = far
						found = str(axis)
			return found
	return "size" if (middle + Vector2(1, -1) * HANDLE * 0.7).distance_to(spot) < 16.0 else ""


# --- the mouse ---

func _on_mouse(event: InputEvent) -> void:
	if scene.is_empty():
		return
	if event is InputEventMouseButton:
		var spot: Vector2 = event.position
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			set_free(true)
			_free_far = clampf(_free_far * (0.88 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.136), 0.5, 400.0)
			refresh()
		elif event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			get_window().gui_release_focus()
			_grab_start = spot
			_is_dragging = false
			_grabbed = _handle_at(spot)
			if not _grabbed:
				_pick(spot)
		elif event.button_index == MOUSE_BUTTON_LEFT:
			if _is_dragging:
				drag_ended.emit()
			elif _is_second_click:
				picked.emit(selected, _clicked_part)
			_is_second_click = false
			_grabbed = ""
			_is_dragging = false
	elif event is InputEventMouseMotion:
		if event.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE):
			_look_around(event)
		elif event.button_mask & MOUSE_BUTTON_MASK_LEFT and _grabbed:
			if _is_dragging or event.position.distance_to(_grab_start) > 3.0:
				if not _is_dragging:
					_grab_turn = 0.0
					if _is_second_click and part != Stage.TOOL:
						picked.emit(selected, "")
				_is_dragging = true
				_drag(event)
		else:
			_hover = _handle_at(event.position)
			_over.queue_redraw()


func _look_around(event: InputEventMouseMotion) -> void:
	set_free(true)
	if event.button_mask & MOUSE_BUTTON_MASK_MIDDLE or event.shift_pressed:
		var unit := _unit(_free_middle)
		_free_middle += (-_camera.basis.x * event.relative.x + _camera.basis.y * event.relative.y) * unit
	else:
		var turn := _camera.basis.get_euler()
		_camera.basis = Basis.from_euler(Vector3(clampf(turn.x - event.relative.y * 0.007, -1.5, 1.5), turn.y - event.relative.x * 0.007, 0.0))
	refresh()


func _pick(spot: Vector2) -> void:
	if _has_title() and not is_title_picked and _title_frame().has_point(spot):
		is_title_picked = true
		_grabbed = "title"
		picked.emit("", "")
		_over.queue_redraw()
		return
	is_title_picked = false
	var from := _camera.project_ray_origin(_to_view(spot))
	var hit := stage.pick(from, _camera.project_ray_normal(_to_view(spot)))
	if hit.is_empty():
		picked.emit("", "")
	else:
		# The first click takes the whole thing, the next one the part of a character under the mouse. A drag moves the whole thing.
		if hit.id == selected:
			_clicked_part = hit.part if stage.things[hit.id].joints.size() > 1 else ""
			_is_second_click = true
		else:
			picked.emit(hit.id, "")
		if mode == "move":
			_grabbed = "free"
	_over.queue_redraw()


func _drag(event: InputEventMouseMotion) -> void:
	var way := event.position - _grab_start
	if _grabbed.begins_with("title"):
		title_dragged.emit({size = 2.0 * event.relative.x / _screen.size.x} if _grabbed == "title size" else {move = event.relative / _screen.size})
		return
	var node := _handle_node()
	if node == null:
		return
	# Everything counts from where the drag began, so that steps with Ctrl stay exact.
	if _grabbed == "free":
		var move := (_camera.basis.x * way.x - _camera.basis.y * way.y) * _unit(node.global_position)
		dragged.emit({move = move.snappedf(SNAP_MOVE) if event.ctrl_pressed else move})
	elif _grabbed == "size":
		var share := exp((way.x - way.y) / 180.0)
		dragged.emit({size = snappedf(share, SNAP_SIZE) if event.ctrl_pressed else share})
	elif shown_mode() == "move":
		var axis := AXES[int(_grabbed)]
		var line := (_to_screen(node.global_position + axis * _unit(node.global_position) * 50.0) - _to_screen(node.global_position)) / 50.0
		var far := way.dot(line) / maxf(line.length_squared(), 0.02) * _unit(node.global_position)
		dragged.emit({move = axis * (snappedf(far, SNAP_MOVE) if event.ctrl_pressed else far)})
	else:
		var axis := AXES[int(_grabbed)]
		var middle := _to_screen(node.global_position)
		var faces := signf((node.global_basis * axis).dot(_camera.global_position - node.global_position))
		_grab_turn -= (event.position - event.relative - middle).angle_to(event.position - middle) * (faces if faces else 1.0)
		dragged.emit({turn = Basis(axis, snappedf(_grab_turn, deg_to_rad(SNAP_TURN)) if event.ctrl_pressed else _grab_turn)})


## The picture as the preview shows it now, for tests and for proof.
func preview_image() -> Image:
	return _view.get_texture().get_image()
