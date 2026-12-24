extends Node2D
# p2z39: pipeline v6 probe = spatial grid + lazy sun uniforms + dynamic add/remove + 16k-caster stress.
# Reuses the p2z38 real M8 scene (1007 vegetation + 12 houses, world 4096x2304, M7 terrain proxy,
# world water mask). Adds:
#  A. real M8 regression at z0.5/z0.25/z1.0 (full vs dyn, grid-vs-bruteforce visible ids, pan, sun sweep)
#  B. dynamic lifecycle at village z0.5: add 30 sprites + 2 houses -> move 8 sprites + 1 house ->
#     remove 12 added sprites + 1 added house + 4 original sprites + 1 original house;
#     final incremental frame compared with a fresh rebuild (dyn) and full reference.
#  C. 16,304-caster stress world (4x4 tiled M8 layout, 16384x9216): build time, static z1.0/z0.5/z0.25,
#     60-frame pan at z0.5, 12x sun switch at z0.5, grid checks.
# CANDIDATE probe, not an approved asset.

const Pipeline := preload("res://shadow_sun_pipeline.gd")
const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const VIEW_W := 1024
const VIEW_H := 576
const WARMUP := 20
const FRAMES := 90
const HOUSE_K := 0.03022
const ANCHOR_TEX := Vector2(768.0, 1002.0)
const TEX_HALF := Vector2(768.0, 768.0)
const WORLD_ORIGIN := Vector2(-2048.0, -1152.0)
const WORLD_SIZE := Vector2(4096.0, 2304.0)
const TILE_SIZE := Vector2(4096.0, 2304.0)
const SUN_AFTERNOON := [27.0, 54.0]
const SUN_EVENING := [14.0, 44.0]
const ROOF_SLUGS := ["plaster-tile", "timber-thatch", "stone-shingle"]
const VILLAGE_CENTER := Vector2(-820.0, -460.0)

