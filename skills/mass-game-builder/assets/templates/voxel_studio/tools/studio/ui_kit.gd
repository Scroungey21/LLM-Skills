# ui_kit.gd - Buttons, number fields, headings and questions, all in one look.
# WHAT:      small makers that every editor of the studio uses, and the theme.
# TALKS TO:  studio.gd sets the theme on the window. Nobody else makes controls in another way.
# EDIT HERE: the colours at the top.
extends RefCounted

const GROUND := Color("#1b1d24")
const PANEL := Color("#252833")
const FIELD := Color("#333746")
const HOVER := Color("#414760")
const ACCENT := Color("#ffb52e")
const TEXT := Color("#eceef5")
const QUIET := Color("#a3a9bb")
const WARNING := Color("#ff8a70")


static func _box(colour: Color, room := 6, edge := Color.TRANSPARENT) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = colour
	box.set_corner_radius_all(5)
	box.set_content_margin_all(room)
	box.content_margin_left = room + 4
	box.content_margin_right = room + 4
	if edge.a > 0.0:
		box.border_color = edge
		box.set_border_width_all(2)
	return box


static func theme(scale: float) -> Theme:
	var made: Theme = ThemeDB.get_default_theme().duplicate(true)
	var font := SystemFont.new()
	font.font_names = ["Segoe UI", "Noto Sans", "Arial"]
	made.default_font = font
	for type in made.get_font_type_list():
		for item in made.get_font_list(type):
			made.set_font(item, type, font)
	for type: String in ["Label", "Button", "OptionButton", "CheckBox", "LineEdit", "Tree", "ItemList", "TabContainer", "TabBar", "TooltipLabel", "PopupMenu", "SpinBox"]:
		made.set_font("font", type, font)
	made.default_font_size = 15
	made.default_base_scale = scale
	for type: String in ["Button", "OptionButton", "MenuButton", "CheckBox", "CheckButton"]:
		if not type.begins_with("Check"):
			made.set_stylebox("normal", type, _box(FIELD))
			made.set_stylebox("hover", type, _box(HOVER))
			made.set_stylebox("pressed", type, _box(ACCENT))
			made.set_stylebox("hover_pressed", type, _box(ACCENT.lightened(0.15)))
			made.set_stylebox("disabled", type, _box(PANEL.lightened(0.03)))
			made.set_color("font_pressed_color", type, Color("#201700"))
			made.set_color("font_hover_pressed_color", type, Color("#201700"))
			made.set_color("font_disabled_color", type, QUIET.darkened(0.35))
		made.set_stylebox("focus", type, _box(Color.TRANSPARENT, 6, ACCENT.darkened(0.15)))
		made.set_color("font_color", type, TEXT)
	for type: String in ["LineEdit", "TextEdit"]:
		made.set_stylebox("normal", type, _box(Color("#14161c"), 5))
		made.set_stylebox("focus", type, _box(Color.TRANSPARENT, 5, ACCENT.darkened(0.15)))
	made.set_stylebox("panel", "PanelContainer", _box(PANEL, 8))
	for type: String in ["Tree", "ItemList"]:
		made.set_stylebox("panel", type, _box(Color("#14161c"), 4))
		made.set_stylebox("focus", type, StyleBoxEmpty.new())
		for state: String in ["selected", "selected_focus"]:
			made.set_stylebox(state, type, _box(Color("#6a5120"), 2))
		made.set_color("font_selected_color", type, Color.WHITE)
	made.set_color("checkbox_unchecked_color", "CheckBox", QUIET)
	made.set_color("checkbox_checked_color", "CheckBox", ACCENT)
	made.set_color("font_color", "Label", TEXT)
	made.set_stylebox("panel", "TooltipPanel", _box(Color("#0d0e12"), 6, HOVER))
	made.set_color("font_color", "TooltipLabel", TEXT)
	return made


static func button(parent: Node, text: String, tip: String, action: Callable) -> Button:
	var made := Button.new()
	made.text = text
	made.tooltip_text = tip
	made.focus_mode = Control.FOCUS_NONE
	made.pressed.connect(action)
	parent.add_child(made)
	return made


## A button that stays down. With a `group`, only one of the group is down.
static func toggle(parent: Node, text: String, tip: String, action: Callable, group: ButtonGroup = null) -> Button:
	var made := Button.new()
	made.text = text
	made.tooltip_text = tip
	made.focus_mode = Control.FOCUS_NONE
	made.toggle_mode = true
	made.button_group = group
	made.toggled.connect(action)
	parent.add_child(made)
	return made


static func check(parent: Node, text: String, tip: String, is_on: bool, action: Callable) -> CheckBox:
	var made := CheckBox.new()
	made.text = text
	made.tooltip_text = tip
	made.button_pressed = is_on
	made.toggled.connect(action)
	parent.add_child(made)
	return made


static func heading(parent: Node, text: String) -> Label:
	var made := Label.new()
	made.text = text
	made.add_theme_color_override("font_color", ACCENT)
	parent.add_child(made)
	return made


static func note(parent: Node, text: String) -> Label:
	var made := Label.new()
	made.text = text
	made.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	made.custom_minimum_size.x = 80
	made.add_theme_color_override("font_color", QUIET)
	parent.add_child(made)
	return made


static func row(parent: Node, text := "", tip := "") -> HBoxContainer:
	var made := HBoxContainer.new()
	parent.add_child(made)
	if text:
		var label := Label.new()
		label.text = text
		label.tooltip_text = tip
		label.mouse_filter = Control.MOUSE_FILTER_PASS
		label.custom_minimum_size.x = 92
		made.add_child(label)
	return made


