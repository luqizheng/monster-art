extends Node2D
# p2z33: performance stress for the p2z31 unified sun-shadow pipeline (1024x576, Forward+).
# Compares naive (p2z30 per-layer blend_mul) vs unified (coverage SubViewport + soft-cap composite)
# on: (a) real p2z10 forest layout map-fit overview (~760 casters at 0.25 scale),
#     (b) dense 1x game-size visible casters: N = 100 / 300 / 600 + 10 hero houses.
# Synthetic grass/village backdrop, not an art asset. Probe only.

const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const P2Z29_TEX := "res://../godot-harness-p2z29-hero-engine-shadow/textures/"
const P2Z30_SHADERS := "res://../godot-harness-p2z30-sun-shadow/"
const VIEW_W := 1024
const VIEW_H := 576
const GROUND_Y := 0.766044
const CAL_K := 0.90
const BASE_K := 0.653
const HOUSE_K := 0.03022
const ANCHOR_TEX := Vector2(768.0, 1002.0)
const TEX_HALF := Vector2(768.0, 768.0)
const PX_PER_UNIT_AT_K1 := 21.6
const HOUSE_HALF_SIZE := Vector2(17.0, 12.0)
const HOUSE_CONTACT_LEN := 3.6
const HOUSE_CAST_LEN := 10.2
const WARMUP := 20
const FRAMES := 90

const SUN := {"az": 27.0, "elev": 54.0}
const TREE_TINT := Vector3(0.44, 0.49, 0.55)
const HOUSE_TINT := Vector3(0.46, 0.43, 0.40)
const UNIFIED_TINT := Vector3(0.43, 0.47, 0.50)

