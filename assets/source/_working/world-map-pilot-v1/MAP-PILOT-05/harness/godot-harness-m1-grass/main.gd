extends Node2D
# MONSTER MAP-PILOT-05 M1 草地候选 harness（独立工程，不涉及主游戏代码）。
# 单 Shader：底图 Sprite2D（低频 2048×1152 映射到 4096×2304 世界）+ 平铺细节（512 CC0 手绘草）。
# 模式：mix085 / mix060（探针 O 基线 mix）/ detail_on_base（低频亮度调制细节）。
# 三档缩放；采集 Draw Call/显存/帧时间。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-m1-grass-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.5, 1.0, 2.0]
const PASSES := {
	"mix085": [0.0, 0.85],
	"mix060": [0.0, 0.60],
	"detail-on-base": [1.0, 0.0],
}
const PERF_FRAMES := 30
const MID_TILE := 1024.0

var cam: Camera2D
var base: Sprite2D
var rect: ColorRect
var mat: ShaderMaterial
var perf: Dictionary = {}

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	base = Sprite2D.new()
	base.centered = false
	# base.png 为 2048×1152，映射到世界 4096×2304（2×）
	base.scale = Vector2(2, 2)
	base.offset = Vector2(-1024, -576)
	base.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(base)

	rect = ColorRect.new()
	rect.position = Vector2(-2048, -1152)
	rect.size = Vector2(4096, 2304)
	mat = ShaderMaterial.new()
	mat.shader = load("res://m1.gdshader")
	rect.material = mat
	add_child(rect)

	var base_img := Image.load_from_file(ROOT + "/textures/base.png")
	var detail_img := Image.load_from_file(ROOT + "/textures/detail.png")
	if base_img == null or base_img.is_empty() or detail_img == null or detail_img.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return
	base.texture = ImageTexture.create_from_image(base_img)
	mat.set_shader_parameter("detail_tex", ImageTexture.create_from_image(detail_img))
	mat.set_shader_parameter("mid_tile", Vector2(MID_TILE, MID_TILE))

	# 底图亮度均值（控制台 luma 口径 0.299/0.587/0.114），供 detail_on_base 归一
	if base_img.get_format() != Image.FORMAT_RGB8:
		base_img.convert(Image.FORMAT_RGB8)
	var b = base_img.get_data()
	var sum_l := 0.0
	var n := base_img.get_width() * base_img.get_height()
	for i in range(0, n, 7):
		var px := i * 3
		sum_l += b[px] * 0.299 + b[px + 1] * 0.587 + b[px + 2] * 0.114
	var base_mean := sum_l / float((n + 6) / 7) / 255.0
	print("[harness] base_mean=%.4f base_fmt=%d" % [base_mean, base_img.get_format()])
	mat.set_shader_parameter("base_mean", base_mean)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	for pass_label in PASSES:
		await _pass(pass_label, PASSES[pass_label][0], PASSES[pass_label][1])

	print("[perf] " + JSON.stringify(perf))
	print("[harness] done")
	get_tree().quit()

func _pass(label: String, mode: float, mid_strength: float) -> void:
	mat.set_shader_parameter("mode", mode)
	mat.set_shader_parameter("mid_strength", mid_strength)
	perf[label] = {}
	for z in ZOOMS:
		await _shot(label, z)

func _shot(label: String, zoom: float) -> void:
	cam.position = Vector2.ZERO
	cam.zoom = Vector2(zoom, zoom)
	var t0 := Time.get_ticks_msec()
	var draw_calls := 0
	var tex_mem := 0
	for i in PERF_FRAMES:
		await get_tree().process_frame
		draw_calls = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		tex_mem = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
	var t1 := Time.get_ticks_msec()
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "m1-%s-z%.4f.png" % [label, zoom]
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	perf[label][str(zoom)] = {
		"draw_calls": draw_calls,
		"texture_mem_bytes": tex_mem,
		"avg_frame_ms": avg_ms,
	}
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])