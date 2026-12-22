extends Node2D
# p2z31: sun-driven engine shadows + water-mask clipping + overlap soft cap.
# Builds on p2z30 (one global sun -> all sprites + hero houses in Godot).
# New in p2z31 (both were listed as gaps in p2z30):
#   1) Water-mask cutting: shadows are clipped by an aligned water mask so they do not darken water.
#   2) Overlap soft cap: all shadows render as additive coverage into one offscreen SubViewport; the
#      composite shader applies one monotonic soft cap (never multiply-darkens into black) and one
#      shared tint, replacing per-layer blend_mul stacking.
# Modes rendered for comparison on a synthetic pond/river test backdrop (NOT an art asset):
#   - naive-afternoon  : p2z30 pipeline (per-layer blend_mul, no water cut, no overlap cap)
#   - unified-wateroff : additive buffer + soft cap, water cut disabled
#   - unified-afternoon: additive buffer + soft cap + water cut (CANDIDATE)
#   - unified-evening  : same unified pipeline under a low sun (az14 elev44)
# CANDIDATE probe only; not an approved asset.

const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const P2Z29_TEX := "res://../godot-harness-p2z29-hero-engine-shadow/textures/"
const P2Z30_SHADERS := "res://../godot-harness-p2z30-sun-shadow/"
const VIEW := 1024
const GROUND_Y := 0.766044
const CAL_K := 0.90
const BASE_K := 0.653
const HOUSE_K := 0.21
const ANCHOR_TEX := Vector2(768.0, 1002.0)
const TEX_HALF := Vector2(768.0, 768.0)
const PX_PER_UNIT_AT_K1 := 21.6
const HOUSE_HALF_SIZE := Vector2(17.0, 12.0)
const HOUSE_CONTACT_LEN := 3.6
const HOUSE_CAST_LEN := 10.2

const SUNS := {
	"afternoon": {"az": 27.0, "elev": 54.0},
	"evening": {"az": 14.0, "elev": 44.0},
}

const TREE_TINT := Vector3(0.44, 0.49, 0.55)
const HOUSE_TINT := Vector3(0.46, 0.43, 0.40)
const UNIFIED_TINT := Vector3(0.43, 0.47, 0.50)

