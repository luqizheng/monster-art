extends Node2D
# p2z37: M8 real-layout full-map backfill probe for the p2z36 sun-shadow pipeline.
# Uses the REAL M8 data frozen in MAP-PILOT-05:
#   - forest-layout.json = M8-FOREST/validation/forest-layout-p2z2.json (1007 vegetation nodes, 10 types)
#   - village-layout.json = M8-FOREST/validation/village-layout-p2z10.json (12 village houses)
# World 4096x2304 at 1x map scale (1024x576 camera = max zoom-in), terrain proxy upscaled from the
# clean M7 offline stitch composite (2048x1152 -> 4096x2304), water mask M7 2048x1152 mapped to world.
# Hero houses are shown at their natural p2z29 scale (smaller than the p2z10 procedural footprints);
# missing shadow META for conifer-b / bush-d / reed-cattail are family proxies for this probe only.
# Outputs: full-screen reference vs dynamic bbox+cull at 4 real cameras, perf, pan, sun sweep.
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
const SUN_AFTERNOON := [27.0, 54.0]
const SUN_NOON := [65.0, 72.0]
const SUN_EVENING := [14.0, 44.0]
const ROOF_SLUGS := ["plaster-tile", "timber-thatch", "stone-shingle"]

const CAMERAS := [
	{"key": "village", "center": Vector2(-820, -460), "suns": ["afternoon", "noon", "evening"]},
	{"key": "river-bank", "center": Vector2(120, 120), "suns": ["afternoon", "evening"]},
	{"key": "field-upper", "center": Vector2(-1460, -760), "suns": ["afternoon"]},
	{"key": "forest-east", "center": Vector2(600, 150), "suns": ["afternoon"]},
]

