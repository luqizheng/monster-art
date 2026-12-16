extends Node2D
# MONSTER MAP-PILOT-05 M7 harness（独立工程，不涉及主游戏代码）。
# 三地形拼接预览：草地 / 裸土 / 裸岩 各自 detail-on-base，按 one-hot mask（R=草 G=土 B=岩）归一加权，单 Shader 单 pass。
# 比例基线（2026-12-16 用户确认）：1024×576 视口 zoom 1.0 = 游戏 max zoom-in 等价视角；
#   zoom 0.5 = 拉远 2×（≈ demo 图 1942 取景的半分辨率版）；zoom 0.25 = 整张世界地图 4096×2304 适配视口。
# 素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-stitch-harness"
const OUT_DIR := ROOT + "/shots"
const PERF_FRAMES := 30

const SHOTS := [
	{"key": "map-fit", "zoom": 0.25, "center": Vector2(0.0, 0.0)},
	{"key": "out-2x", "zoom": 0.5, "center": Vector2(0.0, 0.0)},
	{"key": "maxzoom-grass", "zoom": 1.0, "center": Vector2(-72.0, 21.0)},
	{"key": "maxzoom-soil", "zoom": 1.0, "center": Vector2(-371.0, 349.0)},
	{"key": "maxzoom-rock", "zoom": 1.0, "center": Vector2(495.0, -244.0)},
	{"key": "maxzoom-soil-boundary", "zoom": 1.0, "center": Vector2(-122.0, 214.0)},
	{"key": "maxzoom-rock-boundary", "zoom": 1.0, "center": Vector2(1308.0, -106.0)},
]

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
	mat.shader = load("res://stitch.gdshader")
	rect.material = mat
	add_child(rect)

	for nm in ["base_grass", "base_soil", "base_rock"]:
		var img := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img == null or img.is_empty():
			push_error("load failed: " + nm)
			get_tree().quit()
			return
		if img.get_format() != Image.FORMAT_RGB8:
			img.convert(Image.FORMAT_RGB8)
		mat.set_shader_parameter(nm, ImageTexture.create_from_image(img))
		mat.set_shader_parameter("mean_" + nm.trim_prefix("base_"), _mean_luma(img))
	for nm in ["detail_grass", "detail_soil", "detail_rock", "mask_onehot"]:
		var img2 := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img2 == null or img2.is_empty():
			push_error("load failed: " + nm)
			get_tree().quit()
			return
		if img2.get_format() != Image.FORMAT_RGB8:
			img2.convert(Image.FORMAT_RGB8)
		mat.set_shader_parameter(nm if nm != "mask_onehot" else "mask_tex", ImageTexture.create_from_image(img2))
	mat.set_shader_parameter("tile", Vector2(2048.0, 2048.0))

	print("[harness] engine=%s renderer=%s means g=%.4f s=%.4f r=%.4f" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name(),
		float(mat.get_shader_parameter("mean_grass")), float(mat.get_shader_parameter("mean_soil")),
		float(mat.get_shader_parameter("mean_rock"))])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	for s in SHOTS:
		await _shot(s["key"], s["zoom"], s["center"])
	get_tree().quit()

func _mean_luma(img: Image) -> float:
	var b: PackedByteArray = img.get_data()
	var n: int = img.get_width() * img.get_height()
	var s: float = 0.0
	for i in range(0, n, 7):
		var p: int = i * 3
		s += b[p] * 0.299 + b[p + 1] * 0.587 + b[p + 2] * 0.114
	return s / float((n + 6) / 7) / 255.0

func _shot(key: String, zoom: float, center: Vector2) -> void:
	cam.position = center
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
	var fname := "m7-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	print("[shot] %s  %dx%d  zoom=%.2f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])