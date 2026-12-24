extends Node2D
# p2z40: runtime package verification harness.
# Uses the shipped runtime module at res://sun_shadow/ (copied from MAP-PILOT-05/runtime/sun_shadow/)
# and its sprite_shadow_meta.json to render the real M8 layout (1007 vegetation + 12 houses,
# M7 proxy terrain, world water mask). Checks:
#  - meta JSON covers all 10 sprite types and all 1007 M8 nodes; 3 proxy_candidate types listed
#  - full vs dyn equivalence for village z0.5 afternoon/evening (compare against p2z39 archive)
#  - grid visible ids vs bruteforce mismatch = 0
#  - smoke dynamic add/remove using meta JSON (added frame vs initial, removed frame vs initial)
# Shots are compared pixelwise against p2z39 dyn outputs by p2z40_review_sheet.py (expect 0 px).
# CANDIDATE probe, not an approved asset.

const Pipeline := preload("res://sun_shadow/sun_shadow_world.gd")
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
const SUN_AFTERNOON := [27.0, 54.0]
const SUN_EVENING := [14.0, 44.0]
const ROOF_SLUGS := ["plaster-tile", "timber-thatch", "stone-shingle"]
const REQUIRED_KEYS := ["anchor", "strength", "sigma_f", "taper", "cx_f", "cy_f"]
const VILLAGE_CENTER := Vector2(-820.0, -460.0)

var meta_doc: Dictionary = {}
var meta_sprites: Dictionary = {}
var houses: Array = []
var world_sprites: Array = []
var templates: Dictionary = {}
var tex_cache: Dictionary = {}
var grid_checks: Array = []
var perf_row: Dictionary = {}
var smoke_summary: Dictionary = {}
var meta_summary: Dictionary = {}
var active_world_root: Node2D = null
var active_actor_root: Node2D = null

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	_load_meta()
	var vparsed = JSON.parse_string(FileAccess.get_file_as_string("res://village-layout.json"))
	if vparsed is Dictionary:
		houses = vparsed.get("houses", [])
	var forest = JSON.parse_string(FileAccess.get_file_as_string("res://forest-layout.json"))
	var m8_total := 0
	var m8_unmapped := 0
	if forest is Dictionary:
		var layout: Array = forest.get("sprites", [])
		m8_total = layout.size()
		var idx := 0
		for s in layout:
			var sid := String(s.get("id", ""))
			if not meta_sprites.has(sid):
				m8_unmapped += 1
				continue
			var m: Dictionary = meta_sprites[sid]
			var a: Array = m["anchor"]
			var info := {"cid": "m8-%d" % idx, "id": sid, "file": String(m["file"]),
				"anchor": Vector2(float(a[0]), float(a[1])),
				"pos": Vector2(float(s.get("x", 0.0)), float(s.get("y", 0.0))),
				"scale": float(s.get("scale", 1.0)), "strength": float(m["strength"]),
				"sigma_f": float(m["sigma_f"]), "taper": float(m["taper"]),
				"cx_f": float(m["cx_f"]), "cy_f": float(m["cy_f"]),
				"flip_x": bool(s.get("flip", false))}
			world_sprites.append(info)
			if not templates.has(sid):
				templates[sid] = info
			idx += 1
	var proxy_types: Array = []
	for sid2 in meta_sprites.keys():
		if String((meta_sprites[sid2] as Dictionary).get("meta_status", "")) == "proxy_candidate":
			proxy_types.append(String(sid2))
	proxy_types.sort()
	meta_summary = {
		"meta_path": "res://sun_shadow/sprite_shadow_meta.json",
		"meta_schema": String(meta_doc.get("schema", "")),
		"meta_status": String(meta_doc.get("status", "")),
		"sprite_types": meta_sprites.size(),
		"proxy_types": proxy_types,
		"missing_keys": missing_keys,
		"m8_layout_nodes": m8_total,
		"m8_nodes_covered": world_sprites.size(),
		"m8_unmapped": m8_unmapped,
		"houses": houses.size(),
	}
	print("[p2z40] meta types=%d proxy=%s m8 covered=%d/%d unmapped=%d houses=%d" % [meta_sprites.size(), str(proxy_types), world_sprites.size(), m8_total, m8_unmapped, houses.size()])

	# ---------- village z0.5 afternoon: full / dyn / perf / smoke ----------
	var pf: Node2D = await _build_m8(VILLAGE_CENTER, 0.5, false, false, false, SUN_AFTERNOON)
	await _capture("p2z40-village-z050-afternoon-full.png")
	var pd: Node2D = await _build_m8(VILLAGE_CENTER, 0.5, true, true, true, SUN_AFTERNOON)
	await _capture("p2z40-village-z050-afternoon-dyn.png")
	_grid_check(pd, "p2z40-village-z050-afternoon")
	await _measure(pd, "p2z40-village-z050-dyn", "dyn-ondemand-grid", VILLAGE_CENTER, 0.5)
	await _run_smoke(pd)

	# ---------- village z0.5 evening: full / dyn ----------
	pf = await _build_m8(VILLAGE_CENTER, 0.5, false, false, false, SUN_EVENING)
	await _capture("p2z40-village-z050-evening-full.png")
	pd = await _build_m8(VILLAGE_CENTER, 0.5, true, true, true, SUN_EVENING)
	await _capture("p2z40-village-z050-evening-dyn.png")
	_grid_check(pd, "p2z40-village-z050-evening")

	# ---------- overview z0.25 afternoon dyn ----------
	pd = await _build_m8(Vector2(0.0, 0.0), 0.25, true, true, true, SUN_AFTERNOON)
	await _capture("p2z40-overview-z025-afternoon-dyn.png")
	_grid_check(pd, "p2z40-overview-z025-afternoon")

	# ---------- river z0.5 afternoon dyn ----------
	pd = await _build_m8(Vector2(120.0, 120.0), 0.5, true, true, true, SUN_AFTERNOON)
	await _capture("p2z40-river-z050-afternoon-dyn.png")
	_grid_check(pd, "p2z40-river-z050-afternoon")

	var summary := {
		"schema": "p2z40-runtime-package-check-v1",
		"status": "CANDIDATE",
		"package_dir": "MAP-PILOT-05/runtime/sun_shadow",
		"package_entry": "sun_shadow_world.gd (preload res://sun_shadow/sun_shadow_world.gd)",
		"view": [VIEW_W, VIEW_H], "warmup_frames": WARMUP, "measured_frames": FRAMES, "vsync": "disabled",
		"world_size": [4096, 2304], "world_origin": [-2048, -1152],
		"meta": meta_summary, "grid_checks": grid_checks, "perf": perf_row, "smoke": smoke_summary,
	}
	var f := FileAccess.open(OUT_DIR + "p2z40-package-check.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z40] done")
	get_tree().quit()

