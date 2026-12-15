extends Node2D
# R2 验证：4096×2304 唯一低频底图 + 2048 带通细节层（密度 1） + 同图 1/4 缩放的细密层（密度 4，专供 2×/4× 放大）
const OUT := "D:/kudi-godot/doubao-harness/shots-r2"
const TEX := "D:/kudi-godot/doubao-harness/tex"
const BIG := 24576.0

var cam: Camera2D
var s_base: Sprite2D
var s_mid: Sprite2D
var s_fine: Sprite2D

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	cam = Camera2D.new(); cam.enabled = true; add_child(cam); cam.make_current()

	var bi := Image.load_from_file(TEX + "/r2-base-4096x2304.png")
	bi.generate_mipmaps()
	s_base = Sprite2D.new(); s_base.centered = false
	s_base.texture = ImageTexture.create_from_image(bi)
	s_base.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(s_base)

	var di := Image.load_from_file(TEX + "/r2-detail-2048.png")
	di.generate_mipmaps()
	var dtex := ImageTexture.create_from_image(di)

	s_mid = Sprite2D.new()
	s_mid.centered = false; s_mid.region_enabled = true
	s_mid.region_rect = Rect2(0, 0, BIG, BIG)
	s_mid.texture = dtex
	s_mid.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	s_mid.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	s_mid.modulate = Color(1, 1, 1, 0.85)
	add_child(s_mid)

	s_fine = Sprite2D.new()
	s_fine.centered = false; s_fine.region_enabled = true
	s_fine.region_rect = Rect2(0, 0, BIG, BIG)
	s_fine.texture = dtex
	s_fine.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	s_fine.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	s_fine.scale = Vector2(0.25, 0.25)
	s_fine.modulate = Color(1, 1, 1, 0.40)
	add_child(s_fine)

	print("[r2] adapter=%s base=%dx%d detail=%dx%d" % [RenderingServer.get_video_adapter_name(),
		bi.get_width(), bi.get_height(), di.get_width(), di.get_height()])

	var c := Vector2(2048, 1152)
	for z in [0.3125, 0.625, 1.0, 2.0, 4.0]:
		await _shot(c, z, "R2-z%.4f.png" % z, 1280, 720)

	await _resize(1152, 1152)
	mid_only()
	await _shot(Vector2(2048, 2048), 1.0, "R2-junction-1to1.png", 1152, 1152)
	await _shot(Vector2(1024, 1024), 0.1875, "R2-tile3x3-mid.png", 1152, 1152)
	await _resize(1280, 720)

	print("[r2] done")
	get_tree().quit()

func mid_only() -> void:
	s_base.visible = false
	s_fine.visible = false
	s_mid.modulate = Color(1, 1, 1, 1)

func _resize(w: int, h: int) -> void:
	DisplayServer.window_set_size(Vector2i(w, h))
	await get_tree().process_frame
	await get_tree().process_frame

func _shot(center: Vector2, zoom: float, fname: String, w: int, h: int) -> void:
	cam.position = center
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT + "/" + fname)
	print("[shot] %s zoom=%.4f" % [fname, zoom])