const META := {
	"l3-tree-broadleaf-3q-b": {"file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-broadleaf-3q-c": {"file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-conifer-3q-a": {"file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-conifer-3q-b": {"file": "l3-tree-conifer-3q-b-game-60px-warm.png", "anchor": Vector2(1.6, -28.5), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-forest-cluster-3q-c": {"file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-bush-3q-e": {"file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	"l3-bush-3q-d": {"file": "l3-bush-3q-d-game-36px-warm.png", "anchor": Vector2(0.1, -13.5), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	"l3-rock-scree-3q-b": {"file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03},
	"l3-reed-bundle-a": {"file": "l3-reed-bundle-a-game-30px-warm.png", "anchor": Vector2(0.0, 0.0), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	"l3-reed-cattail-a": {"file": "l3-reed-cattail-a-game-34px-warm.png", "anchor": Vector2(0.0, 0.0), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
}

var houses: Array = []
var world_sprites: Array = []
var templates: Dictionary = {}
var tex_cache: Dictionary = {}
var perf_rows: Array = []
var grid_checks: Array = []
var active_actors: Dictionary = {}
var active_pipeline: Node2D = null
var active_world_root: Node2D = null
var active_actor_root: Node2D = null

# lifecycle state (village z0.5)
var lc_added_sprites: Array = []
var lc_added_houses: Array = []
var lc_removed: Dictionary = {}
var lc_summary: Dictionary = {}

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vparsed = JSON.parse_string(FileAccess.get_file_as_string("res://village-layout.json"))
	if vparsed is Dictionary:
		houses = vparsed.get("houses", [])
	var forest = JSON.parse_string(FileAccess.get_file_as_string("res://forest-layout.json"))
	if forest is Dictionary:
		var layout: Array = forest.get("sprites", [])
		var idx := 0
		for s in layout:
			var sid := String(s.get("id", ""))
			if not META.has(sid):
				continue
			var m: Dictionary = META[sid]
			var info := {"cid": "m8-%d" % idx, "id": sid, "file": String(m["file"]),
				"anchor": m["anchor"], "pos": Vector2(float(s.get("x", 0.0)), float(s.get("y", 0.0))),
				"scale": float(s.get("scale", 1.0)), "strength": m["strength"], "sigma_f": m["sigma_f"],
				"taper": m["taper"], "cx_f": m["cx_f"], "cy_f": m["cy_f"],
				"flip_x": bool(s.get("flip", false))}
			world_sprites.append(info)
			if not templates.has(sid):
				templates[sid] = info
			idx += 1
	print("[p2z39] world sprites=%d houses=%d total=%d" % [world_sprites.size(), houses.size(), world_sprites.size() + houses.size()])

	# ---------- A. real M8 regression with grid pipeline ----------
	for cfg in [
		{"key": "overview-z025", "center": Vector2(0, 0), "zoom": 0.25, "sun": SUN_AFTERNOON, "sun_name": "afternoon"},
		{"key": "village-z050", "center": VILLAGE_CENTER, "zoom": 0.5, "sun": SUN_AFTERNOON, "sun_name": "afternoon"},
		{"key": "village-z050", "center": VILLAGE_CENTER, "zoom": 0.5, "sun": SUN_EVENING, "sun_name": "evening"},
		{"key": "river-z050", "center": Vector2(120, 120), "zoom": 0.5, "sun": SUN_AFTERNOON, "sun_name": "afternoon"},
		{"key": "village-z100", "center": VILLAGE_CENTER, "zoom": 1.0, "sun": SUN_AFTERNOON, "sun_name": "afternoon"},
	]:
		var key := String(cfg["key"])
		var center: Vector2 = cfg["center"]
		var zoom: float = float(cfg["zoom"])
		var sun: Array = cfg["sun"]
		var sun_name := String(cfg["sun_name"])
		var pf: Node2D = await _build_m8(center, zoom, false, false, false, sun)
		await _capture("p2z39-%s-%s-full.png" % [key, sun_name])
		var pd: Node2D = await _build_m8(center, zoom, true, true, true, sun)
		_grid_check(pd, "m8-%s-%s" % [key, sun_name])
		if sun_name == "afternoon":
			await _measure(pd, "m8-%s-dyn" % key, "dyn-ondemand-grid", center, zoom)
			var pfull: Node2D = await _build_m8(center, zoom, false, false, false, sun)
			await _measure(pfull, "m8-%s-full" % key, "full", center, zoom)
			var pd2: Node2D = await _build_m8(center, zoom, true, true, true, sun)
			pd = pd2
		await _capture("p2z39-%s-%s-dyn.png" % [key, sun_name])

	# ---------- B. dynamic lifecycle at village z0.5 afternoon ----------
	await _run_lifecycle()

	# ---------- C. M8 z0.5 pan + sun sweep with grid stats ----------
	await _run_m8_pan_sun()

	# ---------- D. 16k stress ----------
	await _run_stress()

	var summary := {
		"schema": "p2z39-grid-lifecycle-v1",
		"status": "CANDIDATE / real M8 + 4x4 tiled M8 stress, zoom test, not art assets",
		"view": [VIEW_W, VIEW_H], "warmup_frames": WARMUP, "measured_frames": FRAMES, "vsync": "disabled",
		"world_size": [4096, 2304], "world_origin": [-2048, -1152], "grid_cell_world_px": 512,
		"m8_sprites": world_sprites.size(), "m8_houses": houses.size(),
		"perf": perf_rows, "grid_checks": grid_checks, "lifecycle": lc_summary,
		"m8_pan": m8_pan_row, "m8_sun_sweep": m8_sun_row, "stress": stress_summary,
	}
	var f := FileAccess.open(OUT_DIR + "p2z39-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z39] done")
	get_tree().quit()

func _avg(a: Array) -> float:
	var t := 0.0
	for v in a:
		t += float(v)
	return t / maxf(1.0, float(a.size()))

func _sorted(a: Array) -> Array:
	var b := a.duplicate()
	b.sort()
	return b

func _stats_row(label: String, samples: Array, mode: String, center: Vector2) -> Dictionary:
	var s := _sorted(samples)
	var avg := _avg(s)
	return {
		"label": label, "mode": mode, "camera_center": [snapped(center.x, 0.1), snapped(center.y, 0.1)],
		"avg_frame_ms": snapped(avg, 0.01),
		"p50_frame_ms": snapped(float(s[int(s.size() / 2)]), 0.01),
		"p95_frame_ms": snapped(float(s[int(floor(float(s.size()) * 0.95))]), 0.01),
		"min_frame_ms": snapped(float(s[0]), 0.01),
		"max_frame_ms": snapped(float(s[s.size() - 1]), 0.01),
		"est_fps": snapped(1000.0 / maxf(0.001, avg), 0.1),
	}

func _grid_check(p: Node2D, phase: String) -> Dictionary:
	var mismatch := int(p.count_visible_mismatch())
	var st: Dictionary = p.get_stats()
	var row := {"phase": phase, "mismatch": mismatch, "visible": int(st["visible_casters"]),
		"candidates": int(st["grid_candidates"]), "cells_touched": int(st["cells_touched"]),
		"grid_cells": int(st["grid_cells"]), "casters": int(st["casters"])}
	grid_checks.append(row)
	print("[grid] %-32s mismatch=%d visible=%d candidates=%d cells=%d gridcells=%d" % [phase, mismatch, row["visible"], row["candidates"], row["cells_touched"], row["grid_cells"]])
	return row

func _local_abs(name: String) -> String:
	return ProjectSettings.globalize_path(TEX_DIR + name)

func _load_tex(abs_path: String) -> ImageTexture:
	if tex_cache.has(abs_path):
		return tex_cache[abs_path]
	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty():
		push_error("load failed: " + abs_path)
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	if img.get_width() >= 2 and img.get_height() >= 2 and not img.has_mipmaps():
		img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	tex.set_meta("img_size", img.get_size())
	tex_cache[abs_path] = tex
	return tex

func _clear() -> void:
	active_pipeline = null
	active_world_root = null
	active_actor_root = null
	active_actors = {}
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame

func _add_world_backdrop(world_root: Node2D, origin: Vector2 = WORLD_ORIGIN) -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(_local_abs("terrain_proxy_4096x2304.png"))
	sp.centered = false
	sp.position = origin
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	world_root.add_child(sp)

func _place_sprite_actor(sp: Sprite2D, info: Dictionary, flip_h: bool) -> void:
	var ts := Vector2(sp.texture.get_meta("img_size"))
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var sc: float = info["scale"]
	sp.scale = Vector2(sc, sc)
	sp.flip_h = flip_h
	sp.position = (info["pos"] as Vector2) - (root_canvas - ts * 0.5) * sc

func _add_sprite_actor(info: Dictionary, parent: Node2D, flip_h: bool) -> Sprite2D:
	var tex := _load_tex(_local_abs(String(info["file"])))
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	_place_sprite_actor(sp, info, flip_h)
	return sp

func _place_house_actor(sp: Sprite2D, root_px: Vector2) -> void:
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * HOUSE_K

func _add_house_actor(root_px: Vector2, slug: String, parent: Node2D) -> Sprite2D:
	var tex := _load_tex(_local_abs("hero-shadowless-%s.png" % slug))
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(HOUSE_K, HOUSE_K)
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	_place_house_actor(sp, root_px)
	return sp

func _build_m8(center: Vector2, zoom: float, use_bbox: bool, ondemand: bool, culling: bool, sun: Array, p_water_cut: bool = true, extras: Dictionary = {}) -> Node2D:
	await _clear()
	var cam := center - Vector2(512.0, 288.0) / zoom
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, p_water_cut, _local_abs("water_mask_2048x1152.png"))
	p.set_water_world(WORLD_ORIGIN, WORLD_SIZE)
	var world_root := Node2D.new()
	world_root.position = -cam * zoom
	world_root.scale = Vector2(zoom, zoom)
	add_child(world_root)
	active_world_root = world_root
	_add_world_backdrop(world_root)
	var actor_root := Node2D.new()
	world_root.add_child(actor_root)
	active_actor_root = actor_root
	var skip: Dictionary = extras.get("skip", {})
	for info in world_sprites:
		var c0 := String(info["cid"])
		if skip.has(c0):
			continue
		p.add_sprite(info, _local_abs(String(info["file"])), c0)
		active_actors[c0] = _add_sprite_actor(info, actor_root, bool(info["flip_x"]))
	for hi in houses.size():
		var h: Dictionary = houses[hi]
		var root_px := Vector2(float(h["x"]), float(h["y"]))
		var kind := int(h.get("roof_kind", 0))
		var slug: String = ROOF_SLUGS[clampi(kind, 0, ROOF_SLUGS.size() - 1)]
		var cid := "house-%d" % hi
		if skip.has(cid):
			continue
		p.add_house(root_px, cid)
		active_actors[cid] = _add_house_actor(root_px, slug, actor_root)
	var ex_sprites: Array = extras.get("sprites", [])
	for ex in ex_sprites:
		var einfo: Dictionary = ex["info"]
		var ecid := String(ex["cid"])
		p.add_sprite(einfo, _local_abs(String(einfo["file"])), ecid)
		active_actors[ecid] = _add_sprite_actor(einfo, actor_root, bool(einfo["flip_x"]))
	var ex_houses: Array = extras.get("houses", [])
	for eh in ex_houses:
		var hcid := String(eh["cid"])
		var hroot: Vector2 = eh["root"]
		var hslug := String(eh["slug"])
		p.add_house(hroot, hcid)
		active_actors[hcid] = _add_house_actor(hroot, hslug, actor_root)
	p.set_camera(cam)
	p.set_zoom(zoom)
	p.set_culling(culling)
	p.set_sun(float(sun[0]), float(sun[1]))
	active_pipeline = p
	return p

func _capture(fname: String, settle: int = 8) -> void:
	for i in settle:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _measure(p: Node2D, label: String, mode: String, center: Vector2, zoom: float) -> void:
	for i in WARMUP:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var samples: Array = []
	for i in FRAMES:
		var t0 := Time.get_ticks_usec()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		samples.append(float(Time.get_ticks_usec() - t0) / 1000.0)
	var row := _stats_row(label, samples, mode, center)
	row["zoom"] = zoom
	row["world_view"] = [snapped(VIEW_W / zoom, 0.1), snapped(VIEW_H / zoom, 0.1)]
	var stats: Dictionary = p.get_stats()
	row["casters"] = stats["casters"]
	row["visible_casters"] = stats["visible_casters"]
	row["culled_casters"] = stats["culled_casters"]
	row["grid_candidates"] = stats["grid_candidates"]
	row["cells_touched"] = stats["cells_touched"]
	row["grid_cells"] = stats["grid_cells"]
	row["rect_area_mpx"] = stats["shadow_quad_area_mpx"]
	row["culling"] = stats["culling"]
	row["draw_calls"] = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	perf_rows.append(row)
	print("[perf] %-32s z=%.2f casters=%d visible=%d cand=%d area=%.3fMpx avg=%.2fms p95=%.2fms draw=%d" % [label, zoom, int(row["casters"]), int(row["visible_casters"]), int(row["grid_candidates"]), row["rect_area_mpx"], row["avg_frame_ms"], row["p95_frame_ms"], int(row["draw_calls"])])

# =====================================================================
# B. dynamic lifecycle
# =====================================================================
func _run_lifecycle() -> void:
	var zoom := 0.5
	var cam := VILLAGE_CENTER - Vector2(512.0, 288.0) / zoom
	lc_added_sprites = []
	lc_added_houses = []
	lc_removed = {}
	var p: Node2D = await _build_m8(VILLAGE_CENTER, zoom, true, true, true, SUN_AFTERNOON)
	await _capture("p2z39-lifecycle-0-initial-dyn.png")
	var m0 := _grid_check(p, "lifecycle-0-initial")
	var order := ["l3-tree-broadleaf-3q-b", "l3-tree-conifer-3q-a", "l3-bush-3q-e",
		"l3-reed-bundle-a", "l3-rock-scree-3q-b", "l3-forest-cluster-3q-c"]
	var add_cpu: Array = []
	for k in 30:
		var tmpl: Dictionary = templates[order[k % order.size()]]
		var info: Dictionary = tmpl.duplicate()
		info["pos"] = Vector2(-1060.0 + float(k % 10) * 40.0, -560.0 + float(k / 10) * 40.0)
		info["scale"] = float(tmpl["scale"])
		info["flip_x"] = (k % 3 == 0)
		var cid := "dyn-s-%d" % k
		var t0 := Time.get_ticks_usec()
		p.add_sprite(info, _local_abs(String(info["file"])), cid)
		add_cpu.append(float(Time.get_ticks_usec() - t0) / 1000.0)
		lc_added_sprites.append({"cid": cid, "info": info, "removed": false})
		active_actors[cid] = _add_sprite_actor(info, active_actor_root, bool(info["flip_x"]))
	var add_house_cpu: Array = []
	var hdefs := [{"cid": "dyn-h-0", "root": Vector2(-760.0, -400.0), "slug": "plaster-tile"},
		{"cid": "dyn-h-1", "root": Vector2(-960.0, -390.0), "slug": "timber-thatch"}]
	for hd in hdefs:
		var t0 := Time.get_ticks_usec()
		p.add_house(hd["root"], String(hd["cid"]))
		add_house_cpu.append(float(Time.get_ticks_usec() - t0) / 1000.0)
		lc_added_houses.append({"cid": String(hd["cid"]), "root": hd["root"], "slug": String(hd["slug"]), "removed": false})
		active_actors[String(hd["cid"])] = _add_house_actor(hd["root"], String(hd["slug"]), active_actor_root)
	await _capture("p2z39-lifecycle-1-added-dyn.png")
	var m1 := _grid_check(p, "lifecycle-1-added")

	# move 8 added sprites (0,3,...,21) + added house 0
	var move_cpu: Array = []
	for j in 8:
		var rec: Dictionary = lc_added_sprites[j * 3]
		var info2: Dictionary = rec["info"]
		var newpos: Vector2 = (info2["pos"] as Vector2) + Vector2(20.0, -14.0)
		var nsc: float = float(info2["scale"]) * 1.15
		var nflip: bool = not bool(info2["flip_x"])
		var t0 := Time.get_ticks_usec()
		p.update_sprite_transform(String(rec["cid"]), newpos, nsc, nflip)
		move_cpu.append(float(Time.get_ticks_usec() - t0) / 1000.0)
		info2["pos"] = newpos
		info2["scale"] = nsc
		info2["flip_x"] = nflip
		var node: Sprite2D = active_actors[rec["cid"]]
		_place_sprite_actor(node, info2, nflip)
	var hrec: Dictionary = lc_added_houses[0]
	var hnew: Vector2 = (hrec["root"] as Vector2) + Vector2(24.0, 6.0)
	var t1 := Time.get_ticks_usec()
	p.update_house_position(String(hrec["cid"]), hnew)
	move_cpu.append(float(Time.get_ticks_usec() - t1) / 1000.0)
	hrec["root"] = hnew
	_place_house_actor(active_actors[String(hrec["cid"])], hnew)
	await _capture("p2z39-lifecycle-2-moved-dyn.png")
	var m2 := _grid_check(p, "lifecycle-2-moved")

	# remove: 12 added sprites (k 0..11; includes moved 0,3,6,9), 1 added house, 4 original sprites, 1 original house
	var rem_cpu: Array = []
	var removed_ok: Array = []
	for k in 12:
		var rec2: Dictionary = lc_added_sprites[k]
		var t0 := Time.get_ticks_usec()
		var oks := bool(p.remove_caster(String(rec2["cid"])))
		rem_cpu.append(float(Time.get_ticks_usec() - t0) / 1000.0)
		if oks:
			rec2["removed"] = true
			removed_ok.append(String(rec2["cid"]))
			lc_removed[String(rec2["cid"])] = true
			if active_actors.has(String(rec2["cid"])):
				(active_actors[String(rec2["cid"])] as Node).queue_free()
				active_actors.erase(String(rec2["cid"]))
	var hrec1: Dictionary = lc_added_houses[1]
	var t2 := Time.get_ticks_usec()
	var okh := bool(p.remove_caster(String(hrec1["cid"])))
	rem_cpu.append(float(Time.get_ticks_usec() - t2) / 1000.0)
	if okh:
		hrec1["removed"] = true
		removed_ok.append(String(hrec1["cid"]))
		lc_removed[String(hrec1["cid"])] = true
		if active_actors.has(String(hrec1["cid"])):
			(active_actors[String(hrec1["cid"])] as Node).queue_free()
			active_actors.erase(String(hrec1["cid"]))
	for oc in ["m8-0", "m8-10", "m8-100", "m8-200", "house-0"]:
		var t3 := Time.get_ticks_usec()
		var oko := bool(p.remove_caster(oc))
		rem_cpu.append(float(Time.get_ticks_usec() - t3) / 1000.0)
		if oko:
			removed_ok.append(oc)
			lc_removed[oc] = true
			if active_actors.has(oc):
				(active_actors[oc] as Node).queue_free()
				active_actors.erase(oc)
	# removing same id twice must fail
	var dup_ok := bool(p.remove_caster("dyn-s-0"))
	await _capture("p2z39-lifecycle-3-final-dyn.png")
	var m3 := _grid_check(p, "lifecycle-3-final")
	var final_stats: Dictionary = p.get_stats()

	# fresh rebuild of the final state
	var extras := {"skip": lc_removed, "sprites": [], "houses": []}
	for rec3 in lc_added_sprites:
		if not bool(rec3["removed"]):
			(extras["sprites"] as Array).append({"cid": rec3["cid"], "info": rec3["info"]})
	for rec4 in lc_added_houses:
		if not bool(rec4["removed"]):
			(extras["houses"] as Array).append({"cid": rec4["cid"], "root": rec4["root"], "slug": rec4["slug"]})
	var p_reb: Node2D = await _build_m8(VILLAGE_CENTER, zoom, true, true, true, SUN_AFTERNOON, true, extras)
	await _capture("p2z39-lifecycle-3-final-rebuilt-dyn.png")
	_grid_check(p_reb, "lifecycle-3-rebuilt-dyn")
	var p_rebf: Node2D = await _build_m8(VILLAGE_CENTER, zoom, false, false, false, SUN_AFTERNOON, true, extras)
	await _capture("p2z39-lifecycle-3-final-rebuilt-full.png")
	_grid_check(p_rebf, "lifecycle-3-rebuilt-full")

	lc_summary = {
		"scene": "village z0.5 afternoon", "zoom": zoom,
		"initial_visible": m0["visible"], "after_add_visible": m1["visible"],
		"after_move_visible": m2["visible"], "final_visible": m3["visible"],
		"final_casters_live": final_stats["casters"],
		"final_grid_cells": final_stats["grid_cells"],
		"added_sprites": 30, "added_houses": 2,
		"moved_sprites": 8, "moved_houses": 1,
		"removed_ids": removed_ok, "removed_count": removed_ok.size(),
		"double_remove_returns_false": not dup_ok,
		"add_sprite_cpu_avg_ms": snapped(_avg(add_cpu), 0.001),
		"add_sprite_cpu_max_ms": snapped(_sorted(add_cpu)[add_cpu.size() - 1], 0.001),
		"add_house_cpu_avg_ms": snapped(_avg(add_house_cpu), 0.001),
		"move_update_cpu_avg_ms": snapped(_avg(move_cpu), 0.001),
		"remove_cpu_avg_ms": snapped(_avg(rem_cpu), 0.001),
		"grid_mismatch_initial": m0["mismatch"], "grid_mismatch_added": m1["mismatch"],
		"grid_mismatch_moved": m2["mismatch"], "grid_mismatch_final": m3["mismatch"],
	}
	print("[lifecycle] live=%d removed=%d mismatch=%d/%d/%d/%d add=%.3fms move=%.3fms rem=%.3fms" % [int(final_stats["casters"]), removed_ok.size(), int(m0["mismatch"]), int(m1["mismatch"]), int(m2["mismatch"]), int(m3["mismatch"]), _avg(add_cpu), _avg(move_cpu), _avg(rem_cpu)])

# =====================================================================
# C. M8 pan + sun sweep at z0.5
# =====================================================================
func _run_m8_pan_sun() -> void:
	var zoom := 0.5
	var p: Node2D = await _build_m8(VILLAGE_CENTER, zoom, true, true, true, SUN_AFTERNOON)
	for i in WARMUP:
		await get_tree().process_frame
	var center := VILLAGE_CENTER
	var frames: Array = []
	var cpu: Array = []
	var vis: Array = []
	var cand: Array = []
	var mismatch_max := 0
	for i in 60:
		center += Vector2(12.0, -6.0)
		var cam2 := center - Vector2(512.0, 288.0) / zoom
		var t0 := Time.get_ticks_usec()
		p.set_camera(cam2)
		if active_world_root != null:
			active_world_root.position = -cam2 * zoom
		var c1 := float(Time.get_ticks_usec() - t0) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t0) / 1000.0
		cpu.append(c1)
		frames.append(dt)
		var st: Dictionary = p.get_stats()
		vis.append(int(st["visible_casters"]))
		cand.append(int(st["grid_candidates"]))
		if i % 10 == 9:
			mismatch_max = maxi(mismatch_max, int(p.count_visible_mismatch()))
	var m8_pan := _stats_row("m8-pan-z050-60f", frames, "pan:set_camera+redraw", center)
	m8_pan["zoom"] = zoom
	m8_pan["set_camera_cpu_avg_ms"] = snapped(_avg(cpu), 0.01)
	m8_pan["set_camera_cpu_max_ms"] = snapped(_sorted(cpu)[cpu.size() - 1], 0.01)
	m8_pan["grid_candidates_avg"] = snapped(_avg(cand), 0.1)
	m8_pan["visible_casters_min"] = vis.min()
	m8_pan["visible_casters_max"] = vis.max()
	m8_pan["grid_mismatch_max"] = mismatch_max
	print("[m8-pan] avg=%.2fms cpu=%.3fms candAvg=%.1f vis=%d..%d mismatch=%d" % [m8_pan["avg_frame_ms"], m8_pan["set_camera_cpu_avg_ms"], m8_pan["grid_candidates_avg"], vis.min(), vis.max(), mismatch_max])

	# sun sweep at z0.5 village with lazy uniforms
	center = VILLAGE_CENTER
	var cam0 := center - Vector2(512.0, 288.0) / zoom
	p.set_camera(cam0)
	frames = []
	cpu = []
	vis = []
	mismatch_max = 0
	for i in 12:
		var target: Array = SUN_EVENING if i % 2 == 0 else SUN_AFTERNOON
		var t0 := Time.get_ticks_usec()
		p.set_sun(float(target[0]), float(target[1]))
		var c1 := float(Time.get_ticks_usec() - t0) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t0) / 1000.0
		cpu.append(c1)
		frames.append(dt)
		vis.append(int(p.get_stats()["visible_casters"]))
		if i % 2 == 1:
			mismatch_max = maxi(mismatch_max, int(p.count_visible_mismatch()))
	var m8_sun := {
		"label": "m8-sun-switch-12x-z050", "zoom": zoom, "casters": world_sprites.size() + houses.size(),
		"visible_casters": vis[vis.size() - 1], "visible_min": vis.min(), "visible_max": vis.max(),
		"set_sun_cpu_avg_ms": snapped(_avg(cpu), 0.01),
		"set_sun_cpu_max_ms": snapped(_sorted(cpu)[cpu.size() - 1], 0.01),
		"redraw_e2e_avg_ms": snapped(_avg(frames), 0.01),
		"redraw_e2e_max_ms": snapped(_sorted(frames)[frames.size() - 1], 0.01),
		"grid_mismatch_max": mismatch_max,
	}
	print("[m8-sun] cpu avg=%.2f max=%.2f e2e avg=%.2f max=%.2f mismatch=%d" % [m8_sun["set_sun_cpu_avg_ms"], m8_sun["set_sun_cpu_max_ms"], m8_sun["redraw_e2e_avg_ms"], m8_sun["redraw_e2e_max_ms"], mismatch_max])

	# stash in lc_summary-adjacent keys via perf_rows? store on member vars serialized below
	m8_pan_row = m8_pan
	m8_sun_row = m8_sun

var m8_pan_row: Dictionary = {}
var m8_sun_row: Dictionary = {}
var stress_summary: Dictionary = {}

# =====================================================================
# D. 16k stress
# =====================================================================
func _build_stress(tiles_x: int, tiles_y: int) -> Node2D:
	await _clear()
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), true, true, false, "")
	var world_root := Node2D.new()
	add_child(world_root)
	active_world_root = world_root
	var actor_root := Node2D.new()
	world_root.add_child(actor_root)
	active_actor_root = actor_root
	var terr := _load_tex(_local_abs("terrain_proxy_4096x2304.png"))
	for ty in tiles_y:
		for tx in tiles_x:
			var bsp := Sprite2D.new()
			bsp.texture = terr
			bsp.centered = false
			bsp.position = WORLD_ORIGIN + Vector2(tx * TILE_SIZE.x, ty * TILE_SIZE.y)
			bsp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			bsp.z_index = 0
			world_root.add_child(bsp)
	for ty in tiles_y:
		for tx in tiles_x:
			var off := Vector2(tx * TILE_SIZE.x, ty * TILE_SIZE.y)
			var prefix := "t%d_%d_" % [tx, ty]
			for info in world_sprites:
				var ni: Dictionary = info.duplicate()
				ni["pos"] = (info["pos"] as Vector2) + off
				ni["cid"] = prefix + String(info["cid"])
				p.add_sprite(ni, _local_abs(String(ni["file"])), String(ni["cid"]))
				_add_sprite_actor(ni, actor_root, bool(ni["flip_x"]))
			for hi in houses.size():
				var h: Dictionary = houses[hi]
				var hroot := Vector2(float(h["x"]), float(h["y"])) + off
				var kind := int(h.get("roof_kind", 0))
				var slug: String = ROOF_SLUGS[clampi(kind, 0, ROOF_SLUGS.size() - 1)]
				var hcid := prefix + "house-%d" % hi
				p.add_house(hroot, hcid)
				_add_house_actor(hroot, slug, actor_root)
	active_pipeline = p
	return p

func _run_stress() -> void:
	var t0 := Time.get_ticks_msec()
	var p: Node2D = await _build_stress(4, 4)
	var build_ms := Time.get_ticks_msec() - t0
	var st0: Dictionary = p.get_stats()
	print("[stress] built casters=%d grid_cells=%d in %d ms" % [int(st0["casters"]), int(st0["grid_cells"]), build_ms])
	# z0.5 static
	var zoom := 0.5
	var center := VILLAGE_CENTER
	var cam := center - Vector2(512.0, 288.0) / zoom
	p.set_camera(cam)
	p.set_zoom(zoom)
	if active_world_root != null:
		active_world_root.position = -cam * zoom
		active_world_root.scale = Vector2(zoom, zoom)
	p.set_sun(27.0, 54.0)
	var z050_check := _grid_check(p, "stress16k-z050")
	await _measure(p, "stress16k-z050-dyn", "dyn-ondemand-grid", center, zoom)
	await _capture("p2z39-stress-16k-z050-dyn.png")

	# z1.0 static
	zoom = 1.0
	cam = center - Vector2(512.0, 288.0) / zoom
	p.set_zoom(zoom)
	p.set_camera(cam)
	if active_world_root != null:
		active_world_root.position = -cam * zoom
		active_world_root.scale = Vector2(zoom, zoom)
	var z100_check := _grid_check(p, "stress16k-z100")
	await _measure(p, "stress16k-z100-dyn", "dyn-ondemand-grid", center, zoom)

	# z0.25 static (view 4096x2304: one full tile + neighbours)
	zoom = 0.25
	cam = center - Vector2(512.0, 288.0) / zoom
	p.set_zoom(zoom)
	p.set_camera(cam)
	if active_world_root != null:
		active_world_root.position = -cam * zoom
		active_world_root.scale = Vector2(zoom, zoom)
	var z025_check := _grid_check(p, "stress16k-z025")
	await _measure(p, "stress16k-z025-dyn", "dyn-ondemand-grid", center, zoom)

	# pan z0.5 60 frames
	zoom = 0.5
	center = VILLAGE_CENTER
	cam = center - Vector2(512.0, 288.0) / zoom
	p.set_zoom(zoom)
	p.set_camera(cam)
	if active_world_root != null:
		active_world_root.position = -cam * zoom
		active_world_root.scale = Vector2(zoom, zoom)
	for i in WARMUP:
		await get_tree().process_frame
	var frames: Array = []
	var cpu: Array = []
	var vis: Array = []
	var cand: Array = []
	var mismatch_max := 0
	for i in 60:
		center += Vector2(12.0, -6.0)
		var cam2 := center - Vector2(512.0, 288.0) / zoom
		var t1 := Time.get_ticks_usec()
		p.set_camera(cam2)
		if active_world_root != null:
			active_world_root.position = -cam2 * zoom
		var c1 := float(Time.get_ticks_usec() - t1) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t1) / 1000.0
		cpu.append(c1)
		frames.append(dt)
		var st: Dictionary = p.get_stats()
		vis.append(int(st["visible_casters"]))
		cand.append(int(st["grid_candidates"]))
		if i % 10 == 9:
			mismatch_max = maxi(mismatch_max, int(p.count_visible_mismatch()))
	var pan_row := _stats_row("stress16k-pan-z050-60f", frames, "pan:set_camera+redraw", center)
	pan_row["zoom"] = zoom
	pan_row["set_camera_cpu_avg_ms"] = snapped(_avg(cpu), 0.01)
	pan_row["set_camera_cpu_max_ms"] = snapped(_sorted(cpu)[cpu.size() - 1], 0.01)
	pan_row["grid_candidates_avg"] = snapped(_avg(cand), 0.1)
	pan_row["visible_casters_min"] = vis.min()
	pan_row["visible_casters_max"] = vis.max()
	pan_row["grid_mismatch_max"] = mismatch_max
	print("[stress-pan] avg=%.2fms cpu=%.3fms candAvg=%.1f vis=%d..%d mismatch=%d" % [pan_row["avg_frame_ms"], pan_row["set_camera_cpu_avg_ms"], pan_row["grid_candidates_avg"], vis.min(), vis.max(), mismatch_max])

	# sun switch z0.5 12x
	center = VILLAGE_CENTER
	cam = center - Vector2(512.0, 288.0) / zoom
	p.set_camera(cam)
	if active_world_root != null:
		active_world_root.position = -cam * zoom
	frames = []
	cpu = []
	vis = []
	mismatch_max = 0
	for i in 12:
		var target: Array = SUN_EVENING if i % 2 == 0 else SUN_AFTERNOON
		var t2 := Time.get_ticks_usec()
		p.set_sun(float(target[0]), float(target[1]))
		var c1 := float(Time.get_ticks_usec() - t2) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t2) / 1000.0
		cpu.append(c1)
		frames.append(dt)
		vis.append(int(p.get_stats()["visible_casters"]))
		if i % 2 == 1:
			mismatch_max = maxi(mismatch_max, int(p.count_visible_mismatch()))
	var sun_row := {
		"label": "stress16k-sun-switch-12x-z050", "zoom": zoom, "casters": int(st0["casters"]),
		"visible_casters": vis[vis.size() - 1], "visible_min": vis.min(), "visible_max": vis.max(),
		"set_sun_cpu_avg_ms": snapped(_avg(cpu), 0.01),
		"set_sun_cpu_max_ms": snapped(_sorted(cpu)[cpu.size() - 1], 0.01),
		"redraw_e2e_avg_ms": snapped(_avg(frames), 0.01),
		"redraw_e2e_max_ms": snapped(_sorted(frames)[frames.size() - 1], 0.01),
		"grid_mismatch_max": mismatch_max,
	}
	print("[stress-sun] cpu avg=%.2f max=%.2f e2e avg=%.2f max=%.2f mismatch=%d" % [sun_row["set_sun_cpu_avg_ms"], sun_row["set_sun_cpu_max_ms"], sun_row["redraw_e2e_avg_ms"], sun_row["redraw_e2e_max_ms"], mismatch_max])

	stress_summary = {
		"tiles": [4, 4], "tile_size": [4096, 2304], "world_size": [16384, 9216],
		"world_origin": [-2048, -1152], "casters": st0["casters"], "grid_cells": st0["grid_cells"],
		"build_ms_including_actors": build_ms,
		"z050_check": z050_check, "z100_check": z100_check, "z025_check": z025_check,
		"pan": pan_row, "sun": sun_row,
	}