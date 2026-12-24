# fit_words.gd - Words stay inside their box: a button or label whose words do not fit gets a smaller font.
# WHAT:      watches every button and label that enters the game and wraps its words. When the longest word is wider
#            than the box (inside its margins), or there are more lines than it may show, the font shrinks until they
#            fit, and it grows back when there is room again. Boxes that do not wrap are left alone.
# TALKS TO:  nobody, so that no screen has to ask for it. Set it up as an autoload, or add it under the root scene
#            before the screens are created (the bundled project checker allows three autoloads).
# EDIT HERE: SMALLEST. How far words stay from a frame's corners is the frame's content margin.
extends Node

const SMALLEST := 10
## The font size a box asked for, and the one it was last given here: both kept on the node.
const ASKED := &"asked_font_size"
const GIVEN := &"given_font_size"
const BREAKS := TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND


func _ready() -> void:
	get_tree().node_added.connect(_watch)


func _watch(node: Node) -> void:
	if (node is Button or node is Label) and not node.has_meta(GIVEN):
		node.set_meta(GIVEN, -1)
		# New words, a new size and new margins all draw the box again.
		node.draw.connect(_fit.bind(node))


func _fit(box: Control) -> void:
	var text: String = box.atr(box.text)
	if box.autowrap_mode == TextServer.AUTOWRAP_OFF or text.is_empty():
		return
	var now := box.get_theme_font_size(&"font_size")
	# A size that was not set here is what the screen wants.
	if now != box.get_meta(GIVEN):
		box.set_meta(ASKED, now)
	var width := box.size.x - box.get_theme_stylebox(&"normal").get_minimum_size().x
	if box is Button and box.icon:
		var icon_wide: int = box.get_theme_constant(&"icon_max_width")
		width -= (icon_wide if icon_wide > 0 else box.icon.get_width()) + box.get_theme_constant(&"h_separation")
	if width < 1.0:
		return
	var font := box.get_theme_font(&"font")
	var most_lines: int = box.max_lines_visible if box is Label else -1
	var size: int = box.get_meta(ASKED)
	while size > SMALLEST:
		var taken := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, width, size, -1, BREAKS)
		if taken.x <= width and (most_lines <= 0 or roundi(taken.y / font.get_height(size)) <= most_lines):
			break
		size -= 1
	box.set_meta(GIVEN, size)
	if size != now:
		box.add_theme_font_size_override.call_deferred(&"font_size", size)
