extends Node2D
# MONSTER MAP-PILOT-05 M8 harness（独立工程，不涉及主游戏代码）。
# M7 三地形拼接（单 Shader）+ L3 精灵，由程序化森林分布层 forest-layout.json 驱动（644 节点，非手工放置）。
# 精灵：10 个模板（阔叶 A/B/C/D、针叶 A/B、林团 C、灌木 D/E、岩石堆 F），均按 §6.3.1 游戏尺寸。
# 比例口径：1024×576 视口 zoom 1.0 = 游戏 max zoom-in 等价视角（1 world px = 1 screen px）。素材 CANDIDATE。

const ROOT := "res://"
const OUT_DIR := "res://shots"
const PERF_FRAMES := 30

const SHOTS := [
	{"key": "map-fit", "zoom": 0.25, "center": Vector2(0.0, 0.0)},
	{"key": "out-2x", "zoom": 0.5, "center": Vector2(0.0, 0.0)},
	{"key": "village", "zoom": 1.0, "center": Vector2(-820.0, -460.0)},
	{"key": "village-wide", "zoom": 0.5, "center": Vector2(-820.0, -460.0)},
	{"key": "field-upper", "zoom": 1.0, "center": Vector2(-1460.0, -760.0)},
	{"key": "river-bank", "zoom": 1.0, "center": Vector2(120.0, 120.0)},
]

# L5 聚落布局（p2z11 复用 p2z10 沿街 OBB；本版只改 31° 建筑表现探针）。
# 位置、尺寸、朝向、屋顶类型和色差均由 village-layout-p2z10.json 确定性生成。
const VILLAGE_LAYOUT := ROOT + "/village-layout-p2z10.json"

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

# p2z11 聚落布局沿用 p2z10 JSON；房屋节点不再整体旋转，由绘制器按 yaw 做分层投影。
func _place_village_placeholders() -> void:
	var f := FileAccess.open(VILLAGE_LAYOUT, FileAccess.READ)
	if f == null:
		push_error("village-layout-p2z10.json missing")
		return
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY or not data.has("houses"):
		push_error("village-layout-p2z10.json invalid")
		return
	var houses: Array = data["houses"]
	for h in houses:
		var root := Node2D.new()
		root.position = Vector2(float(h["x"]), float(h["y"]))
		root.z_index = int(float(h["y"])) + 1520
		add_child(root)

		var house := ObliqueHouse.new()
		house.house_size = Vector2(float(h["width"]), float(h["depth"]))
		house.yaw = float(h["rotation"])
		house.roof_kind = int(h["roof_kind"])
		house.color_variation = float(h["color_variation"])
		house.variant = int(h["index"])
		root.add_child(house)
	print("[houses] p2z18 count=%d layout_seed=%d" % [houses.size(), int(data.get("seed", 0))])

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
	var fname := "m8-p2z18-wing-%s.png" % key
	img.save_png(OUT_DIR + "/" + fname)
	var avg_ms: float = snapped(float(t1 - t0) / PERF_FRAMES, 0.001)
	print("[shot] %s  %dx%d  zoom=%.2f  draw_calls=%d  tex_mem=%d  avg=%.3fms" % [
		fname, img.get_width(), img.get_height(), zoom, draw_calls, tex_mem, avg_ms])


