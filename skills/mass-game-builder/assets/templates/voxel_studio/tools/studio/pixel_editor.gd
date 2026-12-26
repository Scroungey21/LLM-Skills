# pixel_editor.gd - The part of the studio where flat pictures are drawn: tiles, buttons, icons, store pictures.
# WHAT:      left: all pictures. Middle: the picture, very near if you want. Right: tools, colour and the tile preview.
#            Every stroke is one step of undo. "Save" writes the file, and the game shows it. The first file is always kept.
# TALKS TO:  files.gd (keeps the original), studio.gd (reads the picture into the game again).
# EDIT HERE: TOOLS: names, keys and explanations. Which pictures are made of tiles: "tile_sheets" in studio_config.json.
extends HBoxContainer

const Files := preload("files.gd")
const Kit := preload("ui_kit.gd")
const Registry := preload("registry.gd")
const TOOLS := {
	"pencil": ["Pencil", KEY_B, "Draws pixels (B)"],
	"eraser": ["Eraser", KEY_E, "Makes pixels clear (E)"],
	"fill": ["Fill", KEY_G, "Fills touching pixels of the same colour (G)"],
	"replace": ["Replace colour", KEY_T, "Changes every pixel of this colour, in the whole picture or in the selection (T)"],
	"line": ["Line", KEY_L, "Draws a straight line (L)"],
	"box": ["Box", KEY_R, "Draws a rectangle (R)"],
	"select": ["Select", KEY_S, "Drag a frame. Then drag inside it to move those pixels (S).\nCtrl+C copies, Ctrl+V pastes, Delete clears, Esc lets go."],
	"pick": ["Pick colour", KEY_I, "Takes the colour of a pixel (I, or hold Alt with any tool)"],
}
const CLEAR := Color(0, 0, 0, 0)

var studio: Node
var history := UndoRedo.new()
var path := ""
var image: Image
var tool := "pencil"
var tint := Color("#d04040")
var brush := 1
var is_mirrored := false
var is_box_full := false

var _saved_version := 1
var _before: Image
var _from := Vector2i.ZERO
var _last := Vector2i.ZERO
var _is_drawing := false
var _selection := Rect2i()
var _floating: Image
var _floating_look: ImageTexture
var _floating_at := Vector2i.ZERO
var _copied: Image
var _hover := Vector2i(-1, -1)
var _zoom := 4.0
var _corner := Vector2.ZERO
var _has_grid := true

var _pictures := ItemList.new()
var _search: LineEdit
var _canvas := Control.new()
var _shown := ImageTexture.new()
var _picker: ColorPicker
var _tool_buttons := {}
var _tile := TextureRect.new()
var _about: Label


func title() -> String:
	return "Pictures"


func _ready() -> void:
	name = "Pictures"
	_build_left()
	_build_middle()
	_build_right()
	history.version_changed.connect(func() -> void: studio.refresh_title())
	studio.thumbs.made.connect(func(one: String, picture: Texture2D) -> void:
		for index in _pictures.item_count:
			if _pictures.get_item_metadata(index) == one:
				_pictures.set_item_icon(index, picture))
	studio.library_changed.connect(fill_pictures)
	fill_pictures()


# --- building ---

func _build_left() -> void:
	var left := Kit.panel(self, 270)
	Kit.heading(left, "Pictures")
	_search = Kit.text(left, "", "Search the pictures", func(_text: String) -> void: fill_pictures())
	_pictures.size_flags_vertical = SIZE_EXPAND_FILL
	_pictures.focus_mode = FOCUS_NONE
	_pictures.fixed_icon_size = Vector2i(44, 44)
	_pictures.item_selected.connect(func(index: int) -> void: _on_picture_chosen(_pictures.get_item_metadata(index)))
	left.add_child(_pictures)