var missing_keys: Array = []

func _load_meta() -> void:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://sun_shadow/sprite_shadow_meta.json"))
	if not (parsed is Dictionary):
		push_error("meta json invalid")
		return
	meta_doc = parsed
	meta_sprites = meta_doc.get("sprites", {})
	missing_keys = []
	for sid in meta_sprites.keys():
		var m2: Dictionary = meta_sprites[sid]
		for k in REQUIRED_KEYS:
			if not m2.has(k):
				missing_keys.append("%s.%s" % [sid, k])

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
	active_world_root = null
	active_actor_root = null
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame

func _add_world_backdrop(world_root: Node2D) -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(_local_abs("terrain_proxy_4096x2304.png"))
	sp.centered = false
	sp.position = WORLD_ORIGIN
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	world_root.add_child(sp)

func _add_sprite_actor(info: Dictionary, parent: Node2D, flip_h: bool) -> Sprite2D:
	var tex := _load_tex(_local_abs(String(info["file"])))
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var sc: float = info["scale"]
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.flip_h = flip_h
	sp.position = (info["pos"] as Vector2) - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	return sp

func _add_house_actor(root_px: Vector2, slug: String, parent: Node2D) -> Sprite2D:
	var tex := _load_tex(_local_abs("hero-shadowless-%s.png" % slug))
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(HOUSE_K, HOUSE_K)
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * HOUSE_K
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	return sp

func _build_m8(center: Vector2, zoom: float, use_bbox: bool, ondemand: bool, culling: bool, sun: Array) -> Node2D:
	await _clear()
	var cam := center - Vector2(512.0, 288.0) / zoom
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, true, _local_abs("water_mask_2048x1152.png"))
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
	for info in world_sprites:
		p.add_sprite(info, _local_abs(String(info["file"])), String(info["cid"]))
		_add_sprite_actor(info, actor_root, bool(info["flip_x"]))
	for hi in houses.size():
		var h: Dictionary = houses[hi]
		var root_px := Vector2(float(h["x"]), float(h["y"]))
		var kind := int(h.get("roof_kind", 0))
		var slug: String = ROOF_SLUGS[clampi(kind, 0, ROOF_SLUGS.size() - 1)]
		var cid := "house-%d" % hi
		p.add_house(root_px, cid)
		_add_house_actor(root_px, slug, actor_root)
	p.set_camera(cam)
	p.set_zoom(zoom)
	p.set_culling(culling)
	p.set_sun(float(sun[0]), float(sun[1]))
	return p

