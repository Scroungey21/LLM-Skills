# composer.gd - From a rendered scene to a finished picture in its exact size.
# WHAT:      sets composer.gdshader from the scene file. The preview puts the shader on the screen, finish() puts it into a file.
# TALKS TO:  scene_editor.gd and studio.gd (--render) call it. scene_stage.gd wrote what Blender rendered.
# EDIT HERE: ROOM: free space around the title for its shadow. ICON_SIZES: the sizes inside an .ico file.
extends RefCounted

const Files := preload("files.gd")
const SHADER := preload("composer.gdshader")
const ROOM := 0.3
const ICON_SIZES: Array[int] = [16, 24, 32, 48, 64, 128, 256]

static var _pictures := {}


static func new_look() -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = SHADER
	return look


## `scene_picture`: the preview's or the render's texture. `shown_wide`: how many pixels wide the picture is on the screen.
static func set_look(look: ShaderMaterial, scene: Dictionary, scene_picture: Texture2D, is_finished: bool, shown_wide: int) -> void:
	var back: Dictionary = scene.background
	var kinds: Array[String] = ["colour", "image", "clear"]
	var values := {scene = scene_picture, size = Vector2(scene.size[0], scene.size[1]), has_small_versions = is_finished, back_kind = kinds.find(back.kind),
			back_colour = Color(back.get("colour", "#000000")), veil_colour = Color(scene.post.veil_colour)}
	for key: String in ["glow", "edges", "blur", "veil"]:
		values[key] = float(scene.post[key])
	if back.kind == "image":
		var picture := _picture(Files.path(back.get("image", "")), 0)
		if picture:
			# The picture covers everything and keeps its shape.
			var shape: Vector2 = picture.get_size() / values.size
			values.back_picture = picture
			values.back_share = Vector2.ONE * minf(shape.x, shape.y) / shape
		else:
			values.back_kind = 0
	var title: Texture2D = null
	if scene.get("title"):
		title = _picture(title_path(scene.title.picture), roundi(shown_wide * scene.title.width))
	values.has_title = title != null
	if title:
		values.title = title
		values.title_box = title_box(scene, title.get_size())
		values.dark = float(scene.title.dark)
		values.thick = scene.title.width * 0.0035
	for key: String in values:
		var value: Variant = values[key]
		look.set_shader_parameter(key, Vector4(value.position.x, value.position.y, value.size.x, value.size.y) if value is Rect2 else value)


static func title_path(name: String) -> String:
	return Files.path(Files.config.title_folder).path_join(name + ".png")


## Where the title is, in shares of the picture: with the room for its shadow, or only the letters. `shape`: size of the title's texture.
static func title_box(scene: Dictionary, shape: Vector2, has_room := true) -> Rect2:
	var wide: float = scene.title.width * (1.0 + 2.0 * ROOM)
	var box := Vector2(wide, wide * shape.y / shape.x)
	if not has_room:
		box -= Vector2.ONE * 2.0 * ROOM * float(scene.title.width)
	box.y *= float(scene.size[0]) / float(scene.size[1])
	return Rect2(Vector2(scene.title.at[0], scene.title.at[1]) - box * 0.5, box)


static func title_shape(scene: Dictionary) -> Vector2:
	var title := _picture(title_path(scene.title.picture), 1000)
	return title.get_size() if title else Vector2(1.6, 1.3)


## Call this when a title was rendered again.
static func forget_pictures() -> void:
	_pictures.clear()


# `wide`: cut to what is drawn, made this wide, with room around it. 0: the picture as it is.
static func _picture(path: String, wide: int) -> Texture2D:
	var key := path + str(wide)
	if not _pictures.has(key):
		_pictures[key] = null
		if FileAccess.file_exists(path):
			var image := Image.load_from_file(path)
			image.convert(Image.FORMAT_RGBA8)
			if wide:
				image.premultiply_alpha()
				image = image.get_region(image.get_used_rect())
				image.resize(wide, roundi(float(wide) * image.get_height() / image.get_width()), Image.INTERPOLATE_LANCZOS)
				var room := roundi(wide * ROOM)
				var whole := Image.create_empty(wide + room * 2, image.get_height() + room * 2, false, Image.FORMAT_RGBA8)
				whole.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i.ONE * room)
				image = whole
			image.generate_mipmaps()
			_pictures[key] = ImageTexture.create_from_image(image)
	return _pictures[key]


## The finished picture from what Blender rendered. `host` is any node in the tree.
static func finish(scene: Dictionary, render_path: String, host: Node) -> Image:
	var size := Vector2i(scene.size[0], scene.size[1])
	var render := Image.load_from_file(render_path)
	render.convert(Image.FORMAT_RGBA8)
	render.premultiply_alpha()
	if render.get_size() != size:
		render.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
	render.generate_mipmaps()
	var view := SubViewport.new()
	view.size = size
	view.disable_3d = true
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var sheet := ColorRect.new()
	sheet.size = size
	sheet.material = new_look()
	set_look(sheet.material, scene, ImageTexture.create_from_image(render), true, size.x)
	view.add_child(sheet)
	host.add_child(view)
	for frame in 2:
		await host.get_tree().process_frame
	# Drawn at once: a small or covered window would never draw by itself.
	RenderingServer.force_draw(false)
	var picture := view.get_texture().get_image()
	view.queue_free()
	picture.convert(Image.FORMAT_RGBA8 if scene.background.kind == "clear" else Image.FORMAT_RGB8)
	return picture


## An .ico file: the same picture in all sizes that Windows asks for.
static func save_icon(picture: Image, path: String) -> Error:
	var sheets: Array[PackedByteArray] = []
	for side in ICON_SIZES:
		var small: Image = picture.duplicate()
		small.convert(Image.FORMAT_RGBA8)
		small.resize(side, side, Image.INTERPOLATE_LANCZOS)
		sheets.append(small.save_png_to_buffer())
	var file := FileAccess.open(path, FileAccess.WRITE)
	if not file:
		return FileAccess.get_open_error()
	for number: int in [0, 1, sheets.size()]:
		file.store_16(number)
	var from := 6 + 16 * sheets.size()
	for index in sheets.size():
		for number: int in [ICON_SIZES[index] % 256, ICON_SIZES[index] % 256, 0, 0]:
			file.store_8(number)
		file.store_16(1)
		file.store_16(32)
		file.store_32(sheets[index].size())
		file.store_32(from)
		from += sheets[index].size()
	for sheet in sheets:
		file.store_buffer(sheet)
	return OK
