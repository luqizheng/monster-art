extends Node2D
# MONSTER MAP-PILOT-05 M1b harness（独立工程，不涉及主游戏代码）。
# 单 Shader 全闭环（不读 SCREEN_TEXTURE）：
#   P1 grass512-t1024   —— 旧基线：512 细节 @ tile 1024 世界 px
#   P2 grass1024-t1024  —— 1024 Lanczos 细节 @ tile 1024（zoom1 时 1 texel = 1 px）
#   P3 grass1024-t2048  —— 1024 Lanczos 细节 @ tile 2048（zoom1 时 1 texel = 2 px；= 离线预览周期）
#   P4 t1-transition    —— 草地(detail_on_base) ↔ 裸土(detail_on_base) 经烘焙 mask 混合
# 素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-m1b-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.5, 1.0, 2.0]
const PERF_FRAMES := 30

const PASSES := [
	{"label": "grass512-t1024", "has_b": 0.0, "detail_a": "detail_grass_512", "tile_a": 1024.0, "detail_b": "", "tile_b": 1024.0},
	{"label": "grass1024-t1024", "has_b": 0.0, "detail_a": "detail_grass_1024", "tile_a": 1024.0, "detail_b": "", "tile_b": 1024.0},
	{"label": "grass1024-t2048", "has_b": 0.0, "detail_a": "detail_grass_1024", "tile_a": 2048.0, "detail_b": "", "tile_b": 1024.0},
	{"label": "t1-transition", "has_b": 1.0, "detail_a": "detail_grass_1024", "tile_a": 2048.0, "detail_b": "detail_soil_1024", "tile_b": 2048.0},
]

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial
var tex: Dictionary = {}
var boundary_world_y: float = 0.0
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

	var names := ["base_grass", "base_soil", "detail_grass_512", "detail_grass_1024", "detail_soil_1024", "mask"]
	for nm in names:
		var img := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img == null or img.is_empty():
			push_error("texture load failed: " + nm)
			get_tree().quit()
			return
		if img.get_format() != Image.FORMAT_RGB8:
			img.convert(Image.FORMAT_RGB8)
		tex[nm] = ImageTexture.create_from_image(img)
		if nm == "base_grass":
			mat.set_shader_parameter("mean_a", _mean_luma(img))
		elif nm == "base_soil":
			mat.set_shader_parameter("mean_b", _mean_luma(img))
	mat.set_shader_parameter("base_a", tex["base_grass"])
	mat.set_shader_parameter("base_b", tex["base_soil"])
	mat.set_shader_parameter("detail_b", tex["detail_soil_1024"])
	mat.set_shader_parameter("mask_tex", tex["mask"])

	# 边界特写行：mask 中心列首次 >0.5 的底图行 → 世界 y
	var mb: PackedByteArray = tex["mask"].get_image().get_data()
	var mw: int = 2048
	for y in range(1152):
		if mb[(y * mw + 1024) * 3] > 127:
			boundary_world_y = (float(y) + 0.5) / 1152.0 * 2304.0 - 1152.0
			break

	print("[harness] engine=%s renderer=%s mean_a=%.4f mean_b=%.4f boundary_world_y=%.1f" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name(),
		float(mat.get_shader_parameter("mean_a")), float(mat.get_shader_parameter("mean_b")),
		boundary_world_y])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	for p in PASSES:
		mat.set_shader_parameter("has_b", p["has_b"])
		mat.set_shader_parameter("detail_a", tex[p["detail_a"]])
		mat.set_shader_parameter("tile_a", Vector2(p["tile_a"], p["tile_a"]))
		if p["has_b"] > 0.5:
			mat.set_shader_parameter("detail_b", tex[p["detail_b"]])
			mat.set_shader_parameter("tile_b", Vector2(p["tile_b"], p["tile_b"]))
		for z in ZOOMS:
			await _shot("%s-z%.4f" % [p["label"], z], z, Vector2.ZERO)
		if p["has_b"] > 0.5:
			await _shot("t1-boundary-z1.0000", 1.0, Vector2(0.0, boundary_world_y))
			await _shot("t1-boundary-z2.0000", 2.0, Vector2(0.0, boundary_world_y))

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
	var fname := "m1b-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	perf[key] = {"draw_calls": draw_calls, "texture_mem_bytes": tex_mem, "avg_frame_ms": avg_ms}
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])