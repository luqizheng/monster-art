extends Node2D
# MONSTER world-map runtime sun-shadow module (CANDIDATE, v6.1 / package of p2z39 pipeline v6).
# Self-contained Godot 4.8 runtime component: all ground shadows of world-map sprites/houses are
# drawn procedurally from one sun parameter set (azimuth/elevation), never baked in sprites.
# Capabilities:
#  - exact sun-driven per-caster bbox + on-demand SubViewport (UPDATE_ONCE) coverage buffer
#  - single-pass composite: soft overlap ceiling, unified tint, world-space water mask cut
#  - world camera (top-left + zoom) + 512px spatial grid + viewport culling
#  - lazy per-caster sun uniforms (set_sun refreshes rect/grid for all, writes uniforms for visible)
#  - dynamic add / remove caster + incremental move/scale/flip
#  - debug verification helpers (get_visible_ids / bruteforce_visible_ids / count_visible_mismatch)
# Setup: copy this folder to res://sun_shadow/ (shader preload paths below assume that location).
# use_bbox=false / *_full.gdshader are probe-only full-screen reference paths for pixel diff.
# STATUS: CANDIDATE — parameter values not yet approved by human art review; see README.md.

const SPRITE_DYN: Shader = preload("res://sun_shadow/sprite_shadow_coverage_dyn.gdshader")
const SPRITE_FULL: Shader = preload("res://sun_shadow/sprite_shadow_coverage_full.gdshader")
const HERO_DYN: Shader = preload("res://sun_shadow/hero_shadow_coverage_dyn.gdshader")
const HERO_FULL: Shader = preload("res://sun_shadow/hero_shadow_coverage_full.gdshader")
const COMPOSITE: Shader = preload("res://sun_shadow/shadow_composite.gdshader")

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
const MIN_ZOOM := 0.05
const MAX_ZOOM := 8.0
const GRID_CELL := 512.0

var view_w := 1024.0
var view_h := 576.0
var use_bbox := true
var ondemand := true
var water_cut := true
var use_culling := true
var camera := Vector2.ZERO
var zoom := 1.0
var casters: Array = []
var id_map: Dictionary = {}
var free_slots: Array = []
var live_count := 0
var grid: Dictionary = {}
var visible_set: Dictionary = {}
var grid_candidates := 0
var cells_touched := 0
var uniform_stamp := 0
var runtime_live := false
var sv: SubViewport
var shadow_world: Node2D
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
var visible_count := 0
var culled_count := 0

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
	shadow_world = Node2D.new()
	shadow_world.name = "ShadowWorld"
	sv.add_child(shadow_world)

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
	comp_mat.set_shader_parameter("camera_offset", Vector2.ZERO)
	comp_mat.set_shader_parameter("water_world_origin", Vector2.ZERO)
	comp_mat.set_shader_parameter("water_world_size", Vector2(view_w, view_h))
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
	cr.visible = false
	var mat := ShaderMaterial.new()
	mat.shader = sh
	cr.material = mat
	shadow_world.add_child(cr)
	return [cr, mat]

func _alloc_slot() -> int:
	var idx: int
	if free_slots.size() > 0:
		idx = int(free_slots.pop_back())
	else:
		idx = casters.size()
		casters.append({})
	return idx

func _write_sun_uniforms(c: Dictionary) -> void:
	var mat := c["mat"] as ShaderMaterial
	if String(c["kind"]) == "sprite":
		mat.set_shader_parameter("shear", shear)
	else:
		mat.set_shader_parameter("sun_dir", sun_dir)
		mat.set_shader_parameter("contact_len", HOUSE_CONTACT_LEN * len_scale)
		mat.set_shader_parameter("cast_len", HOUSE_CAST_LEN * len_scale)
	c["uniform_stamp"] = uniform_stamp

func _ensure_uniforms(c: Dictionary) -> void:
	if int(c["uniform_stamp"]) != uniform_stamp:
		_write_sun_uniforms(c)

func _write_sprite_projection(mat: ShaderMaterial, pos: Vector2, sc: float) -> void:
	# dyn: shadow_world is scaled by zoom, so uniforms stay in world units.
	# full: quads stay screen-sized, so project root/scale into screen space.
	mat.set_shader_parameter("root_px", pos if use_bbox else (pos - camera) * zoom)
	mat.set_shader_parameter("scale", sc if use_bbox else sc * zoom)

func _write_house_projection(mat: ShaderMaterial, root_px: Vector2) -> void:
	mat.set_shader_parameter("root_px", root_px if use_bbox else (root_px - camera) * zoom)
	mat.set_shader_parameter("px_per_unit", HOUSE_K * PX_PER_UNIT_AT_K1 * (1.0 if use_bbox else zoom))