const SUNS := {
	"afternoon": {"az": 27.0, "elev": 54.0},
	"noon": {"az": 65.0, "elev": 72.0},
	"evening": {"az": 14.0, "elev": 44.0},
}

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
var tex_cache: Dictionary = {}
var perf_rows: Array = []
var pan_row: Dictionary = {}
var sweep_row: Dictionary = {}
var active_pipeline: Node2D = null
var active_world_root: Node2D = null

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
			world_sprites.append({"cid": "m8-%d" % idx, "id": sid, "file": String(m["file"]),
				"anchor": m["anchor"], "pos": Vector2(float(s.get("x", 0.0)), float(s.get("y", 0.0))),
				"scale": float(s.get("scale", 1.0)), "strength": m["strength"], "sigma_f": m["sigma_f"],
				"taper": m["taper"], "cx_f": m["cx_f"], "cy_f": m["cy_f"],
				"flip_x": bool(s.get("flip", false))})
			idx += 1
	print("[p2z37] world sprites=%d houses=%d total=%d" % [world_sprites.size(), houses.size(), world_sprites.size() + houses.size()])

	# ---------- A. real cameras: full reference vs dyn bbox+cull ----------
	for cam_def in CAMERAS:
		var key := String(cam_def["key"])
		var center: Vector2 = cam_def["center"]
		var cam := center - Vector2(512.0, 288.0)
		var sun_names: Array = cam_def["suns"]
		for sn in sun_names:
			var sun_name := String(sn)
			var sun: Array = [SUNS[sun_name]["az"], SUNS[sun_name]["elev"]]
			var pf: Node2D = await _build_m8(cam, false, false, false, sun)
			if key == "village" and sun_name == "afternoon":
				await _measure(pf, "m8-village-full", "full", center)
			await _capture("p2z37-%s-%s-full.png" % [key, sun_name])
			var pd: Node2D = await _build_m8(cam, true, true, true, sun)
			if key == "village" and sun_name == "afternoon":
				await _measure(pd, "m8-village-dyn-ondemand-cull", "dyn-ondemand", center)
			if key == "river-bank" and sun_name == "afternoon":
				await _measure(pd, "m8-river-dyn-ondemand-cull", "dyn-ondemand", center)
			await _capture("p2z37-%s-%s-dyn.png" % [key, sun_name])
			if key == "river-bank" and sun_name == "afternoon":
				var p_wo: Node2D = await _build_m8(cam, true, true, true, sun, false)
				await _capture("p2z37-river-bank-afternoon-dyn-wateroff.png")

	# extra dyn-always variants for the village camera (same convention as p2z35/36)
	var cam0 := Vector2(-820, -460) - Vector2(512.0, 288.0)
	var p_always: Node2D = await _build_m8(cam0, true, false, true, SUN_AFTERNOON)
	await _measure(p_always, "m8-village-dyn-always-cull", "dyn-always", Vector2(-820, -460))
	var p_nocull: Node2D = await _build_m8(cam0, true, false, false, SUN_AFTERNOON)
	await _measure(p_nocull, "m8-village-dyn-always-nocull", "dyn-always", Vector2(-820, -460))

	# ---------- B. 60-frame camera pan across real M8 village/river area ----------
	var p_pan: Node2D = await _build_m8(cam0, true, true, true, SUN_AFTERNOON)
	for i in WARMUP:
		await get_tree().process_frame
	var pan_frames: Array = []
	var pan_cpu: Array = []
	var pan_vis: Array = []
	var pan_center: Vector2 = Vector2(-820, -460)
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
	pan_row = _stats_row("m8-pan-60f", pan_frames, "pan:set_camera+redraw", pan_center)
	pan_row["set_camera_cpu_avg_ms"] = snapped(_avg(pan_cpu), 0.01)
	pan_row["set_camera_cpu_max_ms"] = snapped(_sorted(pan_cpu)[pan_cpu.size() - 1], 0.01)
	pan_row["visible_casters_min"] = pan_vis.min()
	pan_row["visible_casters_max"] = pan_vis.max()
	print("[pan] avg=%.2fms p95=%.2fms cpu=%.3fms vis=%d..%d" % [pan_row["avg_frame_ms"], pan_row["p95_frame_ms"], pan_row["set_camera_cpu_avg_ms"], pan_vis.min(), pan_vis.max()])
	await RenderingServer.frame_post_draw
	var pimg := get_viewport().get_texture().get_image()
	pimg.save_png(ProjectSettings.globalize_path(OUT_DIR + "p2z37-pan-end-dyn.png"))
	var pf_end: Node2D = await _build_m8(pan_center - Vector2(512.0, 288.0), false, false, false, SUN_AFTERNOON)
	await _capture("p2z37-pan-end-full.png")

	# ---------- C. dynamic sun switch cost over all 1019 casters (12 alternations) ----------
	var p_sun: Node2D = await _build_m8(cam0, true, true, true, SUN_AFTERNOON)
	for i in WARMUP:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var sun_cpu: Array = []
	var sun_e2e: Array = []
	for i in 12:
		var target: Array = SUN_EVENING if i % 2 == 0 else SUN_AFTERNOON
		var t0 := Time.get_ticks_usec()
		p_sun.set_sun(float(target[0]), float(target[1]))
		var cpu := float(Time.get_ticks_usec() - t0) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t0) / 1000.0
		sun_cpu.append(cpu)
		sun_e2e.append(dt)
	sweep_row = {
		"label": "m8-sun-switch-12x",
		"casters": world_sprites.size() + houses.size(),
		"set_sun_cpu_avg_ms": snapped(_avg(sun_cpu), 0.01),
		"set_sun_cpu_max_ms": snapped(_sorted(sun_cpu)[sun_cpu.size() - 1], 0.01),
		"redraw_e2e_avg_ms": snapped(_avg(sun_e2e), 0.01),
		"redraw_e2e_max_ms": snapped(_sorted(sun_e2e)[sun_e2e.size() - 1], 0.01),
	}
	print("[sun] cpu avg=%.2f max=%.2f e2e avg=%.2f max=%.2f" % [sweep_row["set_sun_cpu_avg_ms"], sweep_row["set_sun_cpu_max_ms"], sweep_row["redraw_e2e_avg_ms"], sweep_row["redraw_e2e_max_ms"]])

	var summary := {
		"schema": "p2z37-m8-backfill-v1",
		"status": "CANDIDATE / real M8 layout over proxy terrain, not art assets",
		"view": [VIEW_W, VIEW_H], "warmup_frames": WARMUP, "measured_frames": FRAMES, "vsync": "disabled",
		"world_size": [4096, 2304], "world_origin": [-2048, -1152],
		"world_sprites": world_sprites.size(), "houses": houses.size(),
		"terrain_proxy": "M7 stitch-offline-composite-2048x1152 + M7 water/road/field masks (water alpha matches shadow cut smoothstep 0.10..0.35) upscaled x2 LANCZOS to 4096x2304",
		"water_mask": "M7 water-mask-2048x1152.png mapped to world [-2048,-1152]+[4096,2304]",
		"perf": perf_rows, "pan": pan_row, "sun_sweep": sweep_row,
	}
	var f := FileAccess.open(OUT_DIR + "p2z37-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z37] done")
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

func _build_m8(cam: Vector2, use_bbox: bool, ondemand: bool, culling: bool, sun: Array, p_water_cut: bool = true) -> Node2D:
	await _clear()
	var p := Pipeline.new()
	add_child(p)
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, p_water_cut, _local_abs("water_mask_2048x1152.png"))
	p.set_water_world(WORLD_ORIGIN, WORLD_SIZE)
	var world_root := Node2D.new()
	world_root.position = -cam
	add_child(world_root)
	active_world_root = world_root
	_add_world_backdrop(world_root)
	var actor_root := Node2D.new()
	world_root.add_child(actor_root)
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
	print("[perf] %-30s casters=%d visible=%d area=%.3fMpx avg=%.2fms p95=%.2fms draw=%d" % [label, int(row["casters"]), int(row["visible_casters"]), row["rect_area_mpx"], row["avg_frame_ms"], row["p95_frame_ms"], int(row["draw_calls"])])