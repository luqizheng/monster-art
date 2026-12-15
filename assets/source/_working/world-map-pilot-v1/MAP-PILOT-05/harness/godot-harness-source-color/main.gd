extends Node2D
# MONSTER MAP-PILOT-05 探针 P（独立工程，不涉及主游戏代码）。
# 对照 sampler 是否声明 : source_color × Viewport.hdr_2d 开/关四组合，
# 隔离采样端 sRGB/线性转换对直出画面的影响。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-source-color-harness"
const OUT_DIR := ROOT + "/shots"

var cam: Camera2D
var rect: ColorRect
var mat_plain: ShaderMaterial
var mat_srgb: ShaderMaterial

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	rect = ColorRect.new()
	rect.position = Vector2(-512, -288)
	rect.size = Vector2(2048, 2048)
	add_child(rect)

	mat_plain = ShaderMaterial.new()
	mat_plain.shader = load("res://plain.gdshader")
	mat_srgb = ShaderMaterial.new()
	mat_srgb.shader = load("res://srgb.gdshader")

	var img := Image.load_from_file(ROOT + "/textures/detail.png")
	if img == null or img.is_empty():
		push_error("detail texture load failed")
		get_tree().quit()
		return
	var tex := ImageTexture.create_from_image(img)
	mat_plain.set_shader_parameter("tex", tex)
	mat_srgb.set_shader_parameter("tex", tex)

	print("[harness] engine=%s renderer=%s hdr_2d_default=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name(),
		get_viewport().use_hdr_2d])

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	await _shot("plain-off", false, mat_plain)
	await _shot("srgb-off", false, mat_srgb)
	await _shot("plain-on", true, mat_plain)
	await _shot("srgb-on", true, mat_srgb)

	print("[harness] done")
	get_tree().quit()

func _shot(label: String, hdr: bool, mat: ShaderMaterial) -> void:
	get_viewport().use_hdr_2d = hdr
	rect.material = mat
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "p-color-%s.png" % label
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  hdr_2d=%s" % [fname, img.get_width(), img.get_height(), hdr])