const META := {
	"l3-tree-broadleaf-3q-b": {"file": "l3-tree-broadleaf-3q-b-game-64px-warm.png", "anchor": Vector2(1.7, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-broadleaf-3q-c": {"file": "l3-tree-broadleaf-3q-c-game-68px-warm.png", "anchor": Vector2(-1.5, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-tree-conifer-3q-a": {"file": "l3-tree-conifer-3q-a-game-64px-warm.png", "anchor": Vector2(0.8, -31.0), "strength": 0.95, "sigma_f": 0.12, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-forest-cluster-3q-c": {"file": "l3-forest-cluster-3q-c-game-144px-warm.png", "anchor": Vector2(-0.5, -58.5), "strength": 0.95, "sigma_f": 0.09, "taper": 0.30, "cx_f": 0.34, "cy_f": 0.10},
	"l3-bush-3q-e": {"file": "l3-bush-3q-e-game-32px-warm.png", "anchor": Vector2(1.0, -9.5), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
	"l3-rock-scree-3q-b": {"file": "l3-rock-scree-3q-b-game-50px.png", "anchor": Vector2(2.7, -14.0), "strength": 0.50, "sigma_f": 0.16, "taper": 0.15, "cx_f": 0.12, "cy_f": 0.03},
	"l3-reed-bundle-a": {"file": "l3-reed-bundle-a-game-30px-warm.png", "anchor": Vector2(0.0, 0.0), "strength": 0.62, "sigma_f": 0.18, "taper": 0.20, "cx_f": 0.12, "cy_f": 0.03},
}
const ID_ORDER := ["l3-tree-broadleaf-3q-b", "l3-tree-broadleaf-3q-c", "l3-tree-conifer-3q-a", "l3-forest-cluster-3q-c", "l3-bush-3q-e", "l3-rock-scree-3q-b", "l3-reed-bundle-a"]

var coverage_sprite_shader: Shader
var coverage_hero_shader: Shader
var composite_shader: Shader
var naive_sprite_shader: Shader
var naive_hero_shader: Shader
var tex_cache: Dictionary = {}
var crown_cache: Dictionary = {}
var sun_dir := Vector2(cos(deg_to_rad(27.0)), sin(deg_to_rad(27.0)))
var shear := Vector2(cos(deg_to_rad(27.0)), sin(deg_to_rad(27.0)) * 0.766044) * (0.90 / tan(deg_to_rad(54.0)))
var len_scale := 1.0

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	coverage_sprite_shader = load("res://sprite_shadow_coverage.gdshader")
	coverage_hero_shader = load("res://hero_shadow_coverage.gdshader")
	composite_shader = load("res://shadow_composite.gdshader")
	naive_sprite_shader = _load_shader_source(P2Z30_SHADERS + "sprite_sun_shadow.gdshader")
	naive_hero_shader = _load_shader_source(P2Z30_SHADERS + "hero_sun_shadow.gdshader")
	len_scale = (0.90 / tan(deg_to_rad(54.0))) / 0.653
	for id in ID_ORDER:
		var abs_path := _local_abs(String(META[id]["file"]))
		var tex := _load_tex(abs_path)
		tex_cache[id] = tex
		var raw := Image.load_from_file(abs_path)
		crown_cache[id] = float(_alpha_bbox(raw).size.x)

	var layout = JSON.parse_string(FileAccess.get_file_as_string("res://forest-layout.json"))
	var layout_sprites: Array = layout.get("sprites", []) if layout is Dictionary else []
	var mapfit: Array = []
	for s in layout_sprites:
		var sid := String(s.get("id", ""))
		if not META.has(sid):
			continue
		var wx := float(s.get("x", 0.0))
		var wy := float(s.get("y", 0.0))
		mapfit.append({
			"id": sid,
			"pos": Vector2((wx + 2048.0) * 0.25, (wy + 1152.0) * 0.25),
			"scale": float(s.get("scale", 1.0)) * 0.25,
		})
	var houses: Array = []
	var slugs := ["plaster-tile", "timber-thatch", "stone-shingle", "plaster-tile", "plaster-tile-wing", "timber-thatch", "stone-shingle", "plaster-tile", "timber-thatch", "stone-shingle"]
	for i in slugs.size():
		var th := deg_to_rad(108.0 + i * 36.0)
		houses.append({"slug": slugs[i], "root": Vector2(392.0 + 160.0 * cos(th), 300.0 + 56.0 * sin(th))})

	var dense_cases: Array = []
	for n in [100, 300, 600]:
		dense_cases.append(_make_dense(n, layout_sprites))

	var results: Array = []
	# quick GPU/warm-up pass (not recorded)
	await _run_case("warmup", "unified", mapfit, [], "", false, results, false)
	# (a) real layout map-fit overview
	for mode in ["naive", "unified"]:
		await _run_case("mapfit-760", mode, mapfit, [], "p2z33-mapfit-%s.png" % mode, true, results, true)
	# (b) dense 1x game-size visible casters
	for c in dense_cases:
		for mode in ["naive", "unified"]:
			var fname := ""
			if int(c["n"]) == 600:
				fname = "p2z33-dense600-%s.png" % mode
			await _run_case("dense-%d" % int(c["n"]), mode, c["sprites"], houses, fname, true, results, true)
	var summary := {
		"schema": "p2z33-shadow-perf-v1",
		"status": "CANDIDATE / synthetic stress probe, not an art asset",
		"view": [VIEW_W, VIEW_H],
		"warmup_frames": WARMUP,
		"measured_frames": FRAMES,
		"vsync": "disabled",
		"cases": results,
	}
	var f := FileAccess.open(OUT_DIR + "p2z33-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z33] done, cases=%d" % results.size())
	get_tree().quit()

func _make_dense(n: int, layout_sprites: Array) -> Dictionary:
	# deterministic jittered grid across the 1024x576 viewport at 1x game-size sprite scale
	var out: Array = []
	var cols := int(ceil(sqrt(float(n) * 1024.0 / 576.0)))
	var rows := int(ceil(float(n) / float(cols)))
	var cell_w := float(VIEW_W) / float(cols)
	var cell_h := float(VIEW_H) / float(rows)
	for i in n:
		var c := i % cols
		var r := int(i / cols)
		var h1 := fmod(sin(float(i) * 12.9898) * 43758.5453, 1.0)
		var h2 := fmod(sin(float(i) * 78.233) * 12543.123, 1.0)
		h1 = abs(h1)
		h2 = abs(h2)
		var pos := Vector2((c + 0.5 + (h1 - 0.5) * 0.75) * cell_w, (r + 0.5 + (h2 - 0.5) * 0.75) * cell_h)
		var src_id := "l3-tree-broadleaf-3q-b"
		if layout_sprites.size() > 0:
			var ls = layout_sprites[(i * 7) % layout_sprites.size()]
			var cand := String(ls.get("id", ""))
			if META.has(cand):
				src_id = cand
		var sc := 0.62 + 0.34 * float(i % 7) / 6.0
		out.append({"id": src_id, "pos": pos, "scale": sc})
	return {"n": n, "sprites": out}

func _run_case(label: String, mode: String, sprites: Array, houses: Array, fname: String, take_shot: bool, results: Array, record: bool) -> void:
	await _clear()
	_add_backdrop()
	var layer_host: Node = self
	var sv: SubViewport = null
	if mode == "naive":
		for info in sprites:
			_add_sprite(info, "naive", self)
		for h in houses:
			_add_house(h, "naive", self)
		for c in get_children():
			if c is ColorRect:
				c.z_index = 1
	else:
		sv = SubViewport.new()
		sv.size = Vector2i(VIEW_W, VIEW_H)
		sv.transparent_bg = true
		sv.disable_3d = true
		sv.gui_disable_input = true
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		if "use_hdr_2d" in sv:
			sv.use_hdr_2d = true
		add_child(sv)
		layer_host = sv
		for info in sprites:
			_add_sprite(info, "unified", sv)
		for h in houses:
			_add_house(h, "unified", sv)
		_add_composite(sv)
	# warm-up
	for i in WARMUP:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var samples: Array = []
	for i in FRAMES:
		var t0 := Time.get_ticks_usec()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		samples.append(float(Time.get_ticks_usec() - t0) / 1000.0)
	samples.sort()
	var total := 0.0
	for v in samples:
		total += float(v)
	var avg: float = total / float(samples.size())
	var p95: float = samples[int(floor(float(samples.size()) * 0.95))]
	var row := {
		"case": label,
		"mode": mode,
		"casters": sprites.size(),
		"houses": houses.size(),
		"avg_frame_ms": snapped(avg, 0.01),
		"p50_frame_ms": snapped(samples[int(samples.size() / 2)], 0.01),
		"p95_frame_ms": snapped(p95, 0.01),
		"min_frame_ms": snapped(samples[0], 0.01),
		"max_frame_ms": snapped(samples[samples.size() - 1], 0.01),
		"est_fps": snapped(1000.0 / max(0.001, avg), 0.1),
		"draw_calls": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"primitives": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"video_mem_mb": snapped(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 0.1),
		"texture_mem_mb": snapped(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1),
	}
	if record:
		results.append(row)
		print("[perf] %-12s %-7s casters=%-3d avg=%.2fms p95=%.2fms fps=%.1f draw=%d" % [label, mode, row["casters"], row["avg_frame_ms"], row["p95_frame_ms"], row["est_fps"], row["draw_calls"]])
	if take_shot and fname != "":
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _add_composite(sv: SubViewport) -> void:
	var comp := ColorRect.new()
	comp.position = Vector2.ZERO
	comp.size = Vector2(VIEW_W, VIEW_H)
	comp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cmat := ShaderMaterial.new()
	cmat.shader = composite_shader
	cmat.set_shader_parameter("shadow_buf", sv.get_texture())
	cmat.set_shader_parameter("water_mask", _load_tex(_local_abs("backdrop_village_1024x576.png")))
	cmat.set_shader_parameter("rect_size", Vector2(VIEW_W, VIEW_H))
	cmat.set_shader_parameter("apply_water_cut", false)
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

func _make_shadow_rect(shader: Shader, layer_host: Node) -> ColorRect:
	var cr := ColorRect.new()
	cr.position = Vector2.ZERO
	cr.size = Vector2(VIEW_W, VIEW_H)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = shader
	cr.material = mat
	layer_host.add_child(cr)
	return cr

func _add_sprite(info: Dictionary, mode: String, layer_host: Node) -> void:
	var sid := String(info["id"])
	var m: Dictionary = META[sid]
	var tex: ImageTexture = tex_cache[sid]
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = m["anchor"]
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
	mat.set_shader_parameter("rect_size", Vector2(VIEW_W, VIEW_H))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("scale", sc)
	mat.set_shader_parameter("tex_size", ts)
	mat.set_shader_parameter("root_canvas", root_canvas)
	mat.set_shader_parameter("shear", shear)
	mat.set_shader_parameter("squash_y", 0.72)
	mat.set_shader_parameter("crown_px", crown_cache[sid])
	mat.set_shader_parameter("cx_f", m["cx_f"])
	mat.set_shader_parameter("cy_f", m["cy_f"])
	mat.set_shader_parameter("sigma_f", m["sigma_f"])
	mat.set_shader_parameter("taper", m["taper"])
	mat.set_shader_parameter("strength", m["strength"])
	mat.set_shader_parameter("flip_x", false)

	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = true
	sp.scale = Vector2(sc, sc)
	sp.position = root_px - (root_canvas - ts * 0.5) * sc
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _add_house(info: Dictionary, mode: String, layer_host: Node) -> void:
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
	mat.set_shader_parameter("rect_size", Vector2(VIEW_W, VIEW_H))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", k * PX_PER_UNIT_AT_K1)
	mat.set_shader_parameter("yaw", 0.45)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("sun_dir", sun_dir)
	mat.set_shader_parameter("contact_len", HOUSE_CONTACT_LEN * len_scale)
	mat.set_shader_parameter("cast_len", HOUSE_CAST_LEN * len_scale)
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