const SPRITES := [
	# dense overlapping cluster
	{"name": "cluster-forest", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(225, 345), "scale": 1.10, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "cluster-broadleaf-b1", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(335, 335), "scale": 1.05, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "cluster-broadleaf-c1", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(395, 370), "scale": 1.00, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "cluster-broadleaf-b2", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(300, 420), "scale": 0.95, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "cluster-conifer-a1", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(460, 345), "scale": 1.00, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	# waterside casters (shadows fall toward / into the river)
	{"name": "river-broadleaf-c1", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(725, 300), "scale": 1.05, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "river-conifer-a1", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(700, 470), "scale": 1.00, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "river-broadleaf-b1", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(690, 575), "scale": 1.05, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "river-bush-e1", "file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "pos": Vector2(690, 420), "scale": 1.25, "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	{"name": "rock-scree-b1", "file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "pos": Vector2(620, 650), "scale": 1.00, "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03},
	# pond bank caster (shadow crosses into the lower pond)
	{"name": "pond-broadleaf-c1", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(232, 838), "scale": 1.00, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
]

const HOUSES := [
	{"slug": "plaster-tile", "root": Vector2(292, 762)},
	{"slug": "timber-thatch", "root": Vector2(712, 742)},
]

# dedicated overlap stress group: 3 forest clusters + 3 broadleaf trees packed along the light direction
const OVERLAP_SPRITES := [
	{"name": "ov-forest-1", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(285, 345), "scale": 1.00, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "ov-forest-2", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(310, 353), "scale": 1.00, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "ov-forest-3", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(335, 361), "scale": 1.00, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "ov-broadleaf-1", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(470, 390), "scale": 1.10, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "ov-broadleaf-2", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(494, 396), "scale": 1.10, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "ov-broadleaf-3", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(518, 402), "scale": 1.10, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
]

var coverage_sprite_shader: Shader
var coverage_hero_shader: Shader
var composite_shader: Shader
var naive_sprite_shader: Shader
var naive_hero_shader: Shader
var shadow_buf_tex: Texture2D

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	coverage_sprite_shader = load("res://sprite_shadow_coverage.gdshader")
	coverage_hero_shader = load("res://hero_shadow_coverage.gdshader")
	composite_shader = load("res://shadow_composite.gdshader")
	naive_sprite_shader = _load_shader_source(P2Z30_SHADERS + "sprite_sun_shadow.gdshader")
	naive_hero_shader = _load_shader_source(P2Z30_SHADERS + "hero_sun_shadow.gdshader")

	await _shot("naive", "afternoon", "p2z31-naive-afternoon.png")
	await _shot("unified", "afternoon", "p2z31-unified-afternoon-wateroff.png", false)
	await _shot("unified", "afternoon", "p2z31-unified-afternoon.png", true)
	await _shot("unified", "evening", "p2z31-unified-evening.png", true)
	await _shot_overlap("naive", "p2z31-overlap-naive.png")
	await _shot_overlap("unified", "p2z31-overlap-unified.png")
	print("[p2z31] done")
	get_tree().quit()

func _shot_overlap(mode: String, fname: String) -> void:
	await _clear()
	var sun := _sun_params("afternoon")
	_add_backdrop()
	if mode == "naive":
		for info in OVERLAP_SPRITES:
			_add_sprite(info, sun, "naive", self)
		for c in get_children():
			if c is ColorRect:
				c.z_index = 1
	else:
		var sv := _make_shadow_viewport()
		for info in OVERLAP_SPRITES:
			_add_sprite(info, sun, "unified", sv)
		_add_composite(sv, true)
	await _capture(fname)

func _make_shadow_viewport() -> SubViewport:
	var sv := SubViewport.new()
	sv.size = Vector2i(VIEW, VIEW)
	sv.transparent_bg = true
	sv.disable_3d = true
	sv.gui_disable_input = true
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	if "use_hdr_2d" in sv:
		sv.use_hdr_2d = true
	add_child(sv)
	return sv

func _add_composite(sv: SubViewport, water_cut: bool) -> void:
	var comp := ColorRect.new()
	comp.position = Vector2.ZERO
	comp.size = Vector2(VIEW, VIEW)
	comp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cmat := ShaderMaterial.new()
	cmat.shader = composite_shader
	cmat.set_shader_parameter("shadow_buf", sv.get_texture())
	cmat.set_shader_parameter("water_mask", _load_tex(_local_abs("water_mask_1024.png")))
	cmat.set_shader_parameter("rect_size", Vector2(VIEW, VIEW))
	cmat.set_shader_parameter("apply_water_cut", water_cut)
	cmat.set_shader_parameter("soft_knee", 0.86)
	cmat.set_shader_parameter("soft_ceil", 0.92)
	cmat.set_shader_parameter("soft_len", 0.50)
	cmat.set_shader_parameter("strength", 1.0)
	cmat.set_shader_parameter("tint", UNIFIED_TINT)
	comp.material = cmat
	comp.z_index = 1
	add_child(comp)

func _load_shader_source(res_path: String) -> Shader:
	var sh := Shader.new()
	sh.code = FileAccess.get_file_as_string(ProjectSettings.globalize_path(res_path))
	return sh

func _sun_params(key: String) -> Dictionary:
	var az: float = deg_to_rad(float(SUNS[key]["az"]))
	var el: float = deg_to_rad(float(SUNS[key]["elev"]))
	var dir := Vector2(cos(az), sin(az))
	var k_per_h: float = CAL_K / tan(el)
	var shear := Vector2(dir.x, dir.y * GROUND_Y) * k_per_h
	var len_scale: float = k_per_h / BASE_K
	return {
		"az": SUNS[key]["az"], "elev": SUNS[key]["elev"], "dir": dir, "k": k_per_h,
		"shear": shear, "len_scale": len_scale,
		"contact_len": HOUSE_CONTACT_LEN * len_scale, "cast_len": HOUSE_CAST_LEN * len_scale,
	}

func _load_tex(abs_path: String) -> ImageTexture:
	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty():
		push_error("load failed: " + abs_path)
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	var compiled := ImageTexture.create_from_image(img)
	compiled.set_meta("img_size", img.get_size())
	return compiled

func _local_abs(name: String) -> String:
	return ProjectSettings.globalize_path(TEX_DIR + name)

func _p2z29_abs(name: String) -> String:
	return ProjectSettings.globalize_path(P2Z29_TEX + name)

func _alpha_bbox(img: Image) -> Rect2i:
	var minx := img.get_width()
	var miny := img.get_height()
	var maxx := -1
	var maxy := -1
	for y in img.get_height():
		for x in img.get_width():
			if img.get_pixel(x, y).a > 0.35:
				if x < minx: minx = x
				if x > maxx: maxx = x
				if y < miny: miny = y
				if y > maxy: maxy = y
	return Rect2i(minx, miny, maxx - minx + 1, maxy - miny + 1)

func _clear() -> void:
	for c in get_children():
		c.queue_free()
	shadow_buf_tex = null
	await get_tree().process_frame

func _add_backdrop() -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(_local_abs("backdrop_pond_1024.png"))
	sp.centered = false
	sp.position = Vector2.ZERO
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	add_child(sp)

func _make_shadow_rect(shader: Shader, layer_host: Node) -> ColorRect:
	var cr := ColorRect.new()
	cr.position = Vector2.ZERO
	cr.size = Vector2(VIEW, VIEW)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = shader
	cr.material = mat
	layer_host.add_child(cr)
	return cr

func _add_sprite(info: Dictionary, sun: Dictionary, mode: String, layer_host: Node) -> void:
	var abs_path := _local_abs(String(info["file"]))
	var tex := _load_tex(abs_path)
	if tex == null:
		return
	var raw := Image.load_from_file(abs_path)
	var ts := Vector2(tex.get_meta("img_size"))
	var bbox := _alpha_bbox(raw)
	var crown_px: float = float(bbox.size.x)
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var root_px: Vector2 = info["pos"]
	var sc: float = info["scale"]

	var cr: ColorRect
	var mat: ShaderMaterial
	if mode == "naive":
		cr = _make_shadow_rect(naive_sprite_shader, layer_host)
		mat = cr.material as ShaderMaterial
		mat.set_shader_parameter("tint", TREE_TINT)
	else:
		cr = _make_shadow_rect(coverage_sprite_shader, layer_host)
		mat = cr.material as ShaderMaterial
	mat.set_shader_parameter("sprite_tex", tex)
	mat.set_shader_parameter("rect_size", Vector2(VIEW, VIEW))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("scale", sc)
	mat.set_shader_parameter("tex_size", ts)
	mat.set_shader_parameter("root_canvas", root_canvas)
	mat.set_shader_parameter("shear", sun["shear"])
	mat.set_shader_parameter("squash_y", 0.72)
	mat.set_shader_parameter("crown_px", crown_px)
	mat.set_shader_parameter("cx_f", info["cx_f"])
	mat.set_shader_parameter("cy_f", info["cy_f"])
	mat.set_shader_parameter("sigma_f", info["sigma_f"])
	mat.set_shader_parameter("taper", info["taper"])
	mat.set_shader_parameter("strength", info["strength"])
	mat.set_shader_parameter("flip_x", false)

	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.position = root_px - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _add_house(info: Dictionary, sun: Dictionary, mode: String, layer_host: Node) -> void:
	var root_px: Vector2 = info["root"]
	var k := HOUSE_K
	var cr: ColorRect
	var mat: ShaderMaterial
	if mode == "naive":
		cr = _make_shadow_rect(naive_hero_shader, layer_host)
		mat = cr.material as ShaderMaterial
		mat.set_shader_parameter("tint", HOUSE_TINT)
		mat.set_shader_parameter("strength", 0.95)
		mat.set_shader_parameter("cast_level", 0.74)
	else:
		cr = _make_shadow_rect(coverage_hero_shader, layer_host)
		mat = cr.material as ShaderMaterial
	mat.set_shader_parameter("rect_size", Vector2(VIEW, VIEW))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", k * PX_PER_UNIT_AT_K1)
	mat.set_shader_parameter("yaw", 0.45)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("sun_dir", sun["dir"])
	mat.set_shader_parameter("contact_len", sun["contact_len"])
	mat.set_shader_parameter("cast_len", sun["cast_len"])
	if mode == "unified":
		mat.set_shader_parameter("strength", 0.95)
		mat.set_shader_parameter("cast_level", 0.74)

	var sp := Sprite2D.new()
	var tex := _load_tex(_p2z29_abs("hero-shadowless-%s.png" % String(info["slug"])))
	if tex == null:
		return
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(k, k)
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * k
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _capture(fname: String) -> void:
	for i in 10:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))
	print("[shot] %s %dx%d" % [fname, img.get_width(), img.get_height()])

func _shot(mode: String, sun_key: String, fname: String, water_cut: bool = true) -> void:
	await _clear()
	var sun := _sun_params(sun_key)
	_add_backdrop()
	if mode == "naive":
		for info in SPRITES:
			_add_sprite(info, sun, "naive", self)
		for h in HOUSES:
			_add_house(h, sun, "naive", self)
		for c in get_children():
			if c is ColorRect:
				c.z_index = 1
	else:
		var sv := _make_shadow_viewport()
		for info in SPRITES:
			_add_sprite(info, sun, "unified", sv)
		for h in HOUSES:
			_add_house(h, sun, "unified", sv)
		_add_composite(sv, water_cut)
	await _capture(fname)