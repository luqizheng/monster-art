extends Node2D
# 豆包方案验证：4096×2304 唯一低频底图 + 2048 无缝细节层（1 texel = 1 世界单位）
# 与 MAP-PILOT-04 的 G 对比：同相机、同面积、同材质参数。
# 用法：Godot --path .              → 正常版（detail-2048-seamless.png）
#       Godot --path . -- --muted   → 低饱和版（detail-2048-seamless-muted.png）

const OUT := "D:/kudi-godot/doubao-harness/shots"
const TEX := "D:/kudi-godot/doubao-harness/tex"
const BIG := 24576.0

var cam: Camera2D
var base_sprite: Sprite2D
var detail_sprite: Sprite2D
var out_dir := OUT
var tag := "D"
var detail_file := "detail-2048-seamless.png"

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--muted"):
		out_dir = OUT + "/muted"
		tag = "Dm"
		detail_file = "detail-2048-seamless-muted.png"
	DirAccess.make_dir_recursive_absolute(out_dir)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	var base_img := Image.load_from_file(TEX + "/base-4096x2304.png")
	base_img.generate_mipmaps()
	base_sprite = Sprite2D.new()
	base_sprite.centered = false
	base_sprite.texture = ImageTexture.create_from_image(base_img)
	base_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(base_sprite)

	var det_img := Image.load_from_file(TEX + "/" + detail_file)
	det_img.generate_mipmaps()
	detail_sprite = Sprite2D.new()
	detail_sprite.centered = false
	detail_sprite.region_enabled = true
	detail_sprite.region_rect = Rect2(0, 0, BIG, BIG)
	detail_sprite.offset = Vector2(-BIG * 0.5, -BIG * 0.5)
	detail_sprite.texture = ImageTexture.create_from_image(det_img)
	detail_sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	detail_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	detail_sprite.modulate = Color(1, 1, 1, 0.55)
	add_child(detail_sprite)

	print("[harness] adapter=%s base=%dx%d detail=%s %dx%d" % [
		RenderingServer.get_video_adapter_name(),
		base_img.get_width(), base_img.get_height(),
		detail_file, det_img.get_width(), det_img.get_height()])

	var center := Vector2(2048, 1152)
	for z in [0.3125, 0.625, 1.0, 2.0, 4.0]:
		await _shot(center, z, "z%.4f.png" % z, 1280, 720)

	await _resize(1152, 1152)
	# 细节层四角接缝（2048 平铺格律，交界在 2048 的整数倍）
	detail_only_mode(true)
	await _shot(Vector2(3072, 3072), 0.1875, "tile3x3-detail.png", 1152, 1152)
	await _shot(Vector2(2048, 2048), 1.0, "junction-1to1.png", 1152, 1152)
	await _shot(Vector2(1024, 1024), 0.5625, "tile2x2-detail.png", 1152, 1152)
	await _resize(1280, 720)

	print("[harness] done")
	get_tree().quit()

func detail_only_mode(on: bool) -> void:
	base_sprite.visible = not on
	detail_sprite.modulate = Color(1, 1, 1, 1) if on else Color(1, 1, 1, 0.55)

func _resize(w: int, h: int) -> void:
	DisplayServer.window_set_size(Vector2i(w, h))
	await get_tree().process_frame
	await get_tree().process_frame

func _shot(center: Vector2, zoom: float, fname: String, w: int, h: int) -> void:
	cam.position = center
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out_dir + "/" + tag + "-" + fname)
	print("[shot] %s %dx%d zoom=%.4f center=(%d,%d)" % [tag + "-" + fname, img.get_width(), img.get_height(), zoom, center.x, center.y])
