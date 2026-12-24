extends Node2D
# p2z36: pipeline v3 validation - world-space camera culling + incremental caster updates + flip_x.
# A) World mapfit-760 at 1x map scale (4096x2304 world, 1024x576 camera): full ref vs dyn culled at
#    3 camera centers, perf full / dyn-always cull / dyn-always no-cull / dyn-ondemand, 60-frame camera pan.
# B) Village 1x: incremental update_sprite_transform (move/scale/flip_x) + update_house_position
#    vs fresh rebuild and full-screen reference, afternoon + evening.
# Synthetic test scenes only; CANDIDATE probe, not an art asset.

const Pipeline := preload("res://shadow_sun_pipeline.gd")
const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const P2Z29_TEX := "res://../godot-harness-p2z29-hero-engine-shadow/textures/"
const VIEW_W := 1024
const VIEW_H := 576
const WARMUP := 20
const FRAMES := 90
const HOUSE_K := 0.03022
const ANCHOR_TEX := Vector2(768.0, 1002.0)
const TEX_HALF := Vector2(768.0, 768.0)
const SUN_AFTERNOON := [27.0, 54.0]
const SUN_EVENING := [14.0, 44.0]
const WORLD_CENTERS := [Vector2(0, 0), Vector2(620, -180), Vector2(-880, 420)]

