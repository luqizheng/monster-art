extends Node2D
# MONSTER MAP-PILOT-05 M3 harness（独立工程，不涉及主游戏代码）。
# 裸岩地表材质：单 Shader detail-on-base（底图 2048×1152 低频 → 世界 4096×2304；细节 1024² @ tile 2048 世界 px）。
# 三档缩放 0.5 / 1.0 / 2.0；采集 draw call / 纹理显存 / 帧时间。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-m3-rock-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.5, 1.0, 2.0]
const PERF_FRAMES := 30

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	rect = ColorRect.new()
	rect.position = Vector2(-2048, -1152)
	rect.size = Vector2(4096, 2304)
	mat = ShaderMaterial.new()
	mat.shader = load("res://m3.gdshader")
	rect.material = mat
	add_child(rect)

	var img_base := Image.load_from_file(ROOT + "/textures/base_rock.png")
	var img_detail := Image.load_from_file(ROOT + "/textures/detail_rock_1024.png")
	if img_base == null or img_base.is_empty() or img_detail == null or img_detail.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return
	if img_base.get_format() != Image.FORMAT_RGB8:
		img_base.convert(Image.FORMAT_RGB8)
	if img_detail.get_format() != Image.FORMAT_RGB8:
		img_detail.convert(Image.FORMAT_RGB8)
	var mean_a := _mean_luma(img_base)
	mat.set_shader_parameter("mean_a", mean_a)
	mat.set_shader_parameter("base_a", ImageTexture.create_from_image(img_base))
	mat.set_shader_parameter("detail_a", ImageTexture.create_from_image(img_detail))
	mat.set_shader_parameter("tile_a", Vector2(2048.0, 2048.0))

	print("[harness] engine=%s renderer=%s mean_a=%.4f" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name(), mean_a])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	for z in ZOOMS:
		await _shot("rock-z%.4f" % z, z)

	get_tree().quit()

func _mean_luma(img: Image) -> float:
	var b: PackedByteArray = img.get_data()
	var n: int = img.get_width() * img.get_height()
	var s: float = 0.0
	for i in range(0, n, 7):
		var p: int = i * 3
		s += b[p] * 0.299 + b[p + 1] * 0.587 + b[p + 2] * 0.114
	return s / float((n + 6) / 7) / 255.0

func _shot(key: String, zoom: float) -> void:
	cam.position = Vector2.ZERO
	cam.zoom = Vector2(zoom, zoom)
	var t0: int = Time.get_ticks_msec()
	var draw_calls: int = 0
	var tex_mem: int = 0
	for i in PERF_FRAMES:
		await get_tree().process_frame
		draw_calls = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		tex_mem = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
	var t1: int = Time.get_ticks_msec()
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "m3-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])