func _build_middle() -> void:
	var middle := VBoxContainer.new()
	middle.size_flags_horizontal = SIZE_EXPAND_FILL
	add_child(middle)
	var bar := Kit.flow(middle)
	var group := ButtonGroup.new()
	for key: String in TOOLS:
		_tool_buttons[key] = Kit.toggle(bar, TOOLS[key][0], TOOLS[key][2], func(is_on: bool) -> void:
			if is_on:
				_drop()
				tool = key
				_canvas.queue_redraw(), group)
	_tool_buttons.pencil.button_pressed = true
	Kit.button(bar, "Undo", "One step back (Ctrl+Z)", undo)
	Kit.button(bar, "Redo", "One step forward (Ctrl+Y)", redo)
	Kit.button(bar, "Whole picture", "Shows all of it (F)", fit)
	Kit.button(bar, "Save", "Writes the picture. The game shows it from now on (Ctrl+S).", save)
	Kit.button(bar, "Original", "Takes the first picture back, here and in the game", revert)
	_canvas.size_flags_vertical = SIZE_EXPAND_FILL
	_canvas.size_flags_horizontal = SIZE_EXPAND_FILL
	_canvas.clip_contents = true
	_canvas.texture_filter = TEXTURE_FILTER_NEAREST
	_canvas.draw.connect(_draw_canvas)
	_canvas.gui_input.connect(_on_mouse)
	middle.add_child(_canvas)
	_about = Kit.note(middle, "")


func _build_right() -> void:
	var right := Kit.long_panel(self, 360)
	Kit.heading(right, "Colour")
	_picker = Kit.picker(right, tint, func(colour: Color) -> void: tint = colour, true)
	Kit.note(right, "The small pipette in the picker takes a colour from anywhere on the screen.")
	Kit.heading(right, "Brush")
	Kit.slider(Kit.row(right, "Size"), 1, 1, 32, "How many pixels wide", func(value: float) -> void: brush = roundi(value)).step = 1
	Kit.check(right, "Both sides at once", "What you draw on the left also appears on the right", false, func(is_on: bool) -> void: is_mirrored = is_on)
	Kit.check(right, "Full boxes", "Off: Box draws only the frame", false, func(is_on: bool) -> void: is_box_full = is_on)
	Kit.check(right, "Grid", "Lines between the pixels when you are near", true, func(is_on: bool) -> void:
		_has_grid = is_on
		_canvas.queue_redraw())
	Kit.heading(right, "Selection, or the whole picture")
	var row := Kit.flow(right)
	Kit.button(row, "Brighter", "A little brighter", adjust.bind(0.0, 1.0, 1.08))
	Kit.button(row, "Darker", "A little darker", adjust.bind(0.0, 1.0, 0.92))
	Kit.button(row, "Stronger", "Stronger colours", adjust.bind(0.0, 1.12, 1.0))
	Kit.button(row, "Paler", "Paler colours", adjust.bind(0.0, 0.88, 1.0))
	Kit.button(row, "Other colour", "Moves all colours one step around the colour circle", adjust.bind(1.0 / 24.0, 1.0, 1.0))
	Kit.button(row, "Flip", "Left becomes right", flip)
	Kit.heading(right, "Side by side")
	Kit.note(right, "The picture, or the tile under the mouse, three times in each direction. Seams show here.")
	_tile.custom_minimum_size = Vector2(300, 300)
	_tile.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_tile.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_tile.texture_filter = TEXTURE_FILTER_NEAREST
	right.add_child(_tile)


func fill_pictures() -> void:
	_pictures.clear()
	for one in Registry.of_kind("picture"):
		if _search.text and not one.containsn(_search.text):
			continue
		_pictures.add_item(Registry.nice_name(one) + ("  (changed)" if FileAccess.file_exists(Files.kept(one)) else ""), studio.thumbs.want(one))
		_pictures.set_item_metadata(-1, one)
		_pictures.set_item_tooltip(-1, one)
		if one == path:
			_pictures.select(_pictures.item_count - 1)


# --- opening and saving ---

func _on_picture_chosen(one: String) -> void:
	if one != path and not await studio.may_leave(self):
		fill_pictures()
		return
	open(one)


func open(one: String) -> void:
	var read := Image.load_from_file(Files.path(one))
	if read == null:
		studio.say("This picture cannot be read: " + one, true)
		return
	path = one
	image = read
	image.convert(Image.FORMAT_RGBA8)
	_shown = ImageTexture.create_from_image(image)
	_selection = Rect2i()
	_floating = null
	history.clear_history()
	_saved_version = history.get_version()
	fill_pictures()
	fit.call_deferred()
	_show_tile()
	studio.refresh_title()