const SPRITES := [
	{"name": "forest-cluster-1", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(118, 120), "scale": 0.50, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "forest-cluster-2", "file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "pos": Vector2(215, 90), "scale": 0.46, "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "conifer-nw", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(244, 214), "scale": 0.70, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "broadleaf-ne", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(560, 228), "scale": 0.72, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "broadleaf-sw", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(204, 386), "scale": 0.70, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "conifer-n", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(340, 168), "scale": 0.66, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "broadleaf-se", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(640, 396), "scale": 0.72, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "bush-se", "file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "pos": Vector2(532, 352), "scale": 0.80, "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	{"name": "rock-sw", "file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "pos": Vector2(140, 462), "scale": 0.75, "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03},
	{"name": "pond-bank-tree", "file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "pos": Vector2(566, 500), "scale": 0.70, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "river-bank-conifer", "file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "pos": Vector2(864, 246), "scale": 0.70, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	{"name": "river-bank-broadleaf", "file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "pos": Vector2(832, 420), "scale": 0.70, "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
]

const META := {
	"l3-tree-broadleaf-3q-b": {"file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-broadleaf-3q-c": {"file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-conifer-3q-a": {"file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-forest-cluster-3q-c": {"file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-bush-3q-e": {"file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	"l3-rock-scree-3q-b": {"file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03},
	"l3-reed-bundle-a": {"file": "l3-reed-bundle-a-game-30px-warm.png", "anchor": Vector2(0.0, 0.0), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
}

var houses: Array = []
var world_sprites: Array = []
var actor_map: Dictionary = {}
var tex_cache: Dictionary = {}
var perf_rows: Array = []
var pan_row: Dictionary = {}
var incremental_rows: Array = []
var active_pipeline: Node2D = null
var active_world_root: Node2D = null

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://village-scale-layout.json"))
	if parsed is Dictionary:
		houses = parsed.get("houses", [])
	var forest = JSON.parse_string(FileAccess.get_file_as_string("res://forest-layout.json"))
	if forest is Dictionary:
		var layout: Array = forest.get("sprites", [])
		var idx := 0
		for s in layout:
			var sid := String(s.get("id", ""))
			if not META.has(sid):
				continue
			var m: Dictionary = META[sid]
			world_sprites.append({"cid": "w-%d" % idx, "id": sid, "file": String(m["file"]),
				"anchor": m["anchor"], "pos": Vector2(float(s.get("x", 0.0)), float(s.get("y", 0.0))),
				"scale": float(s.get("scale", 1.0)), "strength": m["strength"], "sigma_f": m["sigma_f"],
				"taper": m["taper"], "cx_f": m["cx_f"], "cy_f": m["cy_f"],
				"flip_x": bool(s.get("flip", false))})
			idx += 1
	print("[p2z36] world sprites = %d" % world_sprites.size())

	# ---------- A. world camera + culling ----------
	for i in WORLD_CENTERS.size():
		var center: Vector2 = WORLD_CENTERS[i]
		var cam := center - Vector2(512.0, 288.0)
		var pf: Node2D = await _build_world(cam, false, false, false, SUN_AFTERNOON)
		await _capture("p2z36-world-cam%d-full.png" % i)
		if i == 0:
			await _measure(pf, "world-full", "full", center)
		var pd: Node2D = await _build_world(cam, true, true, true, SUN_AFTERNOON)
		await _capture("p2z36-world-cam%d-dyn.png" % i)
		if i == 0:
			await _measure(pd, "world-dyn-ondemand-cull", "dyn-ondemand", center)
	var p_always: Node2D = await _build_world(WORLD_CENTERS[0] - Vector2(512.0, 288.0), true, false, true, SUN_AFTERNOON)
	await _measure(p_always, "world-dyn-always-cull", "dyn-always", WORLD_CENTERS[0])
	var p_nocull: Node2D = await _build_world(WORLD_CENTERS[0] - Vector2(512.0, 288.0), true, false, false, SUN_AFTERNOON)
	await _measure(p_nocull, "world-dyn-always-nocull", "dyn-always", WORLD_CENTERS[0])

	# ---------- B. 60-frame camera pan (ondemand, culling) ----------
	var p_pan: Node2D = await _build_world(WORLD_CENTERS[0] - Vector2(512.0, 288.0), true, true, true, SUN_AFTERNOON)
	for i in WARMUP:
		await get_tree().process_frame
	var pan_frames: Array = []
	var pan_cpu: Array = []
	var pan_vis: Array = []
	var pan_center: Vector2 = WORLD_CENTERS[0]
	for i in 60:
		pan_center += Vector2(6.0, -3.0)
		var cam2 := pan_center - Vector2(512.0, 288.0)
		var t0 := Time.get_ticks_usec()
		p_pan.set_camera(cam2)
		if active_world_root != null:
			active_world_root.position = -cam2
		var cpu := float(Time.get_ticks_usec() - t0) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t0) / 1000.0
		pan_cpu.append(cpu)
		pan_frames.append(dt)
		pan_vis.append(int(p_pan.get_stats()["visible_casters"]))
	pan_row = _stats_row("world-pan-60f", pan_frames, "pan:set_camera+redraw", pan_center)
	pan_row["set_camera_cpu_avg_ms"] = snapped(_avg(pan_cpu), 0.01)
	pan_row["set_camera_cpu_max_ms"] = snapped(_sorted(pan_cpu)[pan_cpu.size() - 1], 0.01)
	pan_row["visible_casters_min"] = pan_vis.min()
	pan_row["visible_casters_max"] = pan_vis.max()
	print("[pan] avg=%.2fms p95=%.2fms cpu=%.3fms vis=%d..%d" % [pan_row["avg_frame_ms"], pan_row["p95_frame_ms"], pan_row["set_camera_cpu_avg_ms"], pan_vis.min(), pan_vis.max()])
	await RenderingServer.frame_post_draw
	var pimg := get_viewport().get_texture().get_image()
	pimg.save_png(ProjectSettings.globalize_path(OUT_DIR + "p2z36-world-pan-end-dyn.png"))
	var pf_end: Node2D = await _build_world(pan_center - Vector2(512.0, 288.0), false, false, false, SUN_AFTERNOON)
	await _capture("p2z36-world-pan-end-full.png")

	# ---------- C. village incremental transforms + flip_x ----------
	await _village_incremental()

	var summary := {
		"schema": "p2z36-camera-incremental-v1",
		"status": "CANDIDATE / synthetic test scenes, not art assets",
		"view": [VIEW_W, VIEW_H], "warmup_frames": WARMUP, "measured_frames": FRAMES, "vsync": "disabled",
		"world_sprites": world_sprites.size(),
		"perf": perf_rows, "pan": pan_row, "incremental": incremental_rows,
	}
	var f := FileAccess.open(OUT_DIR + "p2z36-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z36] done")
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

func _local_abs(name: String) -> String:
	return ProjectSettings.globalize_path(TEX_DIR + name)

func _p2z29_abs(name: String) -> String:
	return ProjectSettings.globalize_path(P2Z29_TEX + name)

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

func _clear() -> void:
	active_pipeline = null
	active_world_root = null
	actor_map.clear()
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame

func _add_backdrop() -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(_local_abs("backdrop_village_1024x576.png"))
	sp.centered = false
	sp.position = Vector2.ZERO
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	add_child(sp)

func _add_sprite_actor(info: Dictionary, parent: Node2D, flip_h: bool) -> Sprite2D:
	var tex := _load_tex(_local_abs(String(info["file"])))
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var root_px: Vector2 = info["pos"]
	var sc: float = info["scale"]
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.flip_h = flip_h
	sp.position = root_px - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	return sp

func _add_house_actor(root_px: Vector2, slug: String, parent: Node2D) -> Sprite2D:
	var tex := _load_tex(_p2z29_abs("hero-shadowless-%s.png" % slug))
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(HOUSE_K, HOUSE_K)
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * HOUSE_K
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	parent.add_child(sp)
	return sp

func _build_world(cam: Vector2, use_bbox: bool, ondemand: bool, culling: bool, sun: Array) -> Node2D:
	await _clear()
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, false, _local_abs("water_mask_1024x576.png"))
	_add_backdrop()
	var world_root := Node2D.new()
	world_root.position = -cam
	add_child(world_root)
	active_world_root = world_root
	var actor_root := Node2D.new()
	world_root.add_child(actor_root)
	for info in world_sprites:
		p.add_sprite(info, _local_abs(String(info["file"])), String(info["cid"]))
		var sp := _add_sprite_actor(info, actor_root, bool(info["flip_x"]))
		sp.name = String(info["cid"])
	p.set_camera(cam)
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

func _measure(p: Node2D, label: String, mode: String, center: Vector2) -> void:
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
	var stats: Dictionary = p.get_stats()
	row["casters"] = stats["casters"]
	row["visible_casters"] = stats["visible_casters"]
	row["culled_casters"] = stats["culled_casters"]
	row["rect_area_mpx"] = stats["shadow_quad_area_mpx"]
	row["culling"] = stats["culling"]
	row["draw_calls"] = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	row["primitives"] = int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	perf_rows.append(row)
	print("[perf] %-26s casters=%d visible=%d area=%.3fMpx avg=%.2fms p95=%.2fms draw=%d" % [label, int(row["casters"]), int(row["visible_casters"]), row["rect_area_mpx"], row["avg_frame_ms"], row["p95_frame_ms"], int(row["draw_calls"])])

func _build_village(use_bbox: bool, ondemand: bool, layout: Array, house_layout: Array, sun: Array) -> Node2D:
	await _clear()
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, true, _local_abs("water_mask_1024x576.png"))
	_add_backdrop()
	var actor_root := Node2D.new()
	add_child(actor_root)
	for info in layout:
		var cid := String(info["name"])
		p.add_sprite(info, _local_abs(String(info["file"])), cid)
		var sp := _add_sprite_actor(info, actor_root, bool(info.get("flip_x", false)))
		actor_map[cid] = sp
	for hi in house_layout.size():
		var h: Dictionary = house_layout[hi]
		var root_px := Vector2(float(h["root"][0]), float(h["root"][1]))
		var cid := "house-%d" % hi
		p.add_house(root_px, cid)
		actor_map[cid] = _add_house_actor(root_px, String(h["slug"]), actor_root)
	p.set_sun(float(sun[0]), float(sun[1]))
	active_pipeline = p
	return p

func _village_incremental() -> void:
	var layout: Array = []
	for info in SPRITES:
		var d: Dictionary = info.duplicate(true)
		d["name"] = String(info["name"])
		d["flip_x"] = false
		layout.append(d)
	var hlayout: Array = houses.duplicate(true)
	var p: Node2D = await _build_village(true, true, layout, hlayout, SUN_AFTERNOON)

	# sprite updates: cid, new_pos, new_scale, flip_x
	var sprite_updates := [
		{"name": "conifer-nw", "pos": Vector2(300, 250), "scale": 0.85, "flip": true},
		{"name": "broadleaf-ne", "pos": Vector2(470, 210), "scale": 0.60, "flip": true},
		{"name": "conifer-n", "pos": Vector2(310, 190), "scale": 0.55, "flip": false},
		{"name": "river-bank-conifer", "pos": Vector2(864, 246), "scale": 0.70, "flip": true},
		{"name": "pond-bank-tree", "pos": Vector2(590, 480), "scale": 0.85, "flip": false},
	]
	var house_updates := [{"id": "house-0", "pos": Vector2(350, 372)}, {"id": "house-5", "pos": Vector2(452, 252)}]
	for su in sprite_updates:
		var cid := String(su["name"])
		var t0 := Time.get_ticks_usec()
		var ok: bool = p.update_sprite_transform(cid, su["pos"], float(su["scale"]), bool(su["flip"]))
		var us := Time.get_ticks_usec() - t0
		incremental_rows.append({"kind": "sprite", "id": cid, "ok": ok, "cpu_us": us})
		for info in layout:
			if String(info["name"]) == cid:
				info["pos"] = su["pos"]
				info["scale"] = su["scale"]
				info["flip_x"] = su["flip"]
				break
		var sp := actor_map[cid] as Sprite2D
		var vfile: String = _file_for(cid)
		var tex: ImageTexture = _load_tex(_local_abs(vfile))
		var ts := Vector2(tex.get_meta("img_size"))
		var anchor: Vector2 = _anchor_for(cid)
		var root_canvas: Vector2 = ts * 0.5 - anchor
		var npos: Vector2 = su["pos"]
		var nscale: float = su["scale"]
		sp.scale = Vector2(nscale, nscale)
		sp.flip_h = bool(su["flip"])
		sp.position = npos - (root_canvas - ts * 0.5) * nscale
	for hu in house_updates:
		var cid := String(hu["id"])
		var t0 := Time.get_ticks_usec()
		var ok: bool = p.update_house_position(cid, hu["pos"])
		var us := Time.get_ticks_usec() - t0
		incremental_rows.append({"kind": "house", "id": cid, "ok": ok, "cpu_us": us})
		var idx := int(cid.split("-")[1])
		var hpos: Vector2 = hu["pos"]
		hlayout[idx]["root"] = [hpos.x, hpos.y]
		var sp := actor_map[cid] as Sprite2D
		sp.position = hpos - (ANCHOR_TEX - TEX_HALF) * HOUSE_K
	await _capture("p2z36-village-incremental-dyn-afternoon.png")
	p.set_sun(float(SUN_EVENING[0]), float(SUN_EVENING[1]))
	await _capture("p2z36-village-incremental-dyn-evening.png", 4)

	var pf_after: Node2D = await _build_village(true, true, layout, hlayout, SUN_AFTERNOON)
	await _capture("p2z36-village-incremental-fresh-afternoon.png")
	var pf_eve: Node2D = await _build_village(true, true, layout, hlayout, SUN_EVENING)
	await _capture("p2z36-village-incremental-fresh-evening.png")
	var pfull_after: Node2D = await _build_village(false, false, layout, hlayout, SUN_AFTERNOON)
	await _capture("p2z36-village-incremental-full-afternoon.png")
	var pfull_eve: Node2D = await _build_village(false, false, layout, hlayout, SUN_EVENING)
	await _capture("p2z36-village-incremental-full-evening.png")
	print("[inc] done updates=%d" % incremental_rows.size())

func _file_for(cid: String) -> String:
	for info in SPRITES:
		if String(info["name"]) == cid:
			return String(info["file"])
	return ""

func _anchor_for(cid: String) -> Vector2:
	for info in SPRITES:
		if String(info["name"]) == cid:
			return info["anchor"]
	return Vector2.ZERO