## A wrapping row, for many buttons.
static func flow(parent: Node) -> HFlowContainer:
	var made := HFlowContainer.new()
	parent.add_child(made)
	return made


## `changed` gets the new number, also while the arrows are held or the number is dragged.
static func number(parent: Node, value: float, step: float, tip: String, changed: Callable, low := -10000.0, high := 10000.0) -> SpinBox:
	var made := SpinBox.new()
	made.min_value = low
	made.max_value = high
	made.step = 0.001 if step < 0.1 else 0.01 if step < 1.0 else 0.1 if step < 5.0 else 1.0
	made.custom_arrow_step = step
	made.value = value
	made.tooltip_text = tip
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.get_line_edit().tooltip_text = tip
	made.value_changed.connect(changed)
	parent.add_child(made)
	return made


static func slider(parent: Node, value: float, low: float, high: float, tip: String, changed: Callable) -> HSlider:
	var made := HSlider.new()
	made.min_value = low
	made.max_value = high
	made.step = (high - low) / 200.0
	made.value = value
	made.tooltip_text = tip
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	made.value_changed.connect(changed)
	parent.add_child(made)
	return made


static func text(parent: Node, value: String, hint: String, changed: Callable) -> LineEdit:
	var made := LineEdit.new()
	made.text = value
	made.placeholder_text = hint
	made.tooltip_text = hint
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.text_changed.connect(changed)
	parent.add_child(made)
	return made


## `choices`: value -> text. `chosen` gets the value.
static func choice(parent: Node, choices: Dictionary, value: Variant, tip: String, chosen: Callable) -> OptionButton:
	var made := OptionButton.new()
	made.tooltip_text = tip
	made.focus_mode = Control.FOCUS_NONE
	made.fit_to_longest_item = false
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.clip_text = true
	for key: Variant in choices:
		made.add_item(str(choices[key]))
		made.set_item_metadata(made.item_count - 1, key)
		if key == value:
			made.select(made.item_count - 1)
	made.item_selected.connect(func(index: int) -> void: chosen.call(made.get_item_metadata(index)))
	parent.add_child(made)
	return made


static func colour(parent: Node, value: Color, tip: String, changed: Callable, has_alpha := false) -> ColorPickerButton:
	var made := ColorPickerButton.new()
	made.color = value
	made.edit_alpha = has_alpha
	made.tooltip_text = tip
	made.custom_minimum_size = Vector2(56, 30)
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.color_changed.connect(changed)
	made.picker_created.connect(func() -> void: _set_picker(made.get_picker()))
	parent.add_child(made)
	return made


static func picker(parent: Node, value: Color, changed: Callable, has_alpha := false) -> ColorPicker:
	var made := ColorPicker.new()
	made.color = value
	made.edit_alpha = has_alpha
	_set_picker(made)
	made.color_changed.connect(changed)
	parent.add_child(made)
	return made


static func _set_picker(made: ColorPicker) -> void:
	made.can_add_swatches = true
	made.presets_visible = true
	made.color_modes_visible = true
	made.deferred_mode = false
	for button_: Node in made.find_children("*", "Button", true, false):
		button_.add_theme_color_override("font_pressed_color", ACCENT)
		button_.add_theme_color_override("font_hover_pressed_color", ACCENT)


static func panel(parent: Node, wide := 0) -> VBoxContainer:
	var frame := PanelContainer.new()
	frame.custom_minimum_size.x = wide
	parent.add_child(frame)
	var made := VBoxContainer.new()
	frame.add_child(made)
	return made


## A panel whose inside can be longer than the window.
static func long_panel(parent: Node, wide: int) -> VBoxContainer:
	var outer := panel(parent, wide)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	outer.add_child(scroll)
	var room := MarginContainer.new()
	room.add_theme_constant_override("margin_right", 10)
	room.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(room)
	var made := VBoxContainer.new()
	room.add_child(made)
	return made


## Asks, and waits for the answer: the text of the button that was pressed, or "" for the cross.
static func ask(host: Node, title: String, text_of: String, answers: Array[String], inside: Control = null) -> String:
	var window := AcceptDialog.new()
	window.title = title
	window.dialog_text = text_of if inside == null else ""
	window.dialog_autowrap = true
	window.ok_button_text = answers[0]
	window.min_size = Vector2i(480, 0)
	if inside:
		var body := VBoxContainer.new()
		note(body, text_of).custom_minimum_size.x = 460
		body.add_child(inside)
		window.add_child(body)
	var answer := [""]
	var is_open := [true]
	for index in range(1, answers.size()):
		window.add_button(answers[index], true, answers[index])
	window.confirmed.connect(func() -> void:
		answer[0] = answers[0]
		is_open[0] = false)
	window.custom_action.connect(func(name: StringName) -> void:
		answer[0] = String(name)
		is_open[0] = false)
	window.canceled.connect(func() -> void: is_open[0] = false)
	host.add_child(window)
	window.popup_centered()
	while is_open[0]:
		await host.get_tree().process_frame
	window.hide()
	window.queue_free()
	return answer[0]


## Asks for a name or any other line of text. "" if the person went back.
static func ask_text(host: Node, title: String, text_of: String, value: String) -> String:
	var field := LineEdit.new()
	field.text = value
	field.select_all_on_focus = true
	field.ready.connect(field.grab_focus.call_deferred)
	var typed := [value]
	field.text_changed.connect(func(now: String) -> void: typed[0] = now)
	return typed[0].strip_edges() if await ask(host, title, text_of, ["OK", "Cancel"], field) == "OK" else ""
