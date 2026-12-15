extends Node2D
# MONSTER MAP-PILOT-05 探针 I：纹理压缩模式对照（独立工程，不涉及主游戏代码）。
# 三路 Godot 导入（Godot 4.7 实际编码口径）：
#   lossless — compress/mode=0 无损（探针 C 基线）
#   lossy    — compress/mode=1 Lossy（vram_texture=false）
#   bptc     — compress/mode=2 VRAM 压缩，桌面端 s3tc_bptc（BC7/BPTC）
# 仅测压缩伪影与缓存体积；sRGB↔线性转换、帧时间/显存/Draw Call 仍不在本探针范围。
# 注：本机桌面端不产出 ETC2/ASTC，移动端编码不在本探针验证范围。

const ROOT := "D:/kudi-godot/map-pilot05-r2m-compress-harness"
const OUT_DIR := ROOT + "/shots"
const ZOOMS := [0.3125, 1.0, 4.0]

var cam: Camera2D
var base: Sprite2D
var detail_rect: ColorRect
var mat: ShaderMaterial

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

	detail_rect = ColorRect.new()
	detail_rect.position = Vector2(-2048, -1152)
	detail_rect.size = Vector2(4096, 2304)
	mat = ShaderMaterial.new()
	mat.shader = load("res://blend.gdshader")
	detail_rect.material = mat
	add_child(detail_rect)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for label in ["lossless", "lossy", "bptc"]:
		var b: Texture2D = load("res://textures-%s/base.png" % label)
		var d: Texture2D = load("res://textures-%s/detail.png" % label)
		if b == null or d == null:
			push_error("import load failed: " + label)
			continue
		print("[pass] %s base=%dx%d detail=%dx%d" % [
			label, b.get_width(), b.get_height(), d.get_width(), d.get_height()])
		await _pass(label, b, d)

	print("[harness] done")
	get_tree().quit()

func _pass(label: String, base_tex: Texture2D, detail_tex: Texture2D) -> void:
	base.texture = base_tex
	mat.set_shader_parameter("detail_tex", detail_tex)
	for z in ZOOMS:
		await _shot(label, z)

func _shot(label: String, zoom: float) -> void:
	cam.position = Vector2.ZERO
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "%s-z%.4f.png" % [label, zoom]
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  zoom=%.4f" % [fname, img.get_width(), img.get_height(), zoom])
