extends Node2D
# MONSTER MAP-PILOT-05 探针 K（独立工程，不涉及主游戏代码）。
# 单张 R2M 草地细节层，四口径在 FP 后端直出，截图与离线原始 PNG 裁剪做 MAE 对照。
# 仅隔离色彩空间口径；不做色彩定版，素材仍为 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-colorspace-harness"
const OUT_DIR := ROOT + "/shots"
const MODES := [0, 1, 2, 3]
const MODE_NAMES := {0: "raw", 1: "gamma-roundtrip", 2: "srgb-roundtrip", 3: "linear-only"}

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
	rect.size = Vector2(2048, 2048)
	mat = ShaderMaterial.new()
	mat.shader = load("res://color.gdshader")
	rect.material = mat
	add_child(rect)

	var img := Image.load_from_file(ROOT + "/textures/detail.png")
	if img == null or img.is_empty():
		push_error("detail texture load failed")
		get_tree().quit()
		return
	mat.set_shader_parameter("tex", ImageTexture.create_from_image(img))

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for m in MODES:
		await _shot(m)

	print("[harness] done")
	get_tree().quit()

func _shot(mode: int) -> void:
	mat.set_shader_parameter("mode", mode)
	cam.position = Vector2.ZERO
	cam.zoom = Vector2.ONE
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "k-color-%s.png" % MODE_NAMES[mode]
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d" % [fname, img.get_width(), img.get_height()])