func _capture(fname: String, settle: int = 8) -> void:
	for i in settle:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _grid_check(p: Node2D, phase: String) -> Dictionary:
	var mismatch := int(p.count_visible_mismatch())
	var st: Dictionary = p.get_stats()
	var row := {"phase": phase, "mismatch": mismatch, "visible": int(st["visible_casters"]),
		"candidates": int(st["grid_candidates"]), "cells_touched": int(st["cells_touched"]),
		"grid_cells": int(st["grid_cells"]), "casters": int(st["casters"])}
	grid_checks.append(row)
	print("[grid] %-34s mismatch=%d visible=%d cand=%d cells=%d" % [phase, mismatch, row["visible"], row["candidates"], row["cells_touched"]])
	return row

func _avg(a: Array) -> float:
	var t := 0.0
	for v in a:
		t += float(v)
	return t / maxf(1.0, float(a.size()))

func _sorted(a: Array) -> Array:
	var b := a.duplicate()
	b.sort()
	return b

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
	var s := _sorted(samples)
	var avg := _avg(s)
	var st: Dictionary = p.get_stats()
	perf_row = {
		"label": label, "mode": mode, "zoom": zoom,
		"camera_center": [snapped(center.x, 0.1), snapped(center.y, 0.1)],
		"avg_frame_ms": snapped(avg, 0.01),
		"p50_frame_ms": snapped(float(s[int(s.size() / 2)]), 0.01),
		"p95_frame_ms": snapped(float(s[int(floor(float(s.size()) * 0.95))]), 0.01),
		"max_frame_ms": snapped(float(s[s.size() - 1]), 0.01),
		"est_fps": snapped(1000.0 / maxf(0.001, avg), 0.1),
		"casters": int(st["casters"]), "visible_casters": int(st["visible_casters"]),
		"grid_candidates": int(st["grid_candidates"]), "cells_touched": int(st["cells_touched"]),
		"rect_area_mpx": st["shadow_quad_area_mpx"],
		"draw_calls": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
	}
	print("[perf] %s avg=%.2fms p95=%.2fms visible=%d cand=%d" % [label, avg, perf_row["p95_frame_ms"], perf_row["visible_casters"], perf_row["grid_candidates"]])

func _run_smoke(p: Node2D) -> void:
	var tmpl: Dictionary = templates["l3-tree-broadleaf-3q-b"]
	var info: Dictionary = tmpl.duplicate()
	info["pos"] = Vector2(-700.0, -430.0)
	info["scale"] = float(tmpl["scale"])
	info["flip_x"] = true
	var cid := String(p.add_sprite(info, _local_abs(String(info["file"])), "smoke-sprite"))
	var hpos := Vector2(-650.0, -410.0)
	var hid := String(p.add_house(hpos, "smoke-house"))
	var sp_node := _add_sprite_actor(info, active_actor_root, true)
	var h_node := _add_house_actor(hpos, "plaster-tile", active_actor_root)
	await _capture("p2z40-smoke-1-added-dyn.png")
	var m_added := _grid_check(p, "p2z40-smoke-added")
	var stats_added: Dictionary = p.get_stats()
	sp_node.queue_free()
	h_node.queue_free()
	var ok_s := bool(p.remove_caster(cid))
	var ok_h := bool(p.remove_caster(hid))
	await _capture("p2z40-smoke-2-removed-dyn.png")
	var m_removed := _grid_check(p, "p2z40-smoke-removed")
	var double_ok := bool(p.remove_caster(cid))
	smoke_summary = {
		"added_sprite_id": cid, "added_house_id": hid,
		"remove_sprite_ok": ok_s, "remove_house_ok": ok_h,
		"double_remove_returns_false": not double_ok,
		"visible_after_add": m_added["visible"], "visible_after_remove": m_removed["visible"],
		"casters_after_add": int(stats_added["casters"]), "casters_after_remove": int(p.get_stats()["casters"]),
		"grid_mismatch_added": m_added["mismatch"], "grid_mismatch_removed": m_removed["mismatch"],
	}
	print("[smoke] add ok=%s/%s remove ok=%s/%s double_returns_false=%s casters %d -> %d mismatch=%d/%d" % [cid != "", hid != "", str(ok_s), str(ok_h), str(not double_ok), int(stats_added["casters"]), int(p.get_stats()["casters"]), int(m_added["mismatch"]), int(m_removed["mismatch"])])