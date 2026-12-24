extends Node2D
# p2z35 CANDIDATE: unified 2D sun-shadow pipeline with dynamic per-caster bounding boxes.
# - Accumulates sprite + house shadow coverage additively into an offscreen SubViewport (p2z31 math).
# - Every caster's shadow ColorRect is sized to the exact conservative projected support of its
#   coverage function for the CURRENT sun (az/elev), sprite scale and flip; set_sun() recomputes
#   uniforms + rects for all casters.
# - On-demand mode: SubViewport renders only when the sun/objects change (UPDATE_ONCE), otherwise
#   it stays asleep and only the single composite pass runs.
# - use_bbox=false switches to full-screen reference quads for pixel-equivalence testing.
# Probe / candidate module. Not an approved asset.

const SPRITE_DYN: Shader = preload("res://sprite_shadow_coverage_dyn.gdshader")
const SPRITE_FULL: Shader = preload("res://sprite_shadow_coverage_full.gdshader")
const HERO_DYN: Shader = preload("res://hero_shadow_coverage_dyn.gdshader")
const HERO_FULL: Shader = preload("res://hero_shadow_coverage_full.gdshader")
const COMPOSITE: Shader = preload("res://shadow_composite.gdshader")

const GROUND_Y := 0.766044
const CAL_K := 0.90
const BASE_K := 0.653
const PX_PER_UNIT_AT_K1 := 21.6
const HOUSE_K := 0.03022
const HOUSE_HALF_SIZE := Vector2(17.0, 12.0)
const HOUSE_CONTACT_LEN := 3.6
const HOUSE_CAST_LEN := 10.2
const HOUSE_YAW := 0.45
const HOUSE_INFLATE_CONTACT := 0.9
const HOUSE_INFLATE_CAST := 0.3
const HOUSE_FEATHER := 2.8
const SQUASH_Y := 0.72
const UNIFIED_TINT := Vector3(0.43, 0.47, 0.50)
const MIN_ELEV_DEG := 8.0

var view_w := 1024.0
var view_h := 576.0
var use_bbox := true
var ondemand := true
var water_cut := true
var casters: Array = []
var sv: SubViewport
var comp: ColorRect
var comp_mat: ShaderMaterial
var tex_cache: Dictionary = {}
var bbox_cache: Dictionary = {}
var sun_az := 27.0
var sun_elev := 54.0
var sun_dir := Vector2(cos(deg_to_rad(27.0)), sin(deg_to_rad(27.0)))
var shear := Vector2(0.583, 0.227)
var len_scale := 1.0
var total_rect_area_px := 0.0

func configure(p_view: Vector2i, p_use_bbox: bool, p_ondemand: bool, p_water_cut: bool, p_water_mask_path: String) -> void:
	view_w = float(p_view.x)
	view_h = float(p_view.y)
	use_bbox = p_use_bbox
	ondemand = p_ondemand and use_bbox
	water_cut = p_water_cut
	sv = SubViewport.new()
	sv.size = p_view
	sv.transparent_bg = true
	sv.disable_3d = true
	sv.gui_disable_input = true
	sv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if "use_hdr_2d" in sv:
		sv.use_hdr_2d = true
	add_child(sv)

	comp = ColorRect.new()
	comp.position = Vector2.ZERO
	comp.size = Vector2(view_w, view_h)
	comp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	comp_mat = ShaderMaterial.new()
	comp_mat.shader = COMPOSITE
	comp_mat.set_shader_parameter("shadow_buf", sv.get_texture())
	if p_water_mask_path != "":
		comp_mat.set_shader_parameter("water_mask", _load_tex(p_water_mask_path))
	comp_mat.set_shader_parameter("rect_size", Vector2(view_w, view_h))
	comp_mat.set_shader_parameter("apply_water_cut", water_cut)
	comp_mat.set_shader_parameter("soft_knee", 0.86)
	comp_mat.set_shader_parameter("soft_ceil", 0.92)
	comp_mat.set_shader_parameter("soft_len", 0.50)
	comp_mat.set_shader_parameter("strength", 1.0)
	comp_mat.set_shader_parameter("tint", UNIFIED_TINT)
	comp.material = comp_mat
	comp.z_index = 1
	add_child(comp)