func is_changed() -> bool:
	return history.get_version() != _saved_version


func save() -> bool:
	if not path:
		return true
	_drop()
	var failed := Files.keep(path)
	if not failed:
		failed = image.save_png(Files.path(path)) if image.detect_alpha() else _without_alpha().save_png(Files.path(path))
	if failed:
		studio.say("Not saved: " + error_string(failed), true)
		return false
	_saved_version = history.get_version()
	fill_pictures()
	studio.refresh_title()
	studio.read_into_game(path, "Saved. The game shows the new picture.")
	return true


func _without_alpha() -> Image:
	var plain: Image = image.duplicate()
	plain.convert(Image.FORMAT_RGB8)
	return plain


func revert() -> void:
	if not FileAccess.file_exists(Files.kept(path)):
		studio.say("This picture is still as it came.")
	elif await Kit.ask(self, "Back to the original?", "All your changes to \"%s\" go away, here and in the game. This cannot be undone." % Registry.nice_name(path), ["Take the original", "Cancel"]) == "Take the original":
		take_original()


func take_original() -> void:
	var failed := DirAccess.copy_absolute(Files.kept(path), Files.path(path))
	if failed:
		studio.say("The original could not be written: " + error_string(failed), true)
		return
	DirAccess.remove_absolute(Files.kept(path))
	open(path)
	studio.read_into_game(path, "The original is back.")


# --- showing ---

func fit() -> void:
	if image:
		var room := _canvas.size - Vector2.ONE * 24.0
		_zoom = maxf(0.05, minf(room.x / image.get_width(), room.y / image.get_height()))
		if _zoom > 1.0:
			_zoom = floorf(_zoom)
		_corner = ((_canvas.size - Vector2(image.get_size()) * _zoom) * 0.5).floor()
		_canvas.queue_redraw()


func _draw_canvas() -> void:
	if image == null:
		return
	var frame := Rect2(_corner, Vector2(image.get_size()) * _zoom)
	# Grey squares behind clear pixels.
	var seen := frame.intersection(Rect2(Vector2.ZERO, _canvas.size))
	_canvas.draw_rect(seen, Color("#4a4d58"))
	for x in range(0, int(seen.size.x), 16):
		for y in range(0, int(seen.size.y), 16):
			@warning_ignore("integer_division")
			if (x / 16 + y / 16) % 2:
				_canvas.draw_rect(Rect2(seen.position + Vector2(x, y), Vector2.ONE * 16.0).intersection(seen), Color("#5c606d"))
	_canvas.draw_texture_rect(_shown, frame, false)
	if _floating:
		_floating_look = ImageTexture.create_from_image(_floating)
		_canvas.draw_texture_rect(_floating_look, Rect2(_corner + Vector2(_floating_at) * _zoom, Vector2(_floating.get_size()) * _zoom), false)
	if _has_grid and _zoom >= 6.0:
		for x in range(maxi(0, floori(-_corner.x / _zoom)), mini(image.get_width(), ceili((_canvas.size.x - _corner.x) / _zoom)) + 1):
			_canvas.draw_line(Vector2(_corner.x + x * _zoom, seen.position.y), Vector2(_corner.x + x * _zoom, seen.end.y), Color(0, 0, 0, 0.45 if x % 8 == 0 else 0.18))
		for y in range(maxi(0, floori(-_corner.y / _zoom)), mini(image.get_height(), ceili((_canvas.size.y - _corner.y) / _zoom)) + 1):
			_canvas.draw_line(Vector2(seen.position.x, _corner.y + y * _zoom), Vector2(seen.end.x, _corner.y + y * _zoom), Color(0, 0, 0, 0.45 if y % 8 == 0 else 0.18))
	var picked := Rect2i(_floating_at, _floating.get_size()) if _floating else _selection
	if picked.has_area():
		var box := Rect2(_corner + Vector2(picked.position) * _zoom, Vector2(picked.size) * _zoom)
		_canvas.draw_rect(box, Color.BLACK, false, 3.0)
		_canvas.draw_rect(box, Color.WHITE, false, 1.0)
	if tool in ["pencil", "eraser", "line", "box"] and _hover.x >= 0:
		@warning_ignore("integer_division")
		var spot := _hover - Vector2i.ONE * (brush / 2 if tool != "box" else 0)
		_canvas.draw_rect(Rect2(_corner + Vector2(spot) * _zoom, Vector2.ONE * _zoom * (brush if tool != "box" else 1)), Color.WHITE, false, 1.0)


