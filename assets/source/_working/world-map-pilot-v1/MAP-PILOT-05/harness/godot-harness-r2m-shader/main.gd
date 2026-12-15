extends Node2D
# MONSTER MAP-PILOT-05 R2M 引擎内 Shader 混合验证 harness（独立工程，不涉及主游戏代码）。
# 底图：R2M 唯一低频 4096x2304；细节层：2048 平铺中景层。
# 在引擎内分别以 mix / overlay / multiply 合成，出中心缩放与接缝截图。
# 注意：本 harness 用 Image.load_from_file 直载，不经过 Godot 导入器；
# sRGB/压缩/mipmap 导入管线、真实显存帧时间仍属未验证项。

const OUT_DIR := "D:/kudi-godot/map-pilot05-r2m-shader-harness/shots"
const TEX_DIR := "D:/kudi-godot/map-pilot05-r2m-shader-harness/tex"
const BASE_TEX := "r2-base-4096x2304.png"
const DETAIL_TEX := "r2-detail-2048.png"

const MODES := [
	{"key": "mix", "mode": 0, "strength": 0.85},
	{"key": "overlay", "mode": 1, "strength": 0.85},
	{"key": "multiply", "mode": 2, "strength": 1.0},
]

var cam: Camera2D
var mat: ShaderMaterial

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	var base_img := Image.load_from_file(TEX_DIR + "/" + BASE_TEX)
	if base_img == null or base_img.is_empty():
		push_error("base load failed")
		get_tree().quit()
		return
	var base := Sprite2D.new()
	base.centered = false
	base.offset = Vector2(-2048, -1152)
	base.texture = ImageTexture.create_from_image(base_img)
	base.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(base)

	var detail_img := Image.load_from_file(TEX_DIR + "/" + DETAIL_TEX)
	if detail_img == null or detail_img.is_empty():
		push_error("detail load failed")
		get_tree().quit()
		return
	detail_img.generate_mipmaps()
	var detail_tex := ImageTexture.create_from_image(detail_img)

	var detail := ColorRect.new()
	detail.position = Vector2(-2048, -1152)
	detail.size = Vector2(4096, 2304)
	mat = ShaderMaterial.new()
	mat.shader = load("res://blend.gdshader")
	mat.set_shader_parameter("detail_tex", detail_tex)
	detail.material = mat
	add_child(detail)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for m in MODES:
		mat.set_shader_parameter("blend_mode", m["mode"])
		mat.set_shader_parameter("detail_strength", m["strength"])
		print("[mode] %s strength=%.2f" % [m["key"], m["strength"]])
		await _shot(Vector2.ZERO, 0.3125, "%s-z0.3125.png" % m["key"])
		await _shot(Vector2.ZERO, 0.5, "%s-z0.50.png" % m["key"])
		await _shot(Vector2.ZERO, 1.0, "%s-z1.00.png" % m["key"])
		await _shot(Vector2.ZERO, 2.0, "%s-z2.00.png" % m["key"])
		await _shot(Vector2.ZERO, 4.0, "%s-z4.00.png" % m["key"])
		# 细节层平铺边界在世界坐标 x=0（duv 整数），z2.0 放大检查接缝
		await _shot(Vector2.ZERO, 2.0, "%s-seam.png" % m["key"])

	print("[harness] done")
	get_tree().quit()

func _shot(center: Vector2, zoom: float, fname: String) -> void:
	cam.position = center
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  zoom=%.2f" % [fname, img.get_width(), img.get_height(), zoom])
