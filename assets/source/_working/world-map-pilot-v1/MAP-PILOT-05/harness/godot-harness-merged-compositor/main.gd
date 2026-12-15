extends Node2D
# MONSTER MAP-PILOT-05 探针 Q（独立工程，不涉及主游戏代码）。
# 单 Shader 闭环：one-hot mask 软混合草地/麦田/裸土占位 + 近景残差加法叠加。
# 对照 terrain-only / near-0.15 / near-0.30，三档缩放；采集 Draw Call/显存/帧时间。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-merged-compositor-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.5, 1.0, 2.0]
const PASSES := {"terrain-only": 0.0, "near-0.15": 0.15, "near-0.30": 0.30}
const PERF_FRAMES := 30

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial
var perf: Dictionary = {}

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	rect = ColorRect.new()
	rect.position = Vector2(-512, -288)
	rect.size = Vector2(1024, 576)
	mat = ShaderMaterial.new()
	mat.shader = load("res://merged.gdshader")
	rect.material = mat
	add_child(rect)

	var mask := Image.load_from_file(ROOT + "/textures/mask.png")
	var grass := Image.load_from_file(ROOT + "/textures/grass.png")
	var wheat := Image.load_from_file(ROOT + "/textures/wheat.png")
	var near := Image.load_from_file(ROOT + "/textures/near-residual.png")
	if mask == null or mask.is_empty() or grass == null or grass.is_empty() \
			or wheat == null or wheat.is_empty() or near == null or near.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return

	mat.set_shader_parameter("mask_tex", ImageTexture.create_from_image(mask))
	mat.set_shader_parameter("grass_tex", ImageTexture.create_from_image(grass))
	mat.set_shader_parameter("wheat_tex", ImageTexture.create_from_image(wheat))
	mat.set_shader_parameter("near_tex", ImageTexture.create_from_image(near))

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	for pass_label in PASSES:
		await _pass(pass_label, PASSES[pass_label])

	print("[perf] " + JSON.stringify(perf))
	print("[harness] done")
	get_tree().quit()

func _pass(label: String, near_strength: float) -> void:
	mat.set_shader_parameter("near_strength", near_strength)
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
	var fname := "q-%s-z%.4f.png" % [label, zoom]
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	perf[label][str(zoom)] = {
		"draw_calls": draw_calls,
		"texture_mem_bytes": tex_mem,
		"avg_frame_ms": avg_ms,
	}
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])