func _show() -> void:
	if _shown.get_size() == Vector2(image.get_size()):
		_shown.update(image)
	else:
		_shown = ImageTexture.create_from_image(image)
	_canvas.queue_redraw()


# The tile of a sheet, or the whole picture if it is not one.
func _tile_box(near: Vector2i) -> Rect2i:
	var sheets: Dictionary = Files.config.tile_sheets
	if not sheets.has(path):
		return Rect2i(Vector2i.ZERO, image.get_size())
	var one := image.get_size() / Vector2i(sheets[path][0], sheets[path][1])
	return Rect2i((near / one).clamp(Vector2i.ZERO, Vector2i(sheets[path][0] - 1, sheets[path][1] - 1)) * one, one)


func _show_tile() -> void:
	var one := image.get_region(_tile_box(_last))
	var most := maxi(one.get_width(), one.get_height())
	if most > 256:
		one.resize(maxi(1, one.get_width() * 256 / most), maxi(1, one.get_height() * 256 / most), Image.INTERPOLATE_BILINEAR)
	var nine := Image.create_empty(one.get_width() * 3, one.get_height() * 3, false, Image.FORMAT_RGBA8)
	for index in 9:
		@warning_ignore("integer_division")
		nine.blit_rect(one, Rect2i(Vector2i.ZERO, one.get_size()), one.get_size() * Vector2i(index % 3, index / 3))
	_tile.texture = ImageTexture.create_from_image(nine)


# --- the mouse ---

func _pixel(spot: Vector2) -> Vector2i:
	return Vector2i(((spot - _corner) / _zoom).floor())


func _on_mouse(event: InputEvent) -> void:
	if image == null:
		return
	if event is InputEventMouseButton:
		var pixel := _pixel(event.position)
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var new_zoom := clampf(_zoom * (1.25 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.8), 0.05, 64.0)
			if new_zoom > 2.0:
				new_zoom = roundf(new_zoom) if roundf(new_zoom) != _zoom else _zoom + signf(new_zoom - _zoom)
			_corner = event.position - (event.position - _corner) * new_zoom / _zoom
			_zoom = new_zoom
			_canvas.queue_redraw()
		elif event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			get_window().gui_release_focus()
			press(pixel, event.alt_pressed)
		elif event.button_index == MOUSE_BUTTON_LEFT:
			release(pixel)
	elif event is InputEventMouseMotion:
		var pixel := _pixel(event.position)
		if event.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE):
			_corner += event.relative
		elif _is_drawing:
			move(pixel)
		_hover = pixel if Rect2i(Vector2i.ZERO, image.get_size()).has_point(pixel) else Vector2i(-1, -1)
		_about.text = "%s   %d x %d pixels.   " % [path, image.get_width(), image.get_height()] + ("Pixel %d, %d   #%s" % [pixel.x, pixel.y, image.get_pixelv(pixel).to_html()] if _hover.x >= 0 else "Right mouse button: move.   Wheel: closer or farther.")
		_canvas.queue_redraw()


func press(pixel: Vector2i, is_picking := false) -> void:
	var is_inside := Rect2i(Vector2i.ZERO, image.get_size()).has_point(pixel)
	if tool == "pick" or is_picking:
		if is_inside:
			set_colour(image.get_pixelv(pixel))
		return
	_from = pixel
	_last = pixel
	_is_drawing = true
	_before = image.duplicate()
	match tool:
		"pencil", "eraser":
			_draw_line(image, pixel, pixel)
		"fill":
			if is_inside:
				_fill(pixel)
		"replace":
			if is_inside:
				_replace(image.get_pixelv(pixel))
		"select":
			_press_selection(pixel)
	_show()