# p2z18 31° 结构剪影探针：在 p2z17 比例材质基线上增加确定性附属坡屋体量。
# 这是 harness 内程序化候选，不是可复用建筑资产、正式 Godot 组件或真人批准结果。
class ObliqueHouse extends Node2D:
	var house_size := Vector2(36.0, 30.0)
	var yaw := 0.0
	var roof_kind := 0
	var color_variation := 1.0
	var variant := 0

	const TILT_FROM_VERTICAL_DEG := 31.0
	var ground_y := cos(deg_to_rad(TILT_FROM_VERTICAL_DEG))
	var height_y := sin(deg_to_rad(TILT_FROM_VERTICAL_DEG))
	var wall_h := 13.4
	var roof_h := 14.6
	var eave := 2.2

	func _proj(lx: float, ly: float, z: float = 0.0) -> Vector2:
		var wx := lx * cos(yaw) - ly * sin(yaw)
		var wy := lx * sin(yaw) + ly * cos(yaw)
		return Vector2(wx, wy * ground_y - z * height_y)

	func _world_normal(nx: float, ny: float) -> Vector2:
		return Vector2(nx * cos(yaw) - ny * sin(yaw), nx * sin(yaw) + ny * cos(yaw))

	func _poly(points: Array, fill: Color, stroke := Color(0, 0, 0, 0), stroke_width := 0.0) -> void:
		var arr := PackedVector2Array(points)
		draw_colored_polygon(arr, fill)
		if stroke_width > 0.0:
			var outline := PackedVector2Array(points)
			outline.append(points[0])
			draw_polyline(outline, stroke, stroke_width, true)

	func _edge_point(a: Vector2, b: Vector2, t: float, z: float) -> Vector2:
		return _proj(lerp(a.x, b.x, t), lerp(a.y, b.y, t), z)

	func _edge_quad(a: Vector2, b: Vector2, t0: float, t1: float, z0: float, z1: float, col: Color) -> void:
		_poly([
			_edge_point(a, b, t0, z0),
			_edge_point(a, b, t1, z0),
			_edge_point(a, b, t1, z1),
			_edge_point(a, b, t0, z1),
		], col)

	func _draw() -> void:
		var w := house_size.x
		var d := house_size.y
		var variation := color_variation

		var roof_palettes := [
			{
				"light": Color("a85a38"), "dark": Color("783724"),
				"line": Color(0.20, 0.080, 0.045, 0.13), "ridge": Color("bd744d"),
				"edge": Color("48281d"),
			},
			{
				"light": Color("74695d"), "dark": Color("534b43"),
				"line": Color(0.12, 0.105, 0.09, 0.15), "ridge": Color("8d8173"),
				"edge": Color("39342f"),
			},
			{
				"light": Color("a7905b"), "dark": Color("806b42"),
				"line": Color(0.24, 0.19, 0.09, 0.12), "ridge": Color("b9a56c"),
				"edge": Color("51432b"),
			},
		]
		var wall_palettes := [
			{"wall": Color("b29a72"), "side": Color("7f6349"), "timber": Color("4a3326"), "stone": Color("6f6252"), "opening": Color("33241c")},
			{"wall": Color("857461"), "side": Color("5d4f42"), "timber": Color("382e28"), "stone": Color("625b52"), "opening": Color("28231f")},
			{"wall": Color("ad9564"), "side": Color("7d6344"), "timber": Color("503927"), "stone": Color("71644f"), "opening": Color("3a2a1e")},
		]
		var rp: Dictionary = roof_palettes[clampi(roof_kind, 0, roof_palettes.size() - 1)]
		var wp: Dictionary = wall_palettes[clampi(roof_kind, 0, wall_palettes.size() - 1)]
		var roof_light: Color = rp["light"] * variation
		var roof_dark: Color = rp["dark"] * variation
		var roof_line: Color = rp["line"]
		var ridge_col: Color = rp["ridge"] * variation
		var roof_edge: Color = rp["edge"]
		var wall_col: Color = wp["wall"] * variation
		var side_col: Color = wp["side"] * variation
		var timber_col: Color = wp["timber"] * variation
		var stone_col: Color = wp["stone"] * variation
		var opening_col: Color = wp["opening"]
		timber_col.a = 0.72
		var eave_shadow_col := Color(0.10, 0.070, 0.045, 0.30)

		# 地面接触影：沿用左上光、右下投影；先于墙体绘制。
		var shadow_offset := Vector2(3.0, 4.2)
		var footprint := [
			_proj(-w / 2.0, -d / 2.0) + shadow_offset,
			_proj(w / 2.0, -d / 2.0) + shadow_offset,
			_proj(w / 2.0, d / 2.0) + shadow_offset,
			_proj(-w / 2.0, d / 2.0) + shadow_offset,
		]
		_poly(footprint, Color(0.07, 0.052, 0.035, 0.18))

		# 局部四边：a→b 与外法线。相机固定在南侧（屏幕下方），只画世界法线朝 +y 的立面。
		var edges := [
			{"a": Vector2(-w / 2.0, d / 2.0), "b": Vector2(w / 2.0, d / 2.0), "n": Vector2(0, 1), "side": false},
			{"a": Vector2(w / 2.0, d / 2.0), "b": Vector2(w / 2.0, -d / 2.0), "n": Vector2(1, 0), "side": true},
			{"a": Vector2(w / 2.0, -d / 2.0), "b": Vector2(-w / 2.0, -d / 2.0), "n": Vector2(0, -1), "side": false},
			{"a": Vector2(-w / 2.0, -d / 2.0), "b": Vector2(-w / 2.0, d / 2.0), "n": Vector2(-1, 0), "side": true},
		]
		var main_edge: Dictionary = edges[0]
		var best_facing := -9.0
		for e in edges:
			var nwy := _world_normal(e["n"].x, e["n"].y).y
			if nwy > best_facing:
				best_facing = nwy
				main_edge = e

		for e in edges:
			var nwy := _world_normal(e["n"].x, e["n"].y).y
			if nwy <= 0.03:
				continue
			var a: Vector2 = e["a"]
			var b: Vector2 = e["b"]
			var face_col: Color = side_col if e["side"] else wall_col
			_poly([_proj(a.x, a.y), _proj(b.x, b.y), _proj(b.x, b.y, wall_h), _proj(a.x, a.y, wall_h)],
				face_col)
			# 檐口外挑在墙顶形成窄暗面，避免屋顶像直接贴在墙身上的薄片。
			var en: Vector2 = e["n"]
			var ea := a + en * eave
			var eb := b + en * eave
			_poly([
				_edge_point(a, b, 0.0, wall_h),
				_edge_point(a, b, 1.0, wall_h),
				_proj(eb.x, eb.y, wall_h + 0.15),
				_proj(ea.x, ea.y, wall_h + 0.15),
			], eave_shadow_col)
			# 石基与顶梁提供尺度，但在小尺度下进一步弱化木筋，避免远看变成黑色栅栏。
			_edge_quad(a, b, 0.0, 1.0, 0.0, 1.7, stone_col)
			var beam_col := Color(timber_col)
			beam_col.a = 0.34
			draw_line(_edge_point(a, b, 0.0, wall_h - 0.75), _edge_point(a, b, 1.0, wall_h - 0.75),
				beam_col, 0.65, true)
			var len := a.distance_to(b)
			var posts := maxi(2, int(round(len / 13.0)))
			var post_col := Color(timber_col)
			post_col.a = 0.24
			for i in range(posts + 1):
				var t := float(i) / float(posts)
				draw_line(_edge_point(a, b, t, 1.7), _edge_point(a, b, t, wall_h - 0.7),
					post_col, 0.5, true)

		# 主立面门窗：只在朝南程度最高的边上绘制，避免每个角度都堆满相同符号。
		var ma: Vector2 = main_edge["a"]
		var mb: Vector2 = main_edge["b"]
		var edge_len := ma.distance_to(mb)
		if wall_h * height_y >= 4.2 and edge_len >= 24.0:
			var door_w := minf(4.3, edge_len * 0.15)
			var dt := door_w / edge_len
			var door_top := 6.1
			_edge_quad(ma, mb, 0.5 - dt / 2.0, 0.5 + dt / 2.0, 0.15, door_top, opening_col)
			draw_line(_edge_point(ma, mb, 0.5 - dt / 2.0, 0.15), _edge_point(ma, mb, 0.5 - dt / 2.0, door_top), timber_col.lightened(0.06), 0.5, true)
			draw_line(_edge_point(ma, mb, 0.5 + dt / 2.0, 0.15), _edge_point(ma, mb, 0.5 + dt / 2.0, door_top), timber_col.lightened(0.06), 0.5, true)
			draw_line(_edge_point(ma, mb, 0.5 - dt / 2.0, door_top), _edge_point(ma, mb, 0.5 + dt / 2.0, door_top), timber_col.lightened(0.06), 0.55, true)

			var win_w := minf(3.1, edge_len * 0.11) / edge_len
			var win_z0 := 3.9
			var win_z1 := 6.25
			var win_mid := (win_z0 + win_z1) * 0.5
			var win_positions := [0.20, 0.80] if edge_len >= 31.0 else [0.78]
			for wt in win_positions:
				if abs(wt - 0.5) < dt * 0.9:
					continue
				_edge_quad(ma, mb, wt - win_w / 2.0, wt + win_w / 2.0, win_z0, win_z1, opening_col.lightened(0.05))
				draw_line(_edge_point(ma, mb, wt, win_z0), _edge_point(ma, mb, wt, win_z1), timber_col, 0.4, true)
				draw_line(_edge_point(ma, mb, wt - win_w / 2.0, win_mid), _edge_point(ma, mb, wt + win_w / 2.0, win_mid), timber_col, 0.4, true)

		# 山墙：屋脊沿长轴；若端墙/前后墙朝向南侧，则补三角墙面。
		var ridge_x := w >= d
		if ridge_x:
			for sx in [-1.0, 1.0]:
				if _world_normal(sx, 0.0).y > 0.03:
					_poly([
						_proj(sx * w / 2.0, -d / 2.0, wall_h - 0.2),
						_proj(sx * w / 2.0, d / 2.0, wall_h - 0.2),
						_proj(sx * w / 2.0, 0.0, wall_h + roof_h * 0.92),
					], side_col)
		else:
			for sy in [-1.0, 1.0]:
				if _world_normal(0.0, sy).y > 0.03:
					_poly([
						_proj(-w / 2.0, sy * d / 2.0, wall_h - 0.2),
						_proj(w / 2.0, sy * d / 2.0, wall_h - 0.2),
						_proj(0.0, sy * d / 2.0, wall_h + roof_h * 0.92),
					], wall_col)

		# 双坡屋顶与低对比瓦/木/草行线。
		var rw := w / 2.0 + eave
		var rd := d / 2.0 + eave
		var ridge_half := (w if ridge_x else d) * 0.46
		var z0 := wall_h + 0.15
		var zr := wall_h + roof_h
		var course_fs := [0.28, 0.52, 0.76]

		if ridge_x:
			var fl := _proj(-rw, rd, z0)
			var fr := _proj(rw, rd, z0)
			var bl := _proj(-rw, -rd, z0)
			var br := _proj(rw, -rd, z0)
			var rl := _proj(-ridge_half, 0.0, zr)
			var rr := _proj(ridge_half, 0.0, zr)
			_poly([fl, fr, rr, rl], roof_dark, roof_edge, 0.65)
			_poly([br, bl, rl, rr], roof_light, roof_edge, 0.65)
			for f in course_fs:
				draw_line(fl.lerp(rl, f), fr.lerp(rr, f), roof_line, 0.62, true)
				draw_line(bl.lerp(rl, f), br.lerp(rr, f), roof_line, 0.62, true)
			draw_line(rl, rr, roof_edge, 1.2, true)
			draw_line(rl + Vector2(0, -0.45), rr + Vector2(0, -0.45), ridge_col, 0.62, true)
		else:
			var lf := _proj(-rw, -rd, z0)
			var lb := _proj(-rw, rd, z0)
			var rf := _proj(rw, -rd, z0)
			var rb := _proj(rw, rd, z0)
			var rbottom := _proj(0.0, -ridge_half, zr)
			var rtop := _proj(0.0, ridge_half, zr)
			_poly([rf, rb, rtop, rbottom], roof_dark, roof_edge, 0.65)
			_poly([lb, lf, rbottom, rtop], roof_light, roof_edge, 0.65)
			for f in course_fs:
				draw_line(rf.lerp(rbottom, f), rb.lerp(rtop, f), roof_line, 0.62, true)
				draw_line(lf.lerp(rbottom, f), lb.lerp(rtop, f), roof_line, 0.62, true)
			draw_line(rbottom, rtop, roof_edge, 1.2, true)
			draw_line(rbottom + Vector2(-0.45, 0), rtop + Vector2(-0.45, 0), ridge_col, 0.62, true)

		# 少量烟囱轮廓变体：由房屋 index 确定性生成，避免每栋房屋完全同形。
		if variant % 3 == 0:
			var chimney_y_sign := 1.0 if _world_normal(0.0, 1.0).y > 0.0 else -1.0
			var chimney_x := (fmod(float(variant) * 7.31, 1.0) - 0.5) * w * 0.42
			var chimney_y := chimney_y_sign * d * 0.20
			var roof_surface_z: float = z0 + (zr - z0) * (1.0 - abs(chimney_y) / rd)
			var chimney_z0: float = roof_surface_z - 1.0
			var chimney_z1: float = zr + 2.4
			var chimney_w := 2.5
			var chimney_d := 2.0
			var c0 := Vector2(chimney_x - chimney_w / 2.0, chimney_y + chimney_d / 2.0)
			var c1 := Vector2(chimney_x + chimney_w / 2.0, chimney_y + chimney_d / 2.0)
			var c2 := Vector2(chimney_x + chimney_w / 2.0, chimney_y - chimney_d / 2.0)
			var c3 := Vector2(chimney_x - chimney_w / 2.0, chimney_y - chimney_d / 2.0)
			var chimney_edges := [
				{"a": c0, "b": c1, "n": Vector2(0, 1), "side": false},
				{"a": c1, "b": c2, "n": Vector2(1, 0), "side": true},
				{"a": c2, "b": c3, "n": Vector2(0, -1), "side": false},
				{"a": c3, "b": c0, "n": Vector2(-1, 0), "side": true},
			]
			for ce in chimney_edges:
				var cn: Vector2 = ce["n"]
				if _world_normal(cn.x, cn.y).y <= 0.03:
					continue
				var ca: Vector2 = ce["a"]
				var cb: Vector2 = ce["b"]
				var chimney_face: Color = stone_col.darkened(0.12) if ce["side"] else stone_col.darkened(0.04)
				_edge_quad(ca, cb, 0.0, 1.0, chimney_z0, chimney_z1, chimney_face)
			var cap_overhang := 0.35
			_poly([
				_proj(chimney_x - chimney_w / 2.0 - cap_overhang, chimney_y + chimney_d / 2.0 + cap_overhang, chimney_z1),
				_proj(chimney_x + chimney_w / 2.0 + cap_overhang, chimney_y + chimney_d / 2.0 + cap_overhang, chimney_z1),
				_proj(chimney_x + chimney_w / 2.0 + cap_overhang, chimney_y - chimney_d / 2.0 - cap_overhang, chimney_z1),
				_proj(chimney_x - chimney_w / 2.0 - cap_overhang, chimney_y - chimney_d / 2.0 - cap_overhang, chimney_z1),
			], roof_edge)

		# 附属坡屋：沿最可见立面的一侧外挑，形成低体量翼房/披屋剪影。
		# 只做绘制层附加体量，不改变 p2z10 的模拟 footprint、碰撞或布局 JSON。
		if (variant % 5 == 1 or variant % 5 == 3) and edge_len >= 30.0:
			var wing_t0: float = 0.05 if variant % 2 == 0 else 0.58
			var wing_t1: float = 0.42 if variant % 2 == 0 else 0.95
			var wing_width: float = edge_len * (wing_t1 - wing_t0)
			var wing_ext: float = 4.8 + fmod(float(variant) * 1.37, 1.4)
			var wing_inner_z: float = wall_h * 0.84
			var wing_outer_z: float = wall_h * 0.58
			var wn: Vector2 = main_edge["n"]
			var wing_tangent: Vector2 = (mb - ma).normalized()

			var wi0: Vector2 = ma.lerp(mb, wing_t0)
			var wi1: Vector2 = ma.lerp(mb, wing_t1)
			var wo0: Vector2 = wi0 + wn * wing_ext
			var wo1: Vector2 = wi1 + wn * wing_ext

			var wing_shadow := [
				_proj(wi0.x, wi0.y) + shadow_offset,
				_proj(wi1.x, wi1.y) + shadow_offset,
				_proj(wo1.x, wo1.y) + shadow_offset,
				_proj(wo0.x, wo0.y) + shadow_offset,
			]
			_poly(wing_shadow, Color(0.07, 0.052, 0.035, 0.13))

			var wing_is_side: bool = bool(main_edge["side"])
			var wing_wall_col: Color = side_col if wing_is_side else wall_col
			var wing_return_col: Color = wing_wall_col.darkened(0.10)

			# 两侧退回墙和外墙；屋面之后会盖住墙顶的轻微高差。
			_poly([
				_proj(wi0.x, wi0.y), _proj(wo0.x, wo0.y),
				_proj(wo0.x, wo0.y, wing_outer_z), _proj(wi0.x, wi0.y, wing_inner_z),
			], wing_return_col)
			_poly([
				_proj(wo1.x, wo1.y), _proj(wi1.x, wi1.y),
				_proj(wi1.x, wi1.y, wing_inner_z), _proj(wo1.x, wo1.y, wing_outer_z),
			], wing_return_col.darkened(0.04))
			_edge_quad(wo0, wo1, 0.0, 1.0, 0.0, wing_outer_z, wing_wall_col)
			_edge_quad(wo0, wo1, 0.0, 1.0, 0.0, 1.55, stone_col)
			var wing_beam_col := Color(timber_col)
			wing_beam_col.a = 0.30
			draw_line(_edge_point(wo0, wo1, 0.0, wing_outer_z - 0.55),
				_edge_point(wo0, wo1, 1.0, wing_outer_z - 0.55), wing_beam_col, 0.55, true)

			if wing_width >= 10.5:
				var wing_win_half: float = minf(1.35, wing_width * 0.16) / wing_width
				var wing_mid_t: float = 0.5
				_edge_quad(wo0, wo1, wing_mid_t - wing_win_half, wing_mid_t + wing_win_half,
					3.35, 5.35, opening_col.lightened(0.04))
				draw_line(_edge_point(wo0, wo1, wing_mid_t, 3.35),
					_edge_point(wo0, wo1, wing_mid_t, 5.35), timber_col, 0.38, true)

			# 单坡屋面：接主墙高处，向外降低并略微出檐。
			var roof_t_overhang: float = 0.35
			var roof_n_overhang: float = 0.45
			var ri0: Vector2 = wi0 - wing_tangent * roof_t_overhang
			var ri1: Vector2 = wi1 + wing_tangent * roof_t_overhang
			var ro0: Vector2 = wo0 + wn * roof_n_overhang - wing_tangent * roof_t_overhang
			var ro1: Vector2 = wo1 + wn * roof_n_overhang + wing_tangent * roof_t_overhang
			var wing_roof := [
				_proj(ri0.x, ri0.y, wing_inner_z),
				_proj(ri1.x, ri1.y, wing_inner_z),
				_proj(ro1.x, ro1.y, wing_outer_z),
				_proj(ro0.x, ro0.y, wing_outer_z),
			]
			_poly(wing_roof, roof_dark.lightened(0.03), roof_edge, 0.65)
			for f in [0.34, 0.67]:
				var l0 := _proj(ri0.x, ri0.y, wing_inner_z).lerp(_proj(ro0.x, ro0.y, wing_outer_z), f)
				var l1 := _proj(ri1.x, ri1.y, wing_inner_z).lerp(_proj(ro1.x, ro1.y, wing_outer_z), f)
				draw_line(l0, l1, roof_line, 0.58, true)
			draw_line(_proj(ro0.x, ro0.y, wing_outer_z), _proj(ro1.x, ro1.y, wing_outer_z),
				roof_edge, 1.05, true)

