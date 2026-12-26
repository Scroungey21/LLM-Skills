# thumbs.gd - Small pictures of the models and flat pictures, for the lists.
# WHAT:      want() asks for one. It comes at once if it was made before, else within the next frames by the signal `made`.
#            They are kept in the temp folder and made again when the file changes.
# TALKS TO:  scene_stage.gd shows the model. The lists of the editors ask.
# EDIT HERE: SIDE: their size in pixels.
extends Node

signal made(path: String, picture: Texture2D)

const Files := preload("files.gd")
const Stage := preload("scene_stage.gd")
const SIDE := 96

var _known := {}
var _wanted := PackedStringArray()
var _is_busy := false
var _view := SubViewport.new()
var _stage := Stage.new()
var _camera := Camera3D.new()


func _ready() -> void:
	_view.size = Vector2i.ONE * SIDE
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_view)
	_view.add_child(_stage)
	_view.add_child(_camera)
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var around := WorldEnvironment.new()
	around.environment = Environment.new()
	around.environment.background_mode = Environment.BG_COLOR
	around.environment.background_color = Color(0, 0, 0, 0)
	around.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	around.environment.ambient_light_color = Color.WHITE
	around.environment.ambient_light_energy = 0.55
	_view.add_child(around)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, 30, 0)
	_view.add_child(sun)


static func _kept_at(path: String) -> String:
	return Files.temp("thumbs/%s_%d.png" % [path.get_basename().replace("/", "-"), FileAccess.get_modified_time(Files.path(path))])


func want(path: String) -> Texture2D:
	var kept := _kept_at(path)
	if _known.has(kept):
		return _known[kept]
	if FileAccess.file_exists(kept) and not path.ends_with(".png"):
		_known[kept] = ImageTexture.create_from_image(Image.load_from_file(kept))
		return _known[kept]
	if path not in _wanted:
		_wanted.append(path)
		if not _is_busy:
			_work.call_deferred()
	return null


func _work() -> void:
	if _is_busy:
		return
	_is_busy = true
	while _wanted:
		var path := _wanted[0]
		_wanted.remove_at(0)
		var image: Image
		if path.ends_with(".png"):
			image = Image.load_from_file(Files.path(path))
			if image == null:
				continue
			image.convert(Image.FORMAT_RGBA8)
			var share := float(SIDE) / maxi(image.get_width(), image.get_height())
			image.resize(maxi(1, roundi(image.get_width() * share)), maxi(1, roundi(image.get_height() * share)), Image.INTERPOLATE_NEAREST if share > 1.0 else Image.INTERPOLATE_TRILINEAR)
			await get_tree().process_frame
		else:
			image = await _picture_of(path)
			image.save_png(_kept_at(path))
		_known[_kept_at(path)] = ImageTexture.create_from_image(image)
		made.emit(path, _known[_kept_at(path)])
	_is_busy = false


func _picture_of(path: String) -> Image:
	var model := path.get_file().get_basename()
	_stage.forget_models()
	_stage.show_scene({objects = [{id = "it", type = "model", model = model, place = [0, 0, 0], turn = [0, 0, 0], size = 1.0}]})
	var box := _stage.box_of("it")
	_camera.basis = Basis.from_euler(Vector3(-0.42, 0.6, 0.0))
	_camera.position = box.get_center() + _camera.basis.z * (box.size.length() + 5.0)
	_camera.size = maxf(0.2, box.size.length() * 0.9)
	_camera.far = box.size.length() * 3.0 + 20.0
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return _view.get_texture().get_image()
