extends Node2D
# MONSTER MAP-PILOT-05 探针 H（独立工程，不涉及主游戏代码）。
# 标签 mask（探针 G 产物）驱动多标签渲染：1 草地 / 2 麦田 / 3 裸土占位色。
# 仅验证程序化 mask → 渲染层通路；硬标签边界，过渡带按 P4 契约后置。
# 色彩空间、无缝化、素材验收仍不在本探针范围。

const ROOT := "D:/kudi-godot/map-pilot05-partition-render-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [1.0, 0.5]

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
	rect.position = Vector2(-512, -288)
	rect.size = Vector2(1024, 576)
	mat = ShaderMaterial.new()
	mat.shader = load("res://partition.gdshader")
	rect.material = mat
	add_child(rect)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	var mask := Image.load_from_file(ROOT + "/textures/mask.png")
	var grass := Image.load_from_file(ROOT + "/textures/grass.png")
	var wheat := Image.load_from_file(ROOT + "/textures/wheat.png")
	if mask == null or mask.is_empty() or grass == null or grass.is_empty() or wheat == null or wheat.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return

	mat.set_shader_parameter("mask_tex", ImageTexture.create_from_image(mask))
	mat.set_shader_parameter("grass_tex", ImageTexture.create_from_image(grass))
	mat.set_shader_parameter("wheat_tex", ImageTexture.create_from_image(wheat))

	for z in ZOOMS:
		await _shot(z)

	print("[harness] done")
	get_tree().quit()

func _shot(zoom: float) -> void:
	cam.position = Vector2.ZERO
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "t2-h-partition-z%.4f.png" % zoom
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  zoom=%.4f" % [fname, img.get_width(), img.get_height(), zoom])
