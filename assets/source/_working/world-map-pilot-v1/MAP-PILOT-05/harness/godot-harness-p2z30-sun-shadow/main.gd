extends Node2D
# p2z30: unified sun-driven engine shadow probe.
# Purpose: prove that ALL map shadows (trees, forest clusters, bushes, rocks, hero houses) can be drawn
# procedurally in Godot from ONE shared sun parameter (azimuth on ground + elevation), with no pre-baked
# shadow textures and no offline shadow projection.
# - sprite_sun_shadow.gdshader samples the sprite's own alpha and projects it on the fly.
# - hero_sun_shadow.gdshader draws the hero-house footprint SDF cast/contact layers along the same sun_dir.
# Three sun settings are rendered over the same gapless scene:
#   afternoon (az 27, elev 54)  = baseline close to the earlier tree-shadow direction (kx 0.62, ky 0.21)
#   noon      (az 65, elev 72)  = short shadows, light steeper from upper-left
#   evening   (az 10, elev 38)  = long low shadows almost horizontal to the right
# CANDIDATE probe only; not an approved asset, not integrated into the game repository.

const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const P2Z29_TEX := "res://../godot-harness-p2z29-hero-engine-shadow/textures/"
const VIEW := 1024
const GROUND_Y := 0.766044     # cos(40 deg) ground squash shared with building convention
const CAL_K := 0.90            # shadow length per sprite height = CAL_K * cot(elevation)
const BASE_K := 0.653          # baseline per-height shear at elev 54 (matches old kx0.62/ky0.21 magnitude)
const HOUSE_K := 0.21
const ANCHOR_TEX := Vector2(768.0, 1002.0)
const TEX_HALF := Vector2(768.0, 768.0)
const PX_PER_UNIT_AT_K1 := 21.6
const HOUSE_HALF_SIZE := Vector2(17.0, 12.0)
const HOUSE_CONTACT_LEN := 3.6
const HOUSE_CAST_LEN := 10.2

const SUNS := {
	"afternoon": {"az": 27.0, "elev": 54.0, "label": "afternoon az27 elev54"},
	"noon": {"az": 65.0, "elev": 72.0, "label": "noon az65 elev72"},
	"evening": {"az": 14.0, "elev": 44.0, "label": "evening az14 elev44"},
}

const TREE_TINT := Vector3(0.44, 0.49, 0.55)
const HOUSE_TINT := Vector3(0.46, 0.43, 0.40)

const SPRITES := [
	{"name": "forest-cluster", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(205, 345), "scale": 1.10, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10, "tint": TREE_TINT},
	{"name": "broadleaf-b", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(455, 345), "scale": 1.05, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10, "tint": TREE_TINT},
	{"name": "broadleaf-c", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(590, 325), "scale": 1.00, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10, "tint": TREE_TINT},
	{"name": "conifer-a", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(800, 350), "scale": 1.05, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10, "tint": TREE_TINT},
	{"name": "bush-e", "file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "pos": Vector2(410, 495), "scale": 1.25, "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03, "tint": TREE_TINT},
	{"name": "rock-scree-b", "file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "pos": Vector2(795, 495), "scale": 1.00, "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03, "tint": TREE_TINT},
]

const HOUSES := [
	{"slug": "plaster-tile", "root": Vector2(360, 795)},
	{"slug": "timber-thatch", "root": Vector2(705, 795)},
]

var sprite_shader: Shader
var hero_shader: Shader

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	sprite_shader = load("res://sprite_sun_shadow.gdshader")
	hero_shader = load("res://hero_sun_shadow.gdshader")
	var param_log := {}
	for key in ["afternoon", "noon", "evening"]:
		var sun := _sun_params(key)
		param_log[key] = {
			"azimuth_deg": sun["az"], "elevation_deg": sun["elev"],
			"sun_dir_ground": [snappedf(sun["dir"].x, 0.001), snappedf(sun["dir"].y, 0.001)],
			"sprite_shear": [snappedf(sun["shear"].x, 0.001), snappedf(sun["shear"].y, 0.001)],
			"house_contact_len": snappedf(sun["contact_len"], 0.01),
			"house_cast_len": snappedf(sun["cast_len"], 0.01),
		}
		await _shot_scene(key, sun)
	var f := FileAccess.open(OUT_DIR + "p2z30-sun-params.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(param_log, "  "))
	f.close()
	print("[p2z30] done")
	get_tree().quit()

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
	var size := img.get_size()
	var compiled := ImageTexture.create_from_image(img)
	compiled.set_meta("img_size", size)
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
	await get_tree().process_frame

func _add_backdrop() -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(ProjectSettings.globalize_path("res://../../M1-SOURCE-LIB/validation/grass-surfacecurve-clean-seamless-1024-v2.png"))
	sp.centered = false
	sp.position = Vector2.ZERO
	sp.scale = Vector2(1.0, 1.0)
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	add_child(sp)

func _add_sprite(info: Dictionary, sun: Dictionary) -> void:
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

	# 1) engine shadow layer (z=1) driven by the shared sun
	var cr := ColorRect.new()
	cr.position = Vector2.ZERO
	cr.size = Vector2(VIEW, VIEW)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = sprite_shader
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
	mat.set_shader_parameter("tint", info["tint"])
	mat.set_shader_parameter("flip_x", false)
	cr.material = mat
	cr.z_index = 1
	add_child(cr)

	# 2) sprite itself (z=2), anchored so its ground root lands on root_px
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.position = root_px - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _add_house(info: Dictionary, sun: Dictionary) -> void:
	var root_px: Vector2 = info["root"]
	var k := HOUSE_K
	var cr := ColorRect.new()
	cr.position = Vector2.ZERO
	cr.size = Vector2(VIEW, VIEW)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = hero_shader
	mat.set_shader_parameter("rect_size", Vector2(VIEW, VIEW))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", k * PX_PER_UNIT_AT_K1)
	mat.set_shader_parameter("yaw", 0.45)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("sun_dir", sun["dir"])
	mat.set_shader_parameter("contact_len", sun["contact_len"])
	mat.set_shader_parameter("cast_len", sun["cast_len"])
	mat.set_shader_parameter("strength", 0.95)
	mat.set_shader_parameter("cast_level", 0.74)
	mat.set_shader_parameter("tint", HOUSE_TINT)
	cr.material = mat
	cr.z_index = 1
	add_child(cr)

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

func _shot_scene(key: String, sun: Dictionary) -> void:
	await _clear()
	_add_backdrop()
	for info in SPRITES:
		_add_sprite(info, sun)
	for h in HOUSES:
		_add_house(h, sun)
	await _capture("p2z30-sun-%s.png" % key)