func _load_tex(abs_path: String) -> ImageTexture:
	if tex_cache.has(abs_path):
		return tex_cache[abs_path]
	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty():
		push_error("load failed: " + abs_path)
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	var tex := ImageTexture.create_from_image(img)
	tex.set_meta("img_size", img.get_size())
	tex_cache[abs_path] = tex
	return tex

func _alpha_support_bbox(img: Image) -> Rect2i:
	var minx := img.get_width()
	var miny := img.get_height()
	var maxx := -1
	var maxy := -1
	for y in img.get_height():
		for x in img.get_width():
			if img.get_pixel(x, y).a > 0.002:
				if x < minx: minx = x
				if x > maxx: maxx = x
				if y < miny: miny = y
				if y > maxy: maxy = y
	if maxx < 0:
		return Rect2i(0, 0, 1, 1)
	return Rect2i(minx, miny, maxx - minx + 1, maxy - miny + 1)

func _new_rect(sh: Shader) -> Array:
	var cr := ColorRect.new()
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cr.position = Vector2.ZERO
	cr.size = Vector2(view_w, view_h)
	var mat := ShaderMaterial.new()
	mat.shader = sh
	cr.material = mat
	sv.add_child(cr)
	return [cr, mat]

func add_sprite(info: Dictionary, abs_tex_path: String) -> void:
	var tex := _load_tex(abs_tex_path)
	if tex == null:
		return
	var bb: Rect2i
	if bbox_cache.has(abs_tex_path):
		bb = bbox_cache[abs_tex_path]
	else:
		var raw := Image.load_from_file(abs_tex_path)
		if raw.get_format() != Image.FORMAT_RGBA8:
			raw.convert(Image.FORMAT_RGBA8)
		bb = _alpha_support_bbox(raw)
		bbox_cache[abs_tex_path] = bb
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var root_px: Vector2 = info["pos"]
	var sc: float = info["scale"]
	var crown: float = float(bb.size.x)
	var flip: bool = bool(info.get("flip_x", false))
	var pair := _new_rect(SPRITE_DYN if use_bbox else SPRITE_FULL)
	var cr := pair[0] as ColorRect
	var mat := pair[1] as ShaderMaterial
	mat.set_shader_parameter("sprite_tex", tex)
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("scale", sc)
	mat.set_shader_parameter("tex_size", ts)
	mat.set_shader_parameter("root_canvas", root_canvas)
	mat.set_shader_parameter("squash_y", SQUASH_Y)
	mat.set_shader_parameter("crown_px", crown)
	mat.set_shader_parameter("cx_f", info["cx_f"])
	mat.set_shader_parameter("cy_f", info["cy_f"])
	mat.set_shader_parameter("sigma_f", info["sigma_f"])
	mat.set_shader_parameter("taper", info["taper"])
	mat.set_shader_parameter("strength", info["strength"])
	mat.set_shader_parameter("flip_x", flip)
	# alpha support in texture-pixel coordinates, expanded by 1 px for bilinear edge support
	# q = silhouette offset from root_canvas; valid when root_canvas + q stays inside the texture
	var qx0: float = maxf(-root_canvas.x, float(bb.position.x) - 1.0 - root_canvas.x)
	var qx1: float = minf(ts.x - root_canvas.x, float(bb.position.x + bb.size.x) + 1.0 - root_canvas.x)
	var qy0: float = maxf(-root_canvas.y, float(bb.position.y) - 1.0 - root_canvas.y)
	var qy1: float = minf(ts.y - root_canvas.y, float(bb.position.y + bb.size.y) + 1.0 - root_canvas.y)
	var c := Vector2(float(info["cx_f"]), float(info["cy_f"])) * crown
	var r: float = maxf(float(info["sigma_f"]) * crown, 0.6)
	casters.append({
		"kind": "sprite", "cr": cr, "mat": mat, "root": root_px, "scale": sc,
		"c": c, "r": r, "qx0": qx0, "qx1": qx1, "qy0": qy0, "qy1": qy1, "flip": flip,
	})

