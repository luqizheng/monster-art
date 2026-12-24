extends Node2D
# p2z35: unified sun-shadow pipeline candidate v2 (dynamic sun-driven bbox + on-demand SubViewport).
# Reuses the p2z31 shader math; shadow rects are recomputed per caster for the current sun.
# Scenes: p2z32 village 1x (10 houses + 12 sprites, water cut ON) and p2z34 dense-600 (600 sprites + 10 houses).
# Compares full-screen reference vs dynamic bbox, captures 3 suns, runs runtime sun sweep + perf.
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

const SUNS := [
	["afternoon", 27.0, 54.0],
	["noon", 65.0, 72.0],
	["evening", 14.0, 44.0],
]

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
}

var houses: Array = []
var dense_sprites: Array = []
var layout_sprites: Array = []
var tex_cache: Dictionary = {}
var perf_rows: Array = []
var sweep_rows: Array = []
var active_pipeline: Node2D = null

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://village-scale-layout.json"))
	if parsed is Dictionary:
		houses = parsed.get("houses", [])
	var forest = JSON.parse_string(FileAccess.get_file_as_string("res://forest-layout.json"))
	if forest is Dictionary:
		layout_sprites = forest.get("sprites", [])
	dense_sprites = _make_dense(600)

	for scene in ["village", "dense-600"]:
		for s in SUNS:
			var key := String(s[0])
			await _run_case(scene, key, 0.0, 0.0, false, false, "p2z35-%s-%s-full.png" % [scene, key], key == "afternoon")
			await _run_case(scene, key, 0.0, 0.0, true, true, "p2z35-%s-%s-dyn.png" % [scene, key], key == "afternoon")
		await _run_case(scene, "afternoon", 0.0, 0.0, true, false, "", true)

	await _village_sweep()
	await _dense_redraw_cost()

	var summary := {
		"schema": "p2z35-dynamic-shadow-v1",
		"status": "CANDIDATE / synthetic test scenes, not art assets",
		"view": [VIEW_W, VIEW_H],
		"warmup_frames": WARMUP,
		"measured_frames": FRAMES,
		"vsync": "disabled",
		"suns": SUNS,
		"perf": perf_rows,
		"sweep": sweep_rows,
	}
	var f := FileAccess.open(OUT_DIR + "p2z35-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z35] done")
	get_tree().quit()

func _sun_by_key(key: String) -> Array:
	for s in SUNS:
		if String(s[0]) == key:
			return s
	return SUNS[0]

func _file_of(sid: String) -> String:
	if sid.begins_with("l3-"):
		return String(META[sid]["file"])
	return sid

func _make_dense(n: int) -> Array:
	var out: Array = []
	var cols := int(ceil(sqrt(float(n) * 1024.0 / 576.0)))
	var rows := int(ceil(float(n) / float(cols)))
	var cell_w := float(VIEW_W) / float(cols)
	var cell_h := float(VIEW_H) / float(rows)
	for i in n:
		var c := i % cols
		var r := int(i / cols)
		var h1: float = absf(fmod(sin(float(i) * 12.9898) * 43758.5453, 1.0))
		var h2: float = absf(fmod(sin(float(i) * 78.233) * 12543.123, 1.0))
		var pos := Vector2((c + 0.5 + (h1 - 0.5) * 0.75) * cell_w, (r + 0.5 + (h2 - 0.5) * 0.75) * cell_h)
		var src_id := "l3-tree-broadleaf-3q-b"
		if layout_sprites.size() > 0:
			var ls = layout_sprites[(i * 7) % layout_sprites.size()]
			var cand := String(ls.get("id", ""))
			if META.has(cand):
				src_id = cand
		var sc := 0.62 + 0.34 * float(i % 7) / 6.0
		var m: Dictionary = META[src_id]
		out.append({"id": src_id, "file": String(m["file"]), "anchor": m["anchor"],
			"pos": pos, "scale": sc, "strength": m["strength"], "sigma_f": m["sigma_f"],
			"taper": m["taper"], "cx_f": m["cx_f"], "cy_f": m["cy_f"]})
	return out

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
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame

func _add_backdrop(fname: String) -> void:
	var sp := Sprite2D.new()
	sp.texture = _load_tex(_local_abs(fname))
	sp.centered = false
	sp.position = Vector2.ZERO
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	add_child(sp)

