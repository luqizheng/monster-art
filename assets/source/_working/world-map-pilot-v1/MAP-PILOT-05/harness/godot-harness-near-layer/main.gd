extends Node2D
# MONSTER MAP-PILOT-05 探针 M（独立工程，不涉及主游戏代码）。
# 修正近景层：细节层 2048 降采样到 512² 作近景源，周期 512。
# 对照 two-layer（近景隐藏）/ near-0.25 / near-0.40，四档缩放；
# 采集 Draw Call / 纹理显存 / 平均帧时间；真实 GPU 帧时间与显存仍须真机实测。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-near-layer-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.3125, 1.0, 2.0, 4.0]
const PASSES := {"two-layer": 0.0, "near-0.25": 0.25, "near-0.40": 0.40}
const PERF_FRAMES := 30

var cam: Camera2D
var base: Sprite2D
var mid_rect: ColorRect
var near_rect: ColorRect
var mid_mat: ShaderMaterial
var near_mat: ShaderMaterial
var perf: Dictionary = {}

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	base = Sprite2D.new()
	base.centered = false
	base.offset = Vector2(-2048, -1152)
	base.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(base)

	mid_rect = ColorRect.new()
	mid_rect.position = Vector2(-2048, -1152)
	mid_rect.size = Vector2(4096, 2304)
	mid_mat = ShaderMaterial.new()
	mid_mat.shader = load("res://mid.gdshader")
	mid_rect.material = mid_mat
	add_child(mid_rect)

	near_rect = ColorRect.new()
	near_rect.position = Vector2(-2048, -1152)
	near_rect.size = Vector2(4096, 2304)
	near_mat = ShaderMaterial.new()
	near_mat.shader = load("res://near.gdshader")
	near_rect.material = near_mat
	add_child(near_rect)

	var base_img := Image.load_from_file(ROOT + "/textures/base.png")
	var detail_img := Image.load_from_file(ROOT + "/textures/detail.png")
	var near_img := Image.load_from_file(ROOT + "/textures/near512.png")
	if base_img == null or base_img.is_empty() or detail_img == null or detail_img.is_empty() \
			or near_img == null or near_img.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return
	base.texture = ImageTexture.create_from_image(base_img)
	mid_mat.set_shader_parameter("detail_tex", ImageTexture.create_from_image(detail_img))
	near_mat.set_shader_parameter("near_tex", ImageTexture.create_from_image(near_img))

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
	near_mat.set_shader_parameter("strength", near_strength)
	near_rect.visible = near_strength > 0.0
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
	var fname := "m-%s-z%.4f.png" % [label, zoom]
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	perf[label][str(zoom)] = {
		"draw_calls": draw_calls,
		"texture_mem_bytes": tex_mem,
		"avg_frame_ms": avg_ms,
	}
	print("[shot] %s  %dx%d  zoom=%.4f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])