func move(pixel: Vector2i) -> void:
	match tool:
		"pencil", "eraser":
			_draw_line(image, _last, pixel)
		"line":
			image.copy_from(_before)
			_draw_line(image, _from, pixel)
		"box":
			image.copy_from(_before)
			_draw_box(_from, pixel)
		"select":
			if _floating:
				_floating_at += pixel - _last
			else:
				_selection = Rect2i(_from.min(pixel), (_from - pixel).abs() + Vector2i.ONE).intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	_last = pixel
	_show()


func release(pixel: Vector2i) -> void:
	if not _is_drawing:
		return
	if tool in ["line", "box"]:
		move(pixel)
	_is_drawing = false
	if tool != "select":
		_keep_step(_before)
	_show()
	_show_tile()


func set_colour(colour: Color) -> void:
	tint = colour
	_picker.color = colour


# --- the tools ---

# With a selection, only pixels inside it change.
func _may_change(pixel: Vector2i) -> bool:
	return (_selection if _selection.has_area() else Rect2i(Vector2i.ZERO, image.get_size())).has_point(pixel)


func _set_pixel(pixel: Vector2i, colour: Color) -> void:
	if _may_change(pixel):
		image.set_pixelv(pixel, colour)
	var twin := Vector2i(image.get_width() - 1 - pixel.x, pixel.y)
	if is_mirrored and _may_change(twin):
		image.set_pixelv(twin, colour)


func _draw_line(_on: Image, from: Vector2i, to: Vector2i) -> void:
	var colour := CLEAR if tool == "eraser" else tint
	var steps := maxi(1, maxi(absi(to.x - from.x), absi(to.y - from.y)))
	for step in steps + 1:
		var spot := Vector2i((Vector2(from) + Vector2(to - from) * step / steps).round())
		for x in brush:
			for y in brush:
				@warning_ignore("integer_division")
				_set_pixel(spot + Vector2i(x - brush / 2, y - brush / 2), colour)


func _draw_box(from: Vector2i, to: Vector2i) -> void:
	var low := from.min(to)
	var high := from.max(to)
	for x in range(low.x, high.x + 1):
		for y in range(low.y, high.y + 1):
			if is_box_full or x < low.x + brush or y < low.y + brush or x > high.x - brush or y > high.y - brush:
				_set_pixel(Vector2i(x, y), tint)


func _fill(from: Vector2i) -> void:
	var old := image.get_pixelv(from)
	if old.is_equal_approx(tint) or not _may_change(from):
		return
	var todo: Array[Vector2i] = [from]
	while todo:
		var pixel: Vector2i = todo.pop_back()
		if not _may_change(pixel) or image.get_pixelv(pixel) != old:
			continue
		image.set_pixelv(pixel, tint)
		for way: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			todo.append(pixel + way)


func _replace(old: Color) -> void:
	_each_pixel(func(colour: Color) -> Color: return tint if colour == old else colour)


func _each_pixel(act: Callable) -> void:
	var box := _selection if _selection.has_area() else Rect2i(Vector2i.ZERO, image.get_size())
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			image.set_pixel(x, y, act.call(image.get_pixel(x, y)))


## Changes the colours of the selection or of everything: a step around the colour circle, how strong, how bright.
func adjust(hue: float, strong: float, bright: float) -> void:
	if image == null:
		return
	_drop()
	var before: Image = image.duplicate()
	_each_pixel(func(colour: Color) -> Color: return Color.from_hsv(fposmod(colour.h + hue, 1.0), minf(1.0, colour.s * strong), minf(1.0, colour.v * bright), colour.a))
	_keep_step(before)
	_show()
	_show_tile()


func flip() -> void:
	if image == null:
		return
	_drop()
	var before: Image = image.duplicate()
	var box := _selection if _selection.has_area() else Rect2i(Vector2i.ZERO, image.get_size())
	var some := image.get_region(box)
	some.flip_x()
	image.blit_rect(some, Rect2i(Vector2i.ZERO, box.size), box.position)
	_keep_step(before)
	_show()
	_show_tile()