func _add_sprite_actor(info: Dictionary) -> void:
	var tex := _load_tex(_local_abs(String(info["file"])))
	if tex == null:
		return
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = info["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var root_px: Vector2 = info["pos"]
	var sc: float = info["scale"]
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.position = root_px - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _add_house_actor(info: Dictionary) -> void:
	var root_px := Vector2(float(info["root"][0]), float(info["root"][1]))
	var tex := _load_tex(_p2z29_abs("hero-shadowless-%s.png" % String(info["slug"])))
	if tex == null:
		return
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(HOUSE_K, HOUSE_K)
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * HOUSE_K
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _build(scene_name: String, sun_key: String, use_bbox: bool, ondemand: bool) -> Node2D:
	await _clear()
	var p := Pipeline.new()
	add_child(p)
	var water_cut: bool = scene_name == "village"
	p.configure(Vector2i(VIEW_W, VIEW_H), use_bbox, ondemand, water_cut, _local_abs("water_mask_1024x576.png"))
	_add_backdrop("backdrop_village_1024x576.png")
	if scene_name == "village":
		for info in SPRITES:
			p.add_sprite(info, _local_abs(String(info["file"])))
			_add_sprite_actor(info)
		for h in houses:
			var root_px := Vector2(float(h["root"][0]), float(h["root"][1]))
			p.add_house(root_px)
			_add_house_actor(h)
	else:
		for info in dense_sprites:
			p.add_sprite(info, _local_abs(String(info["file"])))
			_add_sprite_actor(info)
		for h in houses:
			var root_px := Vector2(float(h["root"][0]), float(h["root"][1]))
			p.add_house(root_px)
			_add_house_actor(h)
	var s := _sun_by_key(sun_key)
	p.set_sun(float(s[1]), float(s[2]))
	active_pipeline = p
	return p

func _capture(fname: String, settle: int = 8) -> void:
	for i in settle:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _measure(p: Node2D, label: String, extra: Dictionary, warm: int = WARMUP, frames: int = FRAMES) -> void:
	for i in warm:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var samples: Array = []
	for i in frames:
		var t0 := Time.get_ticks_usec()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		samples.append(float(Time.get_ticks_usec() - t0) / 1000.0)
	samples.sort()
	var total := 0.0
	for v in samples:
		total += float(v)
	var avg: float = total / float(samples.size())
	var stats: Dictionary = p.get_stats()
	var row := {
		"label": label,
		"mode": "full" if not bool(stats["use_bbox"]) else ("dyn-always" if not bool(stats["ondemand"]) else "dyn-ondemand"),
		"sun": "%s(az%s,elev%s)" % [extra.get("sun", ""), stats["sun_az"], stats["sun_elev"]],
		"casters": stats["casters"],
		"rect_area_mpx": stats["shadow_quad_area_mpx"],
		"avg_frame_ms": snapped(avg, 0.01),
		"p50_frame_ms": snapped(float(samples[int(samples.size() / 2)]), 0.01),
		"p95_frame_ms": snapped(float(samples[int(floor(float(samples.size()) * 0.95))]), 0.01),
		"min_frame_ms": snapped(float(samples[0]), 0.01),
		"max_frame_ms": snapped(float(samples[samples.size() - 1]), 0.01),
		"est_fps": snapped(1000.0 / maxf(0.001, avg), 0.1),
		"draw_calls": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"primitives": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"video_mem_mb": snapped(float(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)) / 1048576.0, 0.1),
	}
	perf_rows.append(row)
	print("[perf] %-10s %-12s casters=%-3d avg=%.2fms p95=%.2fms fps=%.1f area=%.2fMpx draw=%d" % [label, String(row["mode"]), int(row["casters"]), row["avg_frame_ms"], row["p95_frame_ms"], row["est_fps"], row["rect_area_mpx"], row["draw_calls"]])

func _run_case(scene_name: String, sun_key: String, _a: float, _b: float, use_bbox: bool, ondemand: bool, shot: String, do_perf: bool) -> void:
	var p: Node2D = await _build(scene_name, sun_key, use_bbox, ondemand)
	if shot != "":
		await _capture(shot)
	if do_perf:
		var label := "%s-%s" % [scene_name, "full" if not use_bbox else ("dyn-always" if not ondemand else "dyn-ondemand")]
		await _measure(p, label, {"sun": sun_key})

func _village_sweep() -> void:
	var p: Node2D = await _build("village", "afternoon", true, true)
	await _capture("p2z35-village-sweep-0-afternoon.png")
	var steps := [["noon", 65.0, 72.0], ["evening", 14.0, 44.0], ["afternoon", 27.0, 54.0]]
	for i in steps.size():
		var st: Array = steps[i]
		var t0 := Time.get_ticks_usec()
		p.set_sun(float(st[1]), float(st[2]))
		var cpu_ms := float(Time.get_ticks_usec() - t0) / 1000.0
		var img_name := "p2z35-village-sweep-%d-%s.png" % [i + 1, String(st[0])]
		await _capture(img_name, 4)
		sweep_rows.append({"label": "village-sweep", "step": String(st[0]), "set_sun_cpu_ms": snapped(cpu_ms, 0.01), "shot": img_name})

func _dense_redraw_cost() -> void:
	var p: Node2D = await _build("dense-600", "afternoon", true, true)
	for i in WARMUP:
		await get_tree().process_frame
	var seq := [[65.0, 72.0], [14.0, 44.0], [27.0, 54.0], [65.0, 72.0], [14.0, 44.0], [27.0, 54.0],
		[65.0, 72.0], [14.0, 44.0], [27.0, 54.0], [65.0, 72.0], [14.0, 44.0], [27.0, 54.0]]
	var frame_ms: Array = []
	var cpu_ms: Array = []
	for st in seq:
		var t0 := Time.get_ticks_usec()
		p.set_sun(float(st[0]), float(st[1]))
		var cpu := float(Time.get_ticks_usec() - t0) / 1000.0
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dt := float(Time.get_ticks_usec() - t0) / 1000.0
		cpu_ms.append(cpu)
		frame_ms.append(dt)
	var fs := frame_ms.duplicate()
	fs.sort()
	var cs := cpu_ms.duplicate()
	cs.sort()
	var ft := 0.0
	for v in frame_ms:
		ft += float(v)
	var ct := 0.0
	for v in cpu_ms:
		ct += float(v)
	sweep_rows.append({
		"label": "dense-600-sun-switch", "casters": p.get_stats()["casters"], "samples": seq.size(),
		"set_sun_cpu_avg_ms": snapped(ct / float(seq.size()), 0.01),
		"set_sun_cpu_max_ms": snapped(float(cs[cs.size() - 1]), 0.01),
		"redraw_frame_avg_ms": snapped(ft / float(seq.size()), 0.01),
		"redraw_frame_p95_ms": snapped(float(fs[int(floor(float(fs.size()) * 0.95))]), 0.01),
		"redraw_frame_max_ms": snapped(float(fs[fs.size() - 1]), 0.01),
	})
	print("[sweep] dense-600 sun switch cpu=%.2fms frame=%.2fms" % [ct / float(seq.size()), ft / float(seq.size())])