func add_sprite(info: Dictionary, abs_tex_path: String, caster_id: String = "") -> String:
	var tex := _load_tex(abs_tex_path)
	if tex == null:
		return ""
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
	_write_sprite_projection(mat, root_px, sc)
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
	var qx0: float = maxf(-root_canvas.x, float(bb.position.x) - 1.0 - root_canvas.x)
	var qx1: float = minf(ts.x - root_canvas.x, float(bb.position.x + bb.size.x) + 1.0 - root_canvas.x)
	var qy0: float = maxf(-root_canvas.y, float(bb.position.y) - 1.0 - root_canvas.y)
	var qy1: float = minf(ts.y - root_canvas.y, float(bb.position.y + bb.size.y) + 1.0 - root_canvas.y)
	var cpos := Vector2(float(info["cx_f"]), float(info["cy_f"])) * crown
	var rad: float = maxf(float(info["sigma_f"]) * crown, 0.6)
	var cid := caster_id if caster_id != "" else "sprite-%d" % live_count
	var idx := _alloc_slot()
	var c := {
		"idx": idx, "id": cid, "kind": "sprite", "cr": cr, "mat": mat, "root": root_px, "scale": sc,
		"c": cpos, "r": rad, "qx0": qx0, "qx1": qx1, "qy0": qy0, "qy1": qy1, "flip": flip,
		"world_rect": Rect2(), "vis_area": 0.0, "cells": [], "uniform_stamp": -1, "removed": false,
	}
	casters[idx] = c
	id_map[cid] = idx
	live_count += 1
	_update_world_rect(c)
	if runtime_live:
		_apply_single(idx)
	return cid

func add_house(root_px: Vector2, caster_id: String = "") -> String:
	var pair := _new_rect(HERO_DYN if use_bbox else HERO_FULL)
	var cr := pair[0] as ColorRect
	var mat := pair[1] as ShaderMaterial
	_write_house_projection(mat, root_px)
	mat.set_shader_parameter("yaw", HOUSE_YAW)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("strength", 0.95)
	mat.set_shader_parameter("cast_level", 0.74)
	var cid := caster_id if caster_id != "" else "house-%d" % live_count
	var idx := _alloc_slot()
	var c := {"idx": idx, "id": cid, "kind": "house", "cr": cr, "mat": mat, "root": root_px,
		"world_rect": Rect2(), "vis_area": 0.0, "cells": [], "uniform_stamp": -1, "removed": false}
	casters[idx] = c
	id_map[cid] = idx
	live_count += 1
	_update_world_rect(c)
	if runtime_live:
		_apply_single(idx)
	return cid

func remove_caster(caster_id: String) -> bool:
	if not id_map.has(caster_id):
		return false
	var idx := int(id_map[caster_id])
	id_map.erase(caster_id)
	var c: Dictionary = casters[idx]
	if bool(c.get("removed", true)):
		return false
	for cell in c["cells"]:
		if grid.has(cell):
			var arr := grid[cell] as Array
			arr.erase(idx)
			if arr.is_empty():
				grid.erase(cell)
	var was_visible := visible_set.has(idx)
	if was_visible:
		visible_set.erase(idx)
		total_rect_area_px -= float(c["vis_area"])
		visible_count -= 1
	live_count -= 1
	culled_count = live_count - visible_count
	var cr := c["cr"] as ColorRect
	if cr != null:
		cr.visible = false
		cr.queue_free()
	c["removed"] = true
	c["cells"] = []
	c["vis_area"] = 0.0
	free_slots.append(idx)
	if was_visible:
		mark_dirty()
	return true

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

func _sync_cells(c: Dictionary) -> void:
	var wr: Rect2 = c["world_rect"]
	var x0 := int(floorf(wr.position.x / GRID_CELL))
	var y0 := int(floorf(wr.position.y / GRID_CELL))
	var x1 := int(floorf(wr.end.x / GRID_CELL))
	var y1 := int(floorf(wr.end.y / GRID_CELL))
	var new_cells: Array = []
	for gy in range(y0, y1 + 1):
		for gx in range(x0, x1 + 1):
			new_cells.append(Vector2i(gx, gy))
	if new_cells == c["cells"]:
		return
	var idx := int(c["idx"])
	for cell in c["cells"]:
		if grid.has(cell):
			var old := grid[cell] as Array
			old.erase(idx)
			if old.is_empty():
				grid.erase(cell)
	for cell in new_cells:
		if not grid.has(cell):
			grid[cell] = []
		(grid[cell] as Array).append(idx)
	c["cells"] = new_cells

