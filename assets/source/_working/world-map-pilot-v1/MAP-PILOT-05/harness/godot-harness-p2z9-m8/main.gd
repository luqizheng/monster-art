extends Node2D
# MONSTER MAP-PILOT-05 M8 harness（独立工程，不涉及主游戏代码）。
# M7 三地形拼接（单 Shader）+ L3 精灵，由程序化森林分布层 forest-layout.json 驱动（644 节点，非手工放置）。
# 精灵：10 个模板（阔叶 A/B/C/D、针叶 A/B、林团 C、灌木 D/E、岩石堆 F），均按 §6.3.1 游戏尺寸。
# 比例口径：1024×576 视口 zoom 1.0 = 游戏 max zoom-in 等价视角（1 world px = 1 screen px）。素材 CANDIDATE。

const ROOT := "D:/kudi-godot/map-pilot05-p2z9-m8-harness"
const OUT_DIR := ROOT + "/shots"
const PERF_FRAMES := 30

const SHOTS := [
	{"key": "map-fit", "zoom": 0.25, "center": Vector2(0.0, 0.0)},
	{"key": "out-2x", "zoom": 0.5, "center": Vector2(0.0, 0.0)},
	{"key": "village", "zoom": 1.0, "center": Vector2(-820.0, -460.0)},
	{"key": "village-wide", "zoom": 0.5, "center": Vector2(-820.0, -460.0)},
	{"key": "field-upper", "zoom": 1.0, "center": Vector2(-1460.0, -760.0)},
	{"key": "river-bank", "zoom": 1.0, "center": Vector2(120.0, 120.0)},
]

# L5 聚落占位（p2z9：PROPOSED 程序化正俯视屋顶探针，仍非批准建筑资产）。
# 位置/数量/尺寸沿用 p2n seed；本版只把梯形占位块替换为可控屋顶几何与材质线。
# 环路占位中心（世界坐标）与椭圆半长/半宽（世界 px），与 road mask 环路一致。
const VILLAGE := {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0, "count": 14}

