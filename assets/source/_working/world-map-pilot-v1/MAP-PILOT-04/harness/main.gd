extends Node2D
# MONSTER 草地贴图游戏内验证 harness
# 只做验证：平铺 Sprite2D + 相机缩放 + 屏幕截图，不涉及任何主游戏代码。

const OUT_DIR := "D:/kudi-godot/map-texture-harness/shots"
const TEX_DIR := "D:/kudi-godot/map-texture-harness/tex"
const BIG := 24576.0            # 平铺精灵的覆盖范围，远大于屏幕可视区
const TILE := 1024.0            # 单张贴图的纹理尺寸（texel = 世界单位 1:1）

const TEX_FILES := {
	"A": "grassland-ground-texture-c03-a-simple-1024.png",
	"F": "grassland-ground-texture-c03-f-world-scale-1024.png",
	"G": "grassland-ground-texture-c04-g-20261234-seamless-1024.png",
	"Graw": "grassland-ground-texture-c04-g-20261234-1024.png",
}

var cam: Camera2D
var sprite: Sprite2D

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	sprite = Sprite2D.new()
	sprite.centered = false
	sprite.region_enabled = true
	sprite.region_rect = Rect2(0, 0, BIG, BIG)
	sprite.offset = Vector2(-BIG * 0.5, -BIG * 0.5)
	add_child(sprite)

	print("[harness] engine=%s renderer=%s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_name()])

	var zooms := [0.3125, 0.625, 1.0, 2.0, 4.0]
	for key in TEX_FILES.keys():
		var img := Image.load_from_file(TEX_DIR + "/" + TEX_FILES[key])
		if img == null or img.is_empty():
			push_error("load failed: " + TEX_FILES[key])
			continue
		img.generate_mipmaps()
		var tex := ImageTexture.create_from_image(img)
		_apply_texture(tex, true)
		print("[tex] %s  %dx%d  mipmaps=yes" % [key, tex.get_width(), tex.get_height()])
		for z in zooms:
			var name := "%s-z%.4f.png" % [key, z]
			await _shot(Vector2(1536, 1536), z, name, 1280, 720)

	# G：3×3 平铺总览（1152 方图，模拟整幅缩放法）
	await _ensure_texture("G", true)
	await _resize(1152, 1152)
	await _shot(Vector2(1536, 1536), 0.375, "G-tile3x3-overview.png", 1152, 1152)

	# G：四角接缝 1:1（相机正好落在 (2048,2048) 四贴图交界）
	await _shot(Vector2(2048, 2048), 1.0, "G-junction-1to1.png", 1152, 1152)
	await _resize(1280, 720)

	# G：关闭 mipmap 的对照（世界默认视角 / 中等缩放）
	var img2 := Image.load_from_file(TEX_DIR + "/" + TEX_FILES["G"])
	var tex2 := ImageTexture.create_from_image(img2)   # 不生成 mipmap
	_apply_texture(tex2, false)
	for z in [0.3125, 0.625]:
		await _shot(Vector2(1536, 1536), z, "G-nomip-z%.4f.png" % z, 1280, 720)

	print("[harness] done")
	get_tree().quit()

func _apply_texture(tex: Texture2D, mipmaps: bool) -> void:
	sprite.texture = tex
	sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if mipmaps \
		else CanvasItem.TEXTURE_FILTER_LINEAR

func _ensure_texture(key: String, mipmaps: bool) -> void:
	var img := Image.load_from_file(TEX_DIR + "/" + TEX_FILES[key])
	if mipmaps:
		img.generate_mipmaps()
	_apply_texture(ImageTexture.create_from_image(img), mipmaps)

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
	var path := OUT_DIR + "/" + fname
	img.save_png(path)
	print("[shot] %s  %dx%d  center=(%d,%d) zoom=%.4f" % [fname, img.get_width(), img.get_height(), center.x, center.y, zoom])
