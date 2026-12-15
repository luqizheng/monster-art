extends Node2D
# MONSTER MAP-PILOT-05 R2M 导入管线探针（独立工程，不涉及主游戏代码）。
# 三路对照同一 mix 合成：
#   direct  — Image.load_from_file 直载 PNG 字节，绕过导入器（探针 B 口径）
#   import  — res:// 默认导入（无损压缩，无 mipmap）
#   mip     — res:// 导入且 mipmaps/generate=true（若目录存在）
# 仅验证导入器/压缩/mipmap 行为；sRGB↔线性转换、性能帧时间仍不在本探针范围。

const OUT_DIR := "D:/kudi-godot/map-pilot05-r2m-import-harness/shots"
const ROOT := "D:/kudi-godot/map-pilot05-r2m-import-harness"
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

	# direct：直载
	var d_base := _direct_image("textures/base.png")
	var d_detail := _direct_image("textures/detail.png")
	if d_base and d_detail:
		await _pass("direct", ImageTexture.create_from_image(d_base), ImageTexture.create_from_image(d_detail))

	# import：默认导入
	var i_base: Texture2D = load("res://textures/base.png")
	var i_detail: Texture2D = load("res://textures/detail.png")
	if i_base and i_detail:
		print("[import] base=%dx%d detail=%dx%d" % [
			i_base.get_width(), i_base.get_height(),
			i_detail.get_width(), i_detail.get_height()])
		await _pass("import", i_base, i_detail)

	# mip：导入 + mipmap（目录不存在则跳过）
	var m_base: Texture2D = load("res://textures-mip/base.png")
	var m_detail: Texture2D = load("res://textures-mip/detail.png")
	if m_base and m_detail:
		print("[mip] base=%dx%d detail=%dx%d" % [
			m_base.get_width(), m_base.get_height(),
			m_detail.get_width(), m_detail.get_height()])
		await _pass("mip", m_base, m_detail)
	else:
		print("[mip] textures-mip 缺失，跳过")

	print("[harness] done")
	get_tree().quit()

func _direct_image(rel: String) -> Image:
	var img := Image.load_from_file(ROOT + "/" + rel)
	if img == null or img.is_empty():
		push_error("direct load failed: " + rel)
		return null
	return img

func _pass(label: String, base_tex: Texture2D, detail_tex: Texture2D) -> void:
	base.texture = base_tex
	mat.set_shader_parameter("detail_tex", detail_tex)
	print("[pass] %s" % label)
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
