extends Node2D
# MONSTER MAP-PILOT-05 T2 过渡探针 F（独立工程，不涉及主游戏代码）。
# Forward Plus 引擎内 shader mask 混合：草地 / 麦田两张直载贴图，沿扰动边界
# 按带宽 smoothstep 过渡。带宽扫描 32 / 64 / 128px，缩放 1.0 / 2.0。
# 仅验证 mask 混合路线可渲染；色彩空间、无缝化、素材验收仍不在本探针范围。

const ROOT := "D:/kudi-godot/map-pilot05-t2-transition-harness"
const OUT_DIR := ROOT + "/shots"
const BANDS := [32.0, 64.0, 128.0]
const ZOOMS := [1.0, 2.0]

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
	rect.position = Vector2(-512, -512)
	rect.size = Vector2(1024, 1024)
	mat = ShaderMaterial.new()
	mat.shader = load("res://transition.gdshader")
	rect.material = mat
	add_child(rect)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	var grass := Image.load_from_file(ROOT + "/textures/grass.png")
	var wheat := Image.load_from_file(ROOT + "/textures/wheat.png")
	if grass == null or grass.is_empty() or wheat == null or wheat.is_empty():
		push_error("texture load failed")
		get_tree().quit()
		return

	mat.set_shader_parameter("grass_tex", ImageTexture.create_from_image(grass))
	mat.set_shader_parameter("wheat_tex", ImageTexture.create_from_image(wheat))

	for band in BANDS:
		await _pass(band)

	print("[harness] done")
	get_tree().quit()

func _pass(band: float) -> void:
	mat.set_shader_parameter("band_px", band)
	print("[pass] band=%.0fpx" % band)
	for z in ZOOMS:
		await _shot(band, z)

func _shot(band: float, zoom: float) -> void:
	cam.position = Vector2.ZERO
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "t2-f-band%.0f-z%.4f.png" % [band, zoom]
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  zoom=%.4f" % [fname, img.get_width(), img.get_height(), zoom])
