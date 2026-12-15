extends Node2D
# MONSTER MAP-PILOT-05 候选稿游戏内验证 harness（独立工程，不涉及主游戏代码）。
# 背景为已通过平铺验证的 G 轮无缝草地；候选稿以单体 / 平铺两种方式叠加，
# 屏幕截图记录正俯视下的可读性、底色溢边与重复感。未做抠图去底，灰底矩形属预期证据。

const OUT_DIR := "D:/kudi-godot/map-pilot05-harness/shots"
const TEX_DIR := "D:/kudi-godot/map-pilot05-harness/tex"
const BG_TEX := "grassland-ground-texture-c04-g-20261234-seamless-1024.png"

# kind: sprite = 单图居中摆放；tile = 2048 区域平铺
const ENTRIES := [
	{"key": "tree-r2-51", "file": "nature-tree-a-r2-20261251-1024.png", "kind": "sprite"},
	{"key": "rock-r2-54", "file": "nature-rock-a-r2-20261254-1024.png", "kind": "sprite"},
	{"key": "wheat-r2-55", "file": "field-wheat-a-r2-20261255-1024.png", "kind": "tile"},
	{"key": "wheat-r1-45", "file": "field-wheat-a-20261245-1024.png", "kind": "tile"},
	{"key": "green-r2-57", "file": "field-green-a-r2-20261257-1024.png", "kind": "tile"},
]

var cam: Camera2D
var bg: Sprite2D
var probe: Sprite2D

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	bg = Sprite2D.new()
	bg.centered = false
	bg.region_enabled = true
	bg.region_rect = Rect2(0, 0, 4096, 4096)
	bg.offset = Vector2(-2048, -2048)
	add_child(bg)
	_apply_image(BG_TEX, bg, true)

	probe = Sprite2D.new()
	add_child(probe)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	for entry in ENTRIES:
		_setup_probe(entry)
		print("[entry] %s  kind=%s" % [entry["key"], entry["kind"]])
		await _shot(Vector2.ZERO, 1.0, "%s-z1.00.png" % entry["key"])
		if entry["kind"] == "tile":
			await _shot(Vector2.ZERO, 0.5, "%s-z0.50.png" % entry["key"])

	print("[harness] done")
	get_tree().quit()

func _apply_image(file: String, target: Sprite2D, mipmaps: bool) -> void:
	var img := Image.load_from_file(TEX_DIR + "/" + file)
	if img == null or img.is_empty():
		push_error("load failed: " + file)
		return
	if mipmaps:
		img.generate_mipmaps()
	target.texture = ImageTexture.create_from_image(img)
	target.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if mipmaps \
		else CanvasItem.TEXTURE_FILTER_LINEAR

func _setup_probe(entry: Dictionary) -> void:
	probe.texture = null
	probe.centered = true
	probe.region_enabled = false
	probe.region_rect = Rect2()
	probe.offset = Vector2.ZERO
	probe.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED
	if entry["kind"] == "tile":
		probe.centered = false
		probe.region_enabled = true
		probe.region_rect = Rect2(0, 0, 2048, 2048)
		probe.offset = Vector2(-1024, -1024)
		probe.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_apply_image(entry["file"], probe, true)

func _shot(center: Vector2, zoom: float, fname: String) -> void:
	cam.position = center
	cam.zoom = Vector2(zoom, zoom)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT_DIR + "/" + fname)
	print("[shot] %s  %dx%d  zoom=%.2f" % [fname, img.get_width(), img.get_height(), zoom])