func add_house(root_px: Vector2) -> void:
	var pair := _new_rect(HERO_DYN if use_bbox else HERO_FULL)
	var cr := pair[0] as ColorRect
	var mat := pair[1] as ShaderMaterial
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", HOUSE_K * PX_PER_UNIT_AT_K1)
	mat.set_shader_parameter("yaw", HOUSE_YAW)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("strength", 0.95)
	mat.set_shader_parameter("cast_level", 0.74)
	casters.append({"kind": "house", "cr": cr, "mat": mat, "root": root_px})

func _house_bbox(root_px: Vector2) -> Rect2:
	var ppu := HOUSE_K * PX_PER_UNIT_AT_K1
	var c_yaw := cos(HOUSE_YAW)
	var s_yaw := sin(HOUSE_YAW)
	var margin: float = HOUSE_FEATHER * 1.345 + 1.0
	var gmin := Vector2(INF, INF)
	var gmax := Vector2(-INF, -INF)
	var layers: Array = [
		[HOUSE_CONTACT_LEN, HOUSE_INFLATE_CONTACT],
		[HOUSE_CAST_LEN, HOUSE_INFLATE_CAST],
	]
	for layer in layers:
		var off: Vector2 = sun_dir * (float(layer[0]) * len_scale)
		var hx: float = HOUSE_HALF_SIZE.x + float(layer[1])
		var hy: float = HOUSE_HALF_SIZE.y + float(layer[1])
		var ax: float = absf(hx * c_yaw) + absf(hy * s_yaw)
		var ay: float = absf(hx * s_yaw) + absf(hy * c_yaw)
		gmin.x = minf(gmin.x, off.x - ax - margin)
		gmin.y = minf(gmin.y, off.y - ay - margin)
		gmax.x = maxf(gmax.x, off.x + ax + margin)
		gmax.y = maxf(gmax.y, off.y + ay + margin)
	var p0 := Vector2(root_px.x + gmin.x * ppu, root_px.y + gmin.y * GROUND_Y * ppu)
	var p1 := Vector2(root_px.x + gmax.x * ppu, root_px.y + gmax.y * GROUND_Y * ppu)
	return Rect2(p0, p1 - p0)

func _sprite_bbox(c: Dictionary) -> Rect2:
	# shader: screen -> g_raw=(screen-root)/scale; g=g_raw-c; samples silhouette at g+delta, |delta|<=r
	# silhouette: uy=(g.y+d.y)/denom in [qy0,qy1]; ux=sign*((g.x+d.x)+shear.x*uy) in [qx0,qx1]
	var sh_x: float = shear.x
	var denom: float = maxf(SQUASH_Y - shear.y, 0.08)
	var qx0: float = c["qx0"]
	var qx1: float = c["qx1"]
	var qy0: float = c["qy0"]
	var qy1: float = c["qy1"]
	var r: float = c["r"]
	var s_min: float = minf(-sh_x * qy0, -sh_x * qy1)
	var s_max: float = maxf(-sh_x * qy0, -sh_x * qy1)
	var gx0: float
	var gx1: float
	if bool(c["flip"]):
		gx0 = -qx1 - r + s_min
		gx1 = -qx0 + r + s_max
	else:
		gx0 = qx0 - r + s_min
		gx1 = qx1 + r + s_max
	var gy0: float = qy0 * denom - r
	var gy1: float = qy1 * denom + r
	var cc: Vector2 = c["c"]
	var gmin := Vector2(gx0, gy0) + cc
	var gmax := Vector2(gx1, gy1) + cc
	var root_px: Vector2 = c["root"]
	var sc: float = c["scale"]
	return Rect2(root_px + gmin * sc, (gmax - gmin) * sc)

func _crop_rect(rect: Rect2) -> Rect2:
	var x0: float = clampf(floorf(rect.position.x) - 2.0, 0.0, view_w)
	var y0: float = clampf(floorf(rect.position.y) - 2.0, 0.0, view_h)
	var x1: float = clampf(ceilf(rect.end.x) + 2.0, 0.0, view_w)
	var y1: float = clampf(ceilf(rect.end.y) + 2.0, 0.0, view_h)
	if x1 <= x0 or y1 <= y0:
		return Rect2(0, 0, 0, 0)
	return Rect2(x0, y0, x1 - x0, y1 - y0)

func _apply_rect(c: Dictionary, rect: Rect2) -> void:
	var cr := c["cr"] as ColorRect
	var mat := c["mat"] as ShaderMaterial
	if not use_bbox:
		cr.visible = true
		cr.position = Vector2.ZERO
		cr.size = Vector2(view_w, view_h)
		mat.set_shader_parameter("rect_size", Vector2(view_w, view_h))
		return
	if rect.size.x <= 0.0 or rect.size.y <= 0.0:
		cr.visible = false
		cr.position = Vector2.ZERO
		cr.size = Vector2.ZERO
		return
	cr.visible = true
	cr.position = rect.position
	cr.size = rect.size
	mat.set_shader_parameter("quad_origin", rect.position)
	mat.set_shader_parameter("rect_size", rect.size)

func set_sun(az_deg: float, elev_deg: float) -> void:
	sun_az = az_deg
	sun_elev = elev_deg
	var azr: float = deg_to_rad(az_deg)
	var elr: float = deg_to_rad(maxf(elev_deg, MIN_ELEV_DEG))
	sun_dir = Vector2(cos(azr), sin(azr))
	var k_per_h: float = CAL_K / tan(elr)
	shear = Vector2(sun_dir.x, sun_dir.y * GROUND_Y) * k_per_h
	len_scale = k_per_h / BASE_K
	var area := 0.0
	for c in casters:
		var mat := c["mat"] as ShaderMaterial
		if String(c["kind"]) == "sprite":
			mat.set_shader_parameter("shear", shear)
			if use_bbox:
				_apply_rect(c, _crop_rect(_sprite_bbox(c)))
			else:
				_apply_rect(c, Rect2(0, 0, view_w, view_h))
		else:
			mat.set_shader_parameter("sun_dir", sun_dir)
			mat.set_shader_parameter("contact_len", HOUSE_CONTACT_LEN * len_scale)
			mat.set_shader_parameter("cast_len", HOUSE_CAST_LEN * len_scale)
			if use_bbox:
				_apply_rect(c, _crop_rect(_house_bbox(c["root"])))
			else:
				_apply_rect(c, Rect2(0, 0, view_w, view_h))
		if use_bbox:
			var cr := c["cr"] as ColorRect
			if cr.visible:
				area += cr.size.x * cr.size.y
		else:
			area += view_w * view_h
	total_rect_area_px = area
	if ondemand:
		sv.render_target_update_mode = SubViewport.UPDATE_ONCE
	else:
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS

func mark_dirty() -> void:
	if ondemand:
		sv.render_target_update_mode = SubViewport.UPDATE_ONCE

func get_stats() -> Dictionary:
	return {
		"casters": casters.size(),
		"shadow_quad_area_px": int(round(total_rect_area_px)),
		"shadow_quad_area_mpx": snapped(total_rect_area_px / 1000000.0, 0.001),
		"sun_az": sun_az, "sun_elev": sun_elev,
		"shear": shear, "len_scale": snapped(len_scale, 0.001),
		"use_bbox": use_bbox, "ondemand": ondemand,
	}