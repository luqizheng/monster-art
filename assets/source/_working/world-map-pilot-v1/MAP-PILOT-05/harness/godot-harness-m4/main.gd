extends Node2D
# MONSTER MAP-PILOT-05 M4 harness（独立工程，不涉及主游戏代码）。
# 在 M7 三地形拼接之上叠加 L3 装饰精灵（散树/林团/灌木），比例口径 §6.3.1：
#   1024×576 视口 zoom 1.0 = 游戏 max zoom-in 等价视角（1 world px = 1 screen px），
#   树冠 56 px、林团 132 px、灌木 34 px。精灵素材 CANDIDATE（AI 生成候选），不入正式清单。

const ROOT := "D:/kudi-godot/map-pilot05-m4-harness"
const OUT_DIR := ROOT + "/shots"
const PERF_FRAMES := 30
const SEED := 20261221

const SHOTS := [
	{"key": "map-fit", "zoom": 0.25, "center": Vector2(0.0, 0.0)},
	{"key": "out-2x", "zoom": 0.5, "center": Vector2(0.0, 0.0)},
	{"key": "maxzoom-grass", "zoom": 1.0, "center": Vector2(-72.0, 21.0)},
	{"key": "maxzoom-soil-boundary", "zoom": 1.0, "center": Vector2(-122.0, 214.0)},
]

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial
var tex := {}
var sprite_count := 0
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	rng.seed = SEED

	cam = Camera2D.new()
	cam.enabled = true
	add_child(cam)
	cam.make_current()

	rect = ColorRect.new()
	rect.position = Vector2(-2048, -1152)
	rect.size = Vector2(4096, 2304)
	mat = ShaderMaterial.new()
	mat.shader = load("res://stitch.gdshader")
	rect.material = mat
	add_child(rect)

	for nm in ["base_grass", "base_soil", "base_rock"]:
		var img := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img == null or img.is_empty():
			push_error("load failed: " + nm)
			get_tree().quit()
			return
		if img.get_format() != Image.FORMAT_RGB8:
			img.convert(Image.FORMAT_RGB8)
		mat.set_shader_parameter(nm, ImageTexture.create_from_image(img))
		mat.set_shader_parameter("mean_" + nm.trim_prefix("base_"), _mean_luma(img))
	for nm in ["detail_grass", "detail_soil", "detail_rock", "mask_onehot"]:
		var img2 := Image.load_from_file(ROOT + "/textures/" + nm + ".png")
		if img2 == null or img2.is_empty():
			push_error("load failed: " + nm)
			get_tree().quit()
			return
		if img2.get_format() != Image.FORMAT_RGB8:
			img2.convert(Image.FORMAT_RGB8)
		mat.set_shader_parameter(nm if nm != "mask_onehot" else "mask_tex", ImageTexture.create_from_image(img2))
	mat.set_shader_parameter("tile", Vector2(2048.0, 2048.0))
	_load_sprites()

	print("[harness] engine=%s renderer=%s sprites=%d" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name(), sprite_count])

	# ==== L3 放置（全部为 PROPOSED 占位；真实位置应由地形/森林分布层输出）====
	# 林带 A：主草地视野内，椭圆散布
	_scatter(Vector2(-160, -70), Vector2(235, 130), "tree", 26, -14.0)
	_scatter(Vector2(-160, -70), Vector2(200, 110), "cluster", 6, -30.0)
	_scatter(Vector2(-160, -70), Vector2(235, 130), "bush", 12, -10.0)
	# 林带 B：草↔土边界外侧的几棵树
	_scatter(Vector2(-90, 190), Vector2(120, 60), "tree", 5, 20.0)
	_scatter(Vector2(-90, 190), Vector2(120, 60), "bush", 3, 0.0)

	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	for s in SHOTS:
		await _shot(s["key"], s["zoom"], s["center"])
	get_tree().quit()

func _load_image_rgba(path: String) -> Image:
	var img := Image.load_from_file(path)
	if img == null or img.is_empty():
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	return img

func _load_sprites() -> void:
	tex["tree"] = [_load_image_rgba(ROOT + "/textures/sprites/l3-tree-broadleaf-a-game-56px-warm.png"),
		_load_image_rgba(ROOT + "/textures/sprites/l3-tree-broadleaf-b-game-56px-warm.png")]
	tex["cluster"] = [_load_image_rgba(ROOT + "/textures/sprites/l3-forest-cluster-c-game-132px-warm.png")]
	tex["bush"] = [_load_image_rgba(ROOT + "/textures/sprites/l3-bush-cluster-d-game-34px-warm.png")]

func _scatter(center: Vector2, radii: Vector2, kind: String, count: int, min_gap: float) -> void:
	var placed: Array = []
	var tries: int = 0
	while placed.size() < count and tries < count * 40 and tex[kind][0] != null:
		tries += 1
		var ang: float = rng.randf() * TAU
		var r: float = sqrt(rng.randf())
		var p: Vector2 = center + Vector2(cos(ang) * r * radii.x, sin(ang) * r * radii.y)
		var ok: bool = true
		for q in placed:
			if p.distance_to(q) < min_gap + 26.0:
				ok = false
				break
		if not ok:
			continue
		placed.append(p)
		var imgs: Array = tex[kind]
		var img: Image = imgs[rng.randi() % imgs.size()]
		_add_sprite(p, img, kind)

func _add_sprite(pos: Vector2, img: Image, kind: String) -> void:
	var t := ImageTexture.create_from_image(img)
	var root := Node2D.new()
	root.position = pos
	root.z_index = int(pos.y) + 1500
	add_child(root)
	# 引擎侧统一投影：光从左上 → 影投右下（不烘焙进精灵；仅 max zoom-in 视角核对用）
	var sh := Sprite2D.new()
	sh.texture = t
	sh.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sh.modulate = Color(0.05, 0.08, 0.04, 0.32)
	sh.position = Vector2(4.0, 6.0) if kind != "cluster" else Vector2(7.0, 10.0)
	root.add_child(sh)
	var sp := Sprite2D.new()
	sp.texture = t
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var s: float = rng.randf_range(0.92, 1.10)
	sp.scale = Vector2(s, s)
	sp.rotation = rng.randf() * TAU
	sp.flip_h = rng.randf() < 0.5
	# 轻微明度/色相扰动，避免同模板重复感
	var v: float = rng.randf_range(0.94, 1.06)
	sp.modulate = Color(v * rng.randf_range(0.97, 1.03), v, v * rng.randf_range(0.94, 1.02), 1.0)
	root.add_child(sp)
	sprite_count += 1

func _mean_luma(img: Image) -> float:
	var b: PackedByteArray = img.get_data()
	var n: int = img.get_width() * img.get_height()
	var s: float = 0.0
	for i in range(0, n, 7):
		var p: int = i * 3
		s += b[p] * 0.299 + b[p + 1] * 0.587 + b[p + 2] * 0.114
	return s / float((n + 6) / 7) / 255.0

func _shot(key: String, zoom: float, center: Vector2) -> void:
	cam.position = center
	cam.zoom = Vector2(zoom, zoom)
	var t0: int = Time.get_ticks_msec()
	var draw_calls: int = 0
	var tex_mem: int = 0
	for i in PERF_FRAMES:
		await get_tree().process_frame
		draw_calls = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		tex_mem = RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
	var t1: int = Time.get_ticks_msec()
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var fname := "m4-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	print("[shot] %s  %dx%d  zoom=%.2f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])