# 精灵 id → [文件名, 半画布尺寸(用于投影偏移), 落地锚点偏移(画布 px, x 右 y 下), 镜像影子根部偏移(画布 px)]
const SPRITE_FILES := {
	"l3-tree-broadleaf-a": ["l3-tree-broadleaf-a-game-64px-warm.png", 34.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-broadleaf-b": ["l3-tree-broadleaf-b-game-64px-warm.png", 34.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-broadleaf-c": ["l3-tree-broadleaf-c-game-68px-warm.png", 36.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-broadleaf-d": ["l3-tree-broadleaf-d-game-66px-warm.png", 35.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-broadleaf-3q-b": ["l3-tree-broadleaf-3q-b-game-64px-warm.png", 35.5, [1.7, -31.0], [-2.5, -31.0]],
	"l3-tree-broadleaf-3q-c": ["l3-tree-broadleaf-3q-c-game-68px-warm.png", 37.5, [-1.5, -31.0], [2.6, -32.0]],
	"l3-tree-conifer-a": ["l3-tree-conifer-a-game-64px-warm.png", 34.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-conifer-b": ["l3-tree-conifer-b-game-60px-warm.png", 32.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-tree-conifer-3q-a": ["l3-tree-conifer-3q-a-game-64px-warm.png", 35.5, [0.8, -31.0], [-0.5, -32.0]],
	"l3-tree-conifer-3q-b": ["l3-tree-conifer-3q-b-game-60px-warm.png", 33.0, [1.6, -28.5], [-0.6, -29.5]],
	"l3-forest-cluster-c": ["l3-forest-cluster-c-game-144px-warm.png", 77.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-forest-cluster-3q-c": ["l3-forest-cluster-3q-c-game-144px-warm.png", 78.5, [-0.5, -58.5], [-2.0, -59.5]],
	"l3-bush-cluster-d": ["l3-bush-cluster-d-game-36px-warm.png", 19.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-bush-cluster-e": ["l3-bush-cluster-e-game-32px-warm.png", 17.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-bush-3q-e": ["l3-bush-3q-e-game-32px-warm.png", 18.5, [1.0, -9.5], [-0.2, -10.5]],
	"l3-bush-3q-d": ["l3-bush-3q-d-game-36px-warm.png", 20.0, [0.1, -13.5], [0.0, -8.5]],
	"l3-rock-scree-3q-b": ["l3-rock-scree-3q-b-game-50px.png", 27.0, [2.7, -14.0], [-3.9, -15.0]],
	"l3-reed-cattail-a": ["l3-reed-cattail-a-game-34px-warm.png", 18.5, [0.0, 0.0], [0.0, 0.0]],
	"l3-reed-bundle-a": ["l3-reed-bundle-a-game-30px-warm.png", 16.5, [0.0, 0.0], [0.0, 0.0]],
}

# 阴影口径 p2w（PROPOSED，待美术定版）：在 p2v（树类树冠剪影投影 + 水面裁影）基础上补两项：
# 1) 阴影 flip 镜像：树类精灵 flip_h=true 时改用手性镜像的剪影投影贴图（-flip.png，光向仍 +x），剪影与翻转后的树冠一致；
# 2) 重叠软上限：按邻域密度逐精灵衰减 strength（f_i = 1/(1 + D_i/C_CAP)，离线 harness/m8_shadow_overlap.py 预算，
#    shadow-overlap-atten.json 与 forest-layout sprites 同序），密林里叠加乘色不再越叠越黑。
# 以下 SHADOW 参数仍为 p2u/p2v 口径：
# 参数：[暗斑中心偏移 x（×冠幅）, 暗斑中心偏移 y（×冠幅）, 强度（乘色深度 0–1）, 暗斑高度（×冠幅）]
# 中心从接触点（树干基部 = root 原点）起算，不再加 sprite anchor；暗斑宽 = SHADOW_W × 冠幅。
const SHADOW := {
	"tree": [0.30, 0.10, 1.00, 0.60],
	"bush": [0.25, 0.08, 0.45, 0.55],
	"scree": [0.20, 0.06, 0.35, 0.45],
}
const SHADOW_W := 1.20
const SHADOW_TINT := Vector3(0.44, 0.49, 0.55)
const SHADOW_GROUP := {
	"l3-tree-broadleaf-3q-b": "tree",
	"l3-tree-broadleaf-3q-c": "tree",
	"l3-tree-conifer-3q-a": "tree",
	"l3-tree-conifer-3q-b": "tree",
	"l3-forest-cluster-3q-c": "tree",
	"l3-bush-3q-e": "bush",
	"l3-bush-3q-d": "bush",
	"l3-rock-scree-3q-b": "scree",
	"l3-reed-cattail-a": "bush",
	"l3-reed-bundle-a": "bush",
}

var cam: Camera2D
var rect: ColorRect
var mat: ShaderMaterial
var tex := {}
var blob_tex: ImageTexture
var shadow_shader: Shader
var water_tex: ImageTexture
var crown_tex := {}      # sid -> {"n": ImageTexture, "f": ImageTexture}
var crown_meta := {}     # sid -> {"n": {"origin","size"}, "f": {"origin","size"}}
var shadow_atten: Array = []   # 与 forest-layout sprites 同序的 strength 衰减系数
var placed_count := 0

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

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
	var wm := Image.load_from_file(ROOT + "/textures/water_mask.png")
	if wm == null or wm.is_empty():
		push_error("load failed: water_mask")
		get_tree().quit()
		return
	if wm.get_format() != Image.FORMAT_RGBA8:
		wm.convert(Image.FORMAT_RGBA8)
	water_tex = ImageTexture.create_from_image(wm)
	mat.set_shader_parameter("water_mask", water_tex)
	var rm := Image.load_from_file(ROOT + "/textures/road_mask.png")
	if rm == null or rm.is_empty():
		push_error("load failed: road_mask")
		get_tree().quit()
		return
	if rm.get_format() != Image.FORMAT_RGBA8:
		rm.convert(Image.FORMAT_RGBA8)
	mat.set_shader_parameter("road_mask", ImageTexture.create_from_image(rm))
	var fm := Image.load_from_file(ROOT + "/textures/field_mask.png")
	if fm == null or fm.is_empty():
		push_error("load failed: field_mask")
		get_tree().quit()
		return
	if fm.get_format() != Image.FORMAT_RGBA8:
		fm.convert(Image.FORMAT_RGBA8)
	mat.set_shader_parameter("field_mask", ImageTexture.create_from_image(fm))
	var wdt := _load_image_rgba(ROOT + "/textures/water_detail.png")
	if wdt != null:
		mat.set_shader_parameter("water_detail", ImageTexture.create_from_image(wdt))
	mat.set_shader_parameter("water_tile", Vector2(256.0, 256.0))
	mat.set_shader_parameter("tile_grass", Vector2(2048.0, 2048.0))
	mat.set_shader_parameter("tile_soil", Vector2(512.0, 512.0))
	mat.set_shader_parameter("tile_rock", Vector2(2048.0, 2048.0))

	_load_sprites()
	var blob_img := _load_image_rgba(ROOT + "/textures/shadow-blob-taper.png")
	if blob_img != null:
		blob_tex = ImageTexture.create_from_image(blob_img)
	shadow_shader = load("res://shadow.gdshader")
	var mf := FileAccess.open(ROOT + "/textures/shadow-crown-meta.json", FileAccess.READ)
	if mf != null:
		var md = JSON.parse_string(mf.get_as_text())
		if typeof(md) == TYPE_DICTIONARY:
			for sid in md.keys():
				var entry: Dictionary = md[sid]
				crown_tex[sid] = {}
				crown_meta[sid] = {}
				for vk in ["n", "f"]:
					var ent: Dictionary = entry if vk == "n" else entry["flip"]
					var ci := _load_image_rgba(ROOT + "/textures/" + str(ent["file"]))
					if ci != null:
						crown_tex[sid][vk] = ImageTexture.create_from_image(ci)
						crown_meta[sid][vk] = {"origin": Vector2(float(ent["origin"][0]), float(ent["origin"][1])), "size": Vector2(float(ent["size"][0]), float(ent["size"][1]))}
	var af := FileAccess.open(ROOT + "/textures/shadow-overlap-atten.json", FileAccess.READ)
	if af != null:
		var ad = JSON.parse_string(af.get_as_text())
		if typeof(ad) == TYPE_DICTIONARY and ad.has("factors"):
			shadow_atten = ad["factors"]
	_place_from_layout()
	_place_village_placeholders()
	print("[harness] engine=%s renderer=%s placed=%d" % [
		Engine.get_version_info()["string"], RenderingServer.get_video_adapter_name(), placed_count])

	for i in 24:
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
	for sid in SPRITE_FILES.keys():
		var fn: String = SPRITE_FILES[sid][0]
		var img := _load_image_rgba(ROOT + "/textures/sprites/" + fn)
		if img == null:
			push_error("sprite load failed: " + fn)
			continue
		# 测冠顶/根部 bbox 竖向跨度与冠幅宽度（阴影暗斑按冠幅定尺寸）。
		var im_w := img.get_width()
		var im_h := img.get_height()
		var px := img.get_data()
		var top := im_h - 1
		var bottom := 0
		var left := im_w - 1
		var right := 0
		for y in range(im_h):
			for x in range(im_w):
				var a := px[(y * im_w + x) * 4 + 3]
				if a > 40:
					if y < top: top = y
					if y > bottom: bottom = y
					if x < left: left = x
					if x > right: right = x
		var body_h := float(bottom - top)
		var crown := float(right - left)
		tex[sid] = {"tex": ImageTexture.create_from_image(img), "half": float(SPRITE_FILES[sid][1]),
			"anchor": Vector2(float(SPRITE_FILES[sid][2][0]), float(SPRITE_FILES[sid][2][1])),
			"shadow_root": Vector2(float(SPRITE_FILES[sid][3][0]), float(SPRITE_FILES[sid][3][1])),
			"body_h": body_h, "crown": crown,
			"shadow": SHADOW[SHADOW_GROUP.get(sid, "tree")]}

func _place_from_layout() -> void:
	var f := FileAccess.open(ROOT + "/forest-layout.json", FileAccess.READ)
	if f == null:
		push_error("forest-layout.json missing")
		return
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY or not data.has("sprites"):
		push_error("forest-layout.json invalid")
		return
	for pi in data["sprites"].size():
		var p = data["sprites"][pi]
		var sid: String = p["id"]
		if not tex.has(sid):
			continue
		var t: Dictionary = tex[sid]
		var pos := Vector2(float(p["x"]), float(p["y"]))
		var s: float = float(p["scale"])
		var tint_arr = p["tint"]
		var c := Color(float(tint_arr[0]), float(tint_arr[1]), float(tint_arr[2]), 1.0)
		var atten: float = float(shadow_atten[pi]) if pi < shadow_atten.size() else 1.0
		# p2u 阴影：独立阴影层（z=1，地形以上、全部精灵以下），平台型暗斑 + 沿光向尾巴渐淡 × 乘色。
		# 中心自接触点（root 原点 = 树干基部）起算，不再叠加 sprite anchor；长轴沿光向倾斜。
		var sh_params: Array = t["shadow"]
		var crown: float = float(t["crown"])
		var sh := Sprite2D.new()
		sh.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var sm := ShaderMaterial.new()
		sm.shader = shadow_shader
		sm.set_shader_parameter("tint", SHADOW_TINT)
		sm.set_shader_parameter("water_mask", water_tex)
		sh.material = sm
		if crown_tex.has(sid):
			# p2v/p2w 树类：树冠剪影投影阴影（离线按 alpha 剪影投影 + 模糊 + 平台化 + 尾淡），贴图按画布像素 1:1 生成；
			# p2w：flip=true 时用关于树干基部镜像的剪影贴图（key "f"）。
			var vk := "f" if bool(p["flip"]) else "n"
			sh.texture = crown_tex[sid][vk]
			sh.scale = Vector2(s, s)
			var co: Vector2 = crown_meta[sid][vk]["origin"]
			var csz: Vector2 = crown_meta[sid][vk]["size"]
			sh.position = pos + (co - csz * 0.5) * s
			sh.rotation = 0.0
			sm.set_shader_parameter("strength", float(sh_params[2]) * atten)
		else:
			# 灌木/碎石/芦苇：沿用 p2u 贴地平斑（平台 0.24 + 尾淡 + 长轴倾斜 18.4°）。
			sh.texture = blob_tex
			sm.set_shader_parameter("strength", float(sh_params[2]) * atten)
			var bw: float = crown * SHADOW_W * s
			var bh: float = crown * float(sh_params[3]) * s
			sh.scale = Vector2(bw / 128.0, bh / 128.0)
			sh.position = pos + Vector2(float(sh_params[0]), float(sh_params[1])) * crown * s
			sh.rotation = atan2(float(sh_params[1]), float(sh_params[0]))
		sh.z_index = 1
		add_child(sh)
		var root := Node2D.new()
		root.position = pos
		root.z_index = int(pos.y) + 1500
		add_child(root)
		var sp := Sprite2D.new()
		sp.texture = t["tex"]
		sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		sp.scale = Vector2(s, s)
		sp.position = t["anchor"] * s
		sp.rotation = deg_to_rad(float(p["rot"]))
		sp.flip_h = bool(p["flip"])
		sp.modulate = c
		root.add_child(sp)
		placed_count += 1

# p2z9 聚落屋顶探针：位置/数量/尺寸沿用 p2n，替换梯形透视为纯俯视双坡屋顶符号。
# 不是可复用建筑资产；配色、材质线、朝向和烟囱概率均为 PROPOSED 候选参数。
func _place_village_placeholders() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261229
	var cx: float = VILLAGE["cx"]
	var cy: float = VILLAGE["cy"]
	var rx: float = VILLAGE["rx"]
	var ry: float = VILLAGE["ry"]
	var count: int = VILLAGE["count"]
	var placed := 0
	var tries := 0
	while placed < count and tries < count * 12:
		tries += 1
		# 椭圆内均匀取点（偏内圈，避开环路边线）
		var ang := rng.randf() * TAU
		var rad := sqrt(rng.randf()) * 0.78
		var px := cx + cos(ang) * rx * rad
		var py := cy + sin(ang) * ry * rad
		# 单栋平面世界尺寸：宽 30–44、深 26–38（demo 量级 30–45 px）
		var bw := rng.randf_range(30.0, 44.0)
		var bd := rng.randf_range(26.0, 38.0)
		# 0=红陶瓦，1=灰褐木瓦，2=茅草；R1/R2 AI 单体失败后改为完全可控的程序化屋顶。
		var roof_roll := rng.randf()
		var roof_kind := 0 if roof_roll < 0.58 else (1 if roof_roll < 0.82 else 2)

		# 近环路建筑优先顺环路切线或径向，内圈允许更自由的朝向；仅为布局探针，不代表真实道路朝向解算。
		var orientation := rng.randf_range(-0.32, 0.32)
		if rad > 0.30:
			var tangent := Vector2(-rx * sin(ang), ry * cos(ang))
			var radial := Vector2(rx * cos(ang), ry * sin(ang))
			var base_dir: float = tangent.angle() if rng.randf() < 0.62 else radial.angle()
			orientation = base_dir + rng.randf_range(-0.14, 0.14)

		var root := Node2D.new()
		root.position = Vector2(px, py)
		root.rotation = orientation
		root.z_index = int(py) + 1520
		add_child(root)

		var house := TopDownHouse.new()
		house.house_size = Vector2(bw, bd)
		house.roof_kind = roof_kind
		house.color_variation = rng.randf_range(0.94, 1.06)
		root.add_child(house)
		placed += 1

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
	var fname := "m8-p2z9-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	print("[shot] %s  %dx%d  zoom=%.2f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])


# p2z9 纯俯视双坡屋顶绘制器：只使用局部矩形/线段，不依赖外部建筑贴图。
# 它是 harness 内的程序化视觉探针，不是可复用建筑资产或正式 Godot 组件。
class TopDownHouse extends Node2D:
	var house_size := Vector2(36.0, 30.0)
	var roof_kind := 0
	var color_variation := 1.0

	func _draw() -> void:
		var w := house_size.x
		var d := house_size.y
		var eave := 1.0

		var palettes := [
			{
				"light": Color("9d5437"),
				"dark": Color("82402b"),
				"line": Color(0.24, 0.105, 0.065, 0.14),
				"ridge": Color("b67551"),
				"edge": Color("5a382b"),
				"spacing": 3.5,
			},
			{
				"light": Color("776b5e"),
				"dark": Color("62594f"),
				"line": Color(0.16, 0.14, 0.12, 0.16),
				"ridge": Color("928677"),
				"edge": Color("453f38"),
				"spacing": 2.9,
			},
			{
				"light": Color("ab9562"),
				"dark": Color("917b50"),
				"line": Color(0.30, 0.24, 0.12, 0.11),
				"ridge": Color("beab74"),
				"edge": Color("5d4e33"),
				"spacing": 3.9,
			},
		]
		var p: Dictionary = palettes[clampi(roof_kind, 0, palettes.size() - 1)]
		var light_col: Color = p["light"] * color_variation
		var dark_col: Color = p["dark"] * color_variation
		var line_col: Color = p["line"]
		var ridge_col: Color = p["ridge"] * color_variation
		var edge_col: Color = p["edge"]
		var spacing: float = p["spacing"]

		# 三层低透明度偏移矩形近似柔和接触阴影；方向与既有树影一致（左上光、右下影）。
		draw_rect(Rect2(-w / 2.0 - 3.5 + 1.8, -d / 2.0 - 3.5 + 2.6, w + 7.0, d + 7.0),
			Color(0.10, 0.08, 0.06, 0.025), true)
		draw_rect(Rect2(-w / 2.0 - 1.8 + 2.1, -d / 2.0 - 1.8 + 2.9, w + 3.6, d + 3.6),
			Color(0.10, 0.08, 0.06, 0.040), true)
		draw_rect(Rect2(-w / 2.0 + 2.2, -d / 2.0 + 3.0, w, d),
			Color(0.10, 0.08, 0.06, 0.060), true)

		# 檐口/屋顶外轮廓。严格正俯视下不画可见立面，只保留窄檐口深色边。
		draw_rect(Rect2(-w / 2.0, -d / 2.0, w, d), edge_col, true)
		var roof := Rect2(-w / 2.0 + eave, -d / 2.0 + eave, w - 2.0 * eave, d - 2.0 * eave)
		var ridge_x := w >= d

		if ridge_x:
			draw_rect(Rect2(roof.position, Vector2(roof.size.x, roof.size.y / 2.0)), light_col, true)
			draw_rect(Rect2(Vector2(roof.position.x, roof.position.y + roof.size.y / 2.0),
				Vector2(roof.size.x, roof.size.y / 2.0)), dark_col, true)

			var y := roof.position.y + spacing
			while y < -0.8:
				draw_line(Vector2(roof.position.x + 0.8, y), Vector2(roof.end.x - 0.8, y),
					line_col, 1.0, true)
				y += spacing
			y = spacing
			while y < roof.end.y - 0.8:
				draw_line(Vector2(roof.position.x + 0.8, y), Vector2(roof.end.x - 0.8, y),
					line_col, 1.0, true)
				y += spacing

			draw_line(Vector2(roof.position.x + 0.5, 0.0), Vector2(roof.end.x - 0.5, 0.0),
				edge_col, 1.5, true)
			draw_line(Vector2(roof.position.x + 0.8, -0.45), Vector2(roof.end.x - 0.8, -0.45),
				ridge_col, 0.8, true)
		else:
			draw_rect(Rect2(roof.position, Vector2(roof.size.x / 2.0, roof.size.y)), light_col, true)
			draw_rect(Rect2(Vector2(roof.position.x + roof.size.x / 2.0, roof.position.y),
				Vector2(roof.size.x / 2.0, roof.size.y)), dark_col, true)

			var x := roof.position.x + spacing
			while x < -0.8:
				draw_line(Vector2(x, roof.position.y + 0.8), Vector2(x, roof.end.y - 0.8),
					line_col, 1.0, true)
				x += spacing
			x = spacing
			while x < roof.end.x - 0.8:
				draw_line(Vector2(x, roof.position.y + 0.8), Vector2(x, roof.end.y - 0.8),
					line_col, 1.0, true)
				x += spacing

			draw_line(Vector2(0.0, roof.position.y + 0.5), Vector2(0.0, roof.end.y - 0.5),
				edge_col, 1.5, true)
			draw_line(Vector2(-0.45, roof.position.y + 0.8), Vector2(-0.45, roof.end.y - 0.8),
				ridge_col, 0.8, true)

		# 檐口外轮廓已由底层深色矩形给出；不再叠加硬描边或小烟囱，避免 zoom 1 出现图标化噪点。