# --- selecting and moving ---

func _press_selection(pixel: Vector2i) -> void:
	if _floating:
		if not Rect2i(_floating_at, _floating.get_size()).has_point(pixel):
			_drop()
			_selection = Rect2i()
	elif _selection.has_point(pixel):
		# The pixels come off the picture and move with the mouse.
		_floating = image.get_region(_selection)
		_floating_at = _selection.position
		image.fill_rect(_selection, CLEAR)
		_keep_step(_before)
	else:
		_selection = Rect2i()


# Moving pixels go into the picture where they are.
func _drop() -> void:
	if _floating == null:
		return
	var before: Image = image.duplicate()
	image.blend_rect(_floating, Rect2i(Vector2i.ZERO, _floating.get_size()), _floating_at)
	_selection = Rect2i(_floating_at, _floating.get_size()).intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	_floating = null
	_keep_step(before)
	_show()
	_show_tile()


# --- undo ---

# Only the part of the picture that changed is kept.
func _keep_step(before: Image) -> void:
	var box := _changed_box(before, image)
	if not box.has_area():
		return
	history.create_action("Draw")
	history.add_do_method(_put_back.bind(image.get_region(box), box.position))
	history.add_undo_method(_put_back.bind(before.get_region(box), box.position))
	history.commit_action(false)


static func _changed_box(a: Image, b: Image) -> Rect2i:
	var data_a := a.get_data()
	var data_b := b.get_data()
	if data_a == data_b:
		return Rect2i()
	var wide := a.get_width() * 4
	var low := Vector2i(a.get_size())
	var high := Vector2i(-1, -1)
	for y in a.get_height():
		var row_a := data_a.slice(y * wide, (y + 1) * wide)
		var row_b := data_b.slice(y * wide, (y + 1) * wide)
		if row_a == row_b:
			continue
		low.y = mini(low.y, y)
		high.y = y
		var left := 0
		while left < low.x * 4 and row_a[left] == row_b[left]:
			left += 1
		var right := wide - 1
		while right > high.x * 4 + 3 and row_a[right] == row_b[right]:
			right -= 1
		@warning_ignore("integer_division")
		low.x = mini(low.x, left / 4)
		@warning_ignore("integer_division")
		high.x = maxi(high.x, right / 4)
	return Rect2i(low, high - low + Vector2i.ONE)


func _put_back(some: Image, at: Vector2i) -> void:
	_floating = null
	image.blit_rect(some, Rect2i(Vector2i.ZERO, some.get_size()), at)
	_show()
	_show_tile()


func undo() -> void:
	_drop()
	studio.say("Undone: one step." if history.undo() else "Nothing to undo.")


func redo() -> void:
	_drop()
	studio.say("Done again: one step." if history.redo() else "Nothing to do again.")


func on_key(key: InputEventKey) -> bool:
	if image == null:
		return false
	if key.ctrl_pressed:
		match key.keycode:
			KEY_C:
				if _floating or _selection.has_area():
					_copied = _floating.duplicate() if _floating else image.get_region(_selection)
					studio.say("Copied. Ctrl+V pastes it, also into another picture.")
			KEY_V:
				if _copied:
					_tool_buttons.select.button_pressed = true
					_drop()
					_floating = _copied.duplicate()
					_floating_at = _pixel(_canvas.size * 0.5) - _floating.get_size() / 2
					_canvas.queue_redraw()
			_: return false
		return true
	for one: String in TOOLS:
		if TOOLS[one][1] == key.keycode:
			_tool_buttons[one].button_pressed = true
			return true
	match key.keycode:
		KEY_F: fit()
		KEY_ESCAPE, KEY_ENTER:
			_drop()
			_selection = Rect2i()
			_canvas.queue_redraw()
		KEY_DELETE, KEY_BACKSPACE:
			var before: Image = image.duplicate()
			if _floating:
				_floating = null
			elif _selection.has_area():
				image.fill_rect(_selection, CLEAR)
				_keep_step(before)
			_show()
		_: return false
	return true


func on_model_changed() -> void:
	pass