func _update_world_rect(c: Dictionary) -> void:
	var r: Rect2
	if String(c["kind"]) == "sprite":
		r = _sprite_bbox(c)
	else:
		r = _house_bbox(c["root"])
	# integer-aligned world rect (+2 px pad): keeps dynamic quads pixel-aligned so UV interpolation
	# matches the full-screen reference (fractional quad edges caused sub-LSB rasterization drift)
	var x0: float = floorf(r.position.x) - 2.0
	var y0: float = floorf(r.position.y) - 2.0
	var x1: float = ceilf(r.end.x) + 2.0
	var y1: float = ceilf(r.end.y) + 2.0
	c["world_rect"] = Rect2(x0, y0, x1 - x0, y1 - y0)
	_sync_cells(c)

func _view_world_rect() -> Rect2:
	return Rect2(camera, Vector2(view_w, view_h) / zoom)

func _apply_caster(c: Dictionary, check_inside: bool) -> float:
	var cr := c["cr"] as ColorRect
	var mat := c["mat"] as ShaderMaterial
	_ensure_uniforms(c)
	if not use_bbox:
		# reference full-screen quad, screen-space; root uniform projected by camera + zoom
		cr.visible = true
		cr.position = Vector2.ZERO
		cr.size = Vector2(view_w, view_h)
		mat.set_shader_parameter("rect_size", Vector2(view_w, view_h))
		if String(c["kind"]) == "sprite":
			_write_sprite_projection(mat, c["root"], c["scale"])
		else:
			_write_house_projection(mat, c["root"])
		return view_w * view_h
	var wr: Rect2 = c["world_rect"]
	var inside := true
	if check_inside and use_culling:
		inside = wr.intersects(_view_world_rect())
	if not inside or wr.size.x <= 0.0 or wr.size.y <= 0.0:
		cr.visible = false
		return 0.0
	cr.visible = true
	cr.position = wr.position
	cr.size = wr.size
	mat.set_shader_parameter("quad_origin", wr.position)
	mat.set_shader_parameter("rect_size", wr.size)
	return wr.size.x * wr.size.y

func _apply_view() -> void:
	comp_mat.set_shader_parameter("camera_offset", camera)
	comp_mat.set_shader_parameter("rect_size", Vector2(view_w, view_h) / zoom)
	if not use_bbox:
		shadow_world.position = Vector2.ZERO
		shadow_world.scale = Vector2.ONE
		var area := 0.0
		var vis := 0
		for idx in casters.size():
			var c: Dictionary = casters[idx]
			if bool(c.get("removed", true)):
				continue
			var a := _apply_caster(c, false)
			c["vis_area"] = a
			vis += 1
			area += a
		visible_set = {}
		grid_candidates = live_count
		cells_touched = 0
		total_rect_area_px = area
		visible_count = vis
		culled_count = 0
		runtime_live = true
		return
	shadow_world.position = -camera * zoom
	shadow_world.scale = Vector2(zoom, zoom)
	var view := _view_world_rect()
	var candidates: Dictionary = {}
	if use_culling:
		var gx0 := int(floorf(view.position.x / GRID_CELL))
		var gy0 := int(floorf(view.position.y / GRID_CELL))
		var gx1 := int(floorf(view.end.x / GRID_CELL))
		var gy1 := int(floorf(view.end.y / GRID_CELL))
		cells_touched = 0
		for gy in range(gy0, gy1 + 1):
			for gx in range(gx0, gx1 + 1):
				cells_touched += 1
				var cell := Vector2i(gx, gy)
				if grid.has(cell):
					for idx in (grid[cell] as Array):
						candidates[idx] = true
	else:
		for idx in casters.size():
			if not bool((casters[idx] as Dictionary).get("removed", true)):
				candidates[idx] = true
		cells_touched = 0
	grid_candidates = candidates.size()
	var new_vis: Dictionary = {}
	var area := 0.0
	for idx in candidates.keys():
		var c: Dictionary = casters[int(idx)]
		var a := _apply_caster(c, true)
		# when culling is disabled, _apply_caster's inside check is skipped (use_culling=false)
		c["vis_area"] = a
		if a > 0.0:
			new_vis[int(idx)] = true
			area += a
	for idx in visible_set.keys():
		if not new_vis.has(idx):
			var oldc: Dictionary = casters[int(idx)]
			if oldc.get("cr", null) != null:
				(oldc["cr"] as ColorRect).visible = false
			oldc["vis_area"] = 0.0
	visible_set = new_vis
	visible_count = new_vis.size()
	culled_count = live_count - visible_count
	total_rect_area_px = area
	runtime_live = true

