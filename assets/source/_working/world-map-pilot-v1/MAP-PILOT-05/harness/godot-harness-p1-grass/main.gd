extends Node2D
# MONSTER MAP-PILOT-05 P1 草地修订 harness（独立工程，不涉及主游戏代码）。
# A/B：old = M1 v2 (1024 细节 @ tile 2048 + 旧低频底图)；p1 = P1 新细节 (2048² @ tile 2048，1 texel = 1 world px) + 新低频底图。
# 同一 shader 公式：col = detail(w/tile) * luma(base)/mean_a。
# 比例口径：1024×576 视口 zoom 1.0 = 游戏 max zoom-in 等价视角（1 world px = 1 screen px）。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-p1-grass-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.5, 1.0, 2.0]
const PERF_FRAMES := 30

const PASSES := [
	{"label": "old-m1v2-t2048", "base": "base_grass_old", "detail": "detail_grass_old", "tile": 2048.0},
	{"label": "p1-grass-t2048", "base": "base_grass_p1", "detail": "detail_grass_p1", "tile": 2048.0},
]

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial
var tex: Dictionary = {}
var perf: Dictionary = {}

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
	mat.shader = load("res://m1b.gdshader")
	rect.material = mat
	add_child(rect)

	var names := ["base_grass_old", "detail_grass_old", "base_grass_p1", "detail_grass_p1"]
	for nm in names:
		var img := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img == null or img.is_empty():
			push_error("texture load failed: " + nm)
			get_tree().quit()
			return
		if img.get_format() != Image.FORMAT_RGB8:
			img.convert(Image.FORMAT_RGB8)
		print("[tex] %s %dx%d" % [nm, img.get_width(), img.get_height()])
		tex[nm] = ImageTexture.create_from_image(img)
		if nm.begins_with("base_"):
			tex[nm + "_mean"] = _mean_luma(img)

	mat.set_shader_parameter("has_b", 0.0)
	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name()])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	for p in PASSES:
		mat.set_shader_parameter("base_a", tex[p["base"]])
		mat.set_shader_parameter("mean_a", float(tex[p["base"] + "_mean"]))
		mat.set_shader_parameter("detail_a", tex[p["detail"]])
		mat.set_shader_parameter("tile_a", Vector2(p["tile"], p["tile"]))
		for z in ZOOMS:
			await _shot("%s-z%.4f" % [p["label"], z], z, Vector2.ZERO)

	print("[perf] " + JSON.stringify(perf))
	print("[harness] done")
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
	var fname := "p1-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	perf[key] = {"draw_calls": draw_calls, "texture_mem_bytes": tex_mem, "avg_frame_ms": avg_ms}
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])