func set_sun(az_deg: float, elev_deg: float) -> void:
	sun_az = az_deg
	sun_elev = elev_deg
	var azr: float = deg_to_rad(az_deg)
	var elr: float = deg_to_rad(maxf(elev_deg, MIN_ELEV_DEG))
	sun_dir = Vector2(cos(azr), sin(azr))
	var k_per_h: float = CAL_K / tan(elr)
	shear = Vector2(sun_dir.x, sun_dir.y * GROUND_Y) * k_per_h
	len_scale = k_per_h / BASE_K
	uniform_stamp += 1
	for idx in casters.size():
		var c: Dictionary = casters[idx]
		if bool(c.get("removed", true)):
			continue
		_update_world_rect(c)
	_apply_view()
	mark_dirty()

func set_water_world(origin_world: Vector2, size_world: Vector2) -> void:
	comp_mat.set_shader_parameter("water_world_origin", origin_world)
	comp_mat.set_shader_parameter("water_world_size", size_world)
	comp_mat.set_shader_parameter("camera_offset", camera)
	mark_dirty()

func set_camera(cam: Vector2) -> void:
	camera = cam
	_apply_view()
	mark_dirty()

func set_zoom(z: float) -> void:
	zoom = clampf(z, MIN_ZOOM, MAX_ZOOM)
	_apply_view()
	mark_dirty()

func set_culling(enabled: bool) -> void:
	use_culling = enabled
	_apply_view()
	mark_dirty()

func _apply_single(idx: int) -> void:
	var c: Dictionary = casters[idx]
	if bool(c.get("removed", true)):
		return
	var old_area := float(c.get("vis_area", 0.0))
	var was_visible := visible_set.has(idx)
	var a := _apply_caster(c, true)
	c["vis_area"] = a
	total_rect_area_px += a - old_area
	if a > 0.0:
		visible_set[idx] = true
		if not was_visible:
			visible_count += 1
	else:
		visible_set.erase(idx)
		if was_visible:
			visible_count -= 1
	culled_count = live_count - visible_count
	if was_visible or a > 0.0:
		mark_dirty()

func update_sprite_transform(caster_id: String, pos: Vector2, sc: float, flip_x: bool) -> bool:
	if not id_map.has(caster_id):
		return false
	var idx := int(id_map[caster_id])
	var c: Dictionary = casters[idx]
	c["root"] = pos
	c["scale"] = sc
	c["flip"] = flip_x
	var mat := c["mat"] as ShaderMaterial
	_write_sprite_projection(mat, pos, sc)
	mat.set_shader_parameter("flip_x", flip_x)
	_update_world_rect(c)
	if runtime_live:
		_apply_single(idx)
	return true

func update_house_position(caster_id: String, root_px: Vector2) -> bool:
	if not id_map.has(caster_id):
		return false
	var idx := int(id_map[caster_id])
	var c: Dictionary = casters[idx]
	c["root"] = root_px
	var mat := c["mat"] as ShaderMaterial
	_write_house_projection(mat, root_px)
	_update_world_rect(c)
	if runtime_live:
		_apply_single(idx)
	return true

func get_visible_ids() -> Array:
	var out: Array = []
	if not use_bbox or not use_culling:
		for idx in casters.size():
			var c: Dictionary = casters[idx]
			if not bool(c.get("removed", true)):
				out.append(String(c["id"]))
		out.sort()
		return out
	for idx in visible_set.keys():
		var c2: Dictionary = casters[int(idx)]
		out.append(String(c2["id"]))
	out.sort()
	return out

func bruteforce_visible_ids() -> Array:
	var out: Array = []
	var view := _view_world_rect()
	for idx in casters.size():
		var c: Dictionary = casters[idx]
		if bool(c.get("removed", true)):
			continue
		if use_culling and use_bbox and not (c["world_rect"] as Rect2).intersects(view):
			continue
		out.append(String(c["id"]))
	out.sort()
	return out

func count_visible_mismatch() -> int:
	var a := get_visible_ids()
	var b := bruteforce_visible_ids()
	var common: Array = a.filter(func(x): return b.has(x))
	return a.size() + b.size() - 2 * common.size()

func mark_dirty() -> void:
	if ondemand:
		sv.render_target_update_mode = SubViewport.UPDATE_ONCE
	else:
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS

func get_stats() -> Dictionary:
	return {
		"casters": live_count,
		"visible_casters": visible_count,
		"culled_casters": culled_count,
		"grid_candidates": grid_candidates,
		"cells_touched": cells_touched,
		"grid_cells": grid.size(),
		"shadow_quad_area_px": int(round(total_rect_area_px)),
		"shadow_quad_area_mpx": snapped(total_rect_area_px / 1000000.0, 0.001),
		"sun_az": sun_az, "sun_elev": sun_elev,
		"camera": [snapped(camera.x, 0.1), snapped(camera.y, 0.1)],
		"zoom": snapped(zoom, 0.001),
		"world_view": [snapped(view_w / zoom, 0.1), snapped(view_h / zoom, 0.1)],
		"culling": use_culling,
		"use_bbox": use_bbox, "ondemand": ondemand,
	}