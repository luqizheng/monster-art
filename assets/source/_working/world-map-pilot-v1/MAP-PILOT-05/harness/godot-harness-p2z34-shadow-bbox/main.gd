extends Node2D
# p2z34: bounded-quad shadow optimization. Each caster's shadow ColorRect is sized to the projected
# shadow bounding box instead of the full 1024x576 viewport; shader math is identical (quad_origin offset).
# Compares naive (p2z30) / full-screen unified (p2z31) / bbox unified across mapfit-760 and dense 100/300/600.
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

var coverage_sprite_full: Shader
var coverage_hero_full: Shader
var coverage_sprite_bbox: Shader
var coverage_hero_bbox: Shader
var composite_shader: Shader
var naive_sprite_shader: Shader
var naive_hero_shader: Shader
var tex_cache: Dictionary = {}
var crown_cache: Dictionary = {}
var bbox_cache: Dictionary = {}
var sun_dir := Vector2(cos(deg_to_rad(27.0)), sin(deg_to_rad(27.0)))
var shear := Vector2(cos(deg_to_rad(27.0)), sin(deg_to_rad(27.0)) * 0.766044) * (0.90 / tan(deg_to_rad(54.0)))
var len_scale := 1.0

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	coverage_sprite_full = load("res://sprite_shadow_coverage_full.gdshader")
	coverage_hero_full = load("res://hero_shadow_coverage_full.gdshader")
	coverage_sprite_bbox = load("res://sprite_shadow_coverage_bbox.gdshader")
	coverage_hero_bbox = load("res://hero_shadow_coverage_bbox.gdshader")
	composite_shader = load("res://shadow_composite.gdshader")
	naive_sprite_shader = _load_shader_source(P2Z30_SHADERS + "sprite_sun_shadow.gdshader")
	naive_hero_shader = _load_shader_source(P2Z30_SHADERS + "hero_sun_shadow.gdshader")
	len_scale = (0.90 / tan(deg_to_rad(54.0))) / 0.653
	for id in ID_ORDER:
		var abs_path := _local_abs(String(META[id]["file"]))
		var tex := _load_tex(abs_path)
		tex_cache[id] = tex
		var raw := Image.load_from_file(abs_path)
		var bb := _alpha_bbox(raw)
		bbox_cache[id] = _alpha_support_bbox(raw)
		crown_cache[id] = float(bb.size.x)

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

	var cases: Array = [
		{"label": "mapfit-760", "sprites": mapfit, "houses": []},
		{"label": "dense-100", "sprites": _make_dense(100, layout_sprites), "houses": houses},
		{"label": "dense-300", "sprites": _make_dense(300, layout_sprites), "houses": houses},
		{"label": "dense-600", "sprites": _make_dense(600, layout_sprites), "houses": houses},
	]
	var results: Array = []
	# warm-up pass (not recorded)
	await _run_case("warmup", "bbox", mapfit, [], "", false, results)
	for c in cases:
		for mode in ["naive", "full", "bbox"]:
			var fname := ""
			if String(c["label"]) in ["mapfit-760", "dense-600"]:
				fname = "p2z34-%s-%s.png" % [String(c["label"]), mode]
			await _run_case(String(c["label"]), mode, c["sprites"], c["houses"], fname, true, results)
	for mode in ["naive", "full", "bbox"]:
		var fname := "p2z34-dense-100-%s.png" % mode
		await _shot_only("dense-100", mode, cases[1]["sprites"], cases[1]["houses"], fname)
		await _shot_only("dense-300", mode, cases[2]["sprites"], cases[2]["houses"], "p2z34-dense-300-%s.png" % mode)
	var summary := {
		"schema": "p2z34-shadow-bbox-perf-v1",
		"status": "CANDIDATE / synthetic stress probe, not an art asset",
		"view": [VIEW_W, VIEW_H],
		"warmup_frames": WARMUP,
		"measured_frames": FRAMES,
		"vsync": "disabled",
		"cases": results,
	}
	var f := FileAccess.open(OUT_DIR + "p2z34-perf-results.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	f.close()
	print("[p2z34] done, cases=%d" % results.size())
	get_tree().quit()

func _shot_only(label: String, mode: String, sprites: Array, houses: Array, fname: String) -> void:
	await _clear()
	_add_backdrop()
	await _build_scene(mode, sprites, houses)
	for i in 10:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _make_dense(n: int, layout_sprites: Array) -> Array:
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
		out.append({"id": src_id, "pos": pos, "scale": sc})
	return out

func _build_scene(mode: String, sprites: Array, houses: Array) -> void:
	if mode == "naive":
		for info in sprites:
			_add_sprite(info, "naive", self)
		for h in houses:
			_add_house(h, "naive", self)
		for c in get_children():
			if c is ColorRect:
				c.z_index = 1
	else:
		var sv := SubViewport.new()
		sv.size = Vector2i(VIEW_W, VIEW_H)
		sv.transparent_bg = true
		sv.disable_3d = true
		sv.gui_disable_input = true
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		if "use_hdr_2d" in sv:
			sv.use_hdr_2d = true
		add_child(sv)
		for info in sprites:
			_add_sprite(info, mode, sv)
		for h in houses:
			_add_house(h, mode, sv)
		_add_composite(sv)

func _run_case(label: String, mode: String, sprites: Array, houses: Array, fname: String, take_shot: bool, results: Array) -> void:
	await _clear()
	_add_backdrop()
	await _build_scene(mode, sprites, houses)
	var quad_area := 0.0
	for c in get_children():
		if c is ColorRect and c.position.y >= 0.0:
			pass
	for node in _all_shadow_rects(self):
		quad_area += float(node.size.x * node.size.y)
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
		"shadow_quad_area_px": int(quad_area),
		"video_mem_mb": snapped(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 0.1),
		"texture_mem_mb": snapped(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1),
	}
	results.append(row)
	print("[perf] %-11s %-5s casters=%-3d avg=%.2fms p95=%.2fms fps=%.1f area=%.1fMpx draw=%d" % [label, mode, row["casters"], row["avg_frame_ms"], row["p95_frame_ms"], row["est_fps"], quad_area / 1000000.0, row["draw_calls"]])
	if take_shot and fname != "":
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))

func _all_shadow_rects(n: Node) -> Array:
	var out: Array = []
	for c in n.get_children():
		if c is ColorRect and c.material is ShaderMaterial:
			var m: ShaderMaterial = c.material
			if m.shader == coverage_sprite_full or m.shader == coverage_hero_full or m.shader == coverage_sprite_bbox or m.shader == coverage_hero_bbox or m.shader == naive_sprite_shader or m.shader == naive_hero_shader:
				out.append(c)
		if c is SubViewport:
			out.append_array(_all_shadow_rects(c))
	return out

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

func _crop_rect(r: Rect2) -> Rect2:
	var x0: float = floorf(r.position.x) - 2.0
	var y0: float = floorf(r.position.y) - 2.0
	var x1: float = ceilf(r.end.x) + 2.0
	var y1: float = ceilf(r.end.y) + 2.0
	x0 = clampf(x0, 0.0, float(VIEW_W))
	y0 = clampf(y0, 0.0, float(VIEW_H))
	x1 = clampf(x1, 0.0, float(VIEW_W))
	y1 = clampf(y1, 0.0, float(VIEW_H))
	if x1 <= x0 or y1 <= y0:
		return Rect2(0, 0, 0, 0)
	return Rect2(x0, y0, x1 - x0, y1 - y0)

func _make_shadow_rect(shader: Shader, layer_host: Node, mode: String, rect: Rect2) -> ColorRect:
	var cr := ColorRect.new()
	if mode == "bbox":
		cr.position = rect.position
		cr.size = rect.size
	else:
		cr.position = Vector2.ZERO
		cr.size = Vector2(VIEW_W, VIEW_H)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = shader
	if mode == "bbox":
		mat.set_shader_parameter("quad_origin", rect.position)
		mat.set_shader_parameter("rect_size", rect.size)
	else:
		mat.set_shader_parameter("rect_size", Vector2(VIEW_W, VIEW_H))
	cr.material = mat
	layer_host.add_child(cr)
	return cr

func _sprite_bbox(info: Dictionary) -> Rect2:
	var sid := String(info["id"])
	var m: Dictionary = META[sid]
	var tex: ImageTexture = tex_cache[sid]
	var ts := Vector2(tex.get_meta("img_size"))
	var anchor: Vector2 = m["anchor"]
	var root_canvas: Vector2 = ts * 0.5 - anchor
	var root_px: Vector2 = info["pos"]
	var sc: float = info["scale"]
	var bb: Rect2i = bbox_cache[sid]
	var crown: float = float(bb.size.x)
	var c := Vector2(float(m["cx_f"]), float(m["cy_f"])) * crown
	var r: float = maxf(float(m["sigma_f"]) * crown, 0.6)
	var margin: float = r * 1.5 + 1.0
	var gmin := Vector2(bb.position) - root_canvas - Vector2(margin, margin) + c
	var gmax := Vector2(bb.position + bb.size) - root_canvas + Vector2(margin, margin) + c
	return Rect2(root_px + gmin * sc, (gmax - gmin) * sc)

func _house_bbox(root_px: Vector2) -> Rect2:
	var k := HOUSE_K
	var ppu := k * PX_PER_UNIT_AT_K1
	var hx := HOUSE_HALF_SIZE.x + 0.9
	var hy := HOUSE_HALF_SIZE.y + 0.9
	var cy := cos(0.45)
	var sy := sin(0.45)
	var ax: float = absf(hx * cy) + absf(hy * sy)
	var ay: float = absf(hx * sy) + absf(hy * cy)
	var margin: float = 2.8 * 1.05 + 1.2
	var c1 := sun_dir * (HOUSE_CONTACT_LEN * len_scale)
	var c2 := sun_dir * (HOUSE_CAST_LEN * len_scale)
	var gmin := Vector2(min(c1.x, c2.x) - ax - margin, min(c1.y, c2.y) - ay - margin)
	var gmax := Vector2(max(c1.x, c2.x) + ax + margin, max(c1.y, c2.y) + ay + margin)
	# g -> screen: sx = root.x + g.x*ppu ; sy = root.y + g.y*ground_y*ppu
	var p0 := Vector2(root_px.x + gmin.x * ppu, root_px.y + gmin.y * GROUND_Y * ppu)
	var p1 := Vector2(root_px.x + gmax.x * ppu, root_px.y + gmax.y * GROUND_Y * ppu)
	return Rect2(p0, p1 - p0)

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
	var rect := Rect2(0, 0, VIEW_W, VIEW_H)
	if mode == "bbox":
		rect = _crop_rect(_sprite_bbox(info))
	if mode == "naive":
		cr = _make_shadow_rect(naive_sprite_shader, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
		mat.set_shader_parameter("tint", TREE_TINT)
	elif mode == "full":
		cr = _make_shadow_rect(coverage_sprite_full, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
	else:
		cr = _make_shadow_rect(coverage_sprite_bbox, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
	mat.set_shader_parameter("sprite_tex", tex)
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
	if mode == "full" or mode == "bbox":
		if not (mat.shader == naive_sprite_shader):
			mat.set_shader_parameter("rect_size", rect.size)
			if mode == "bbox":
				mat.set_shader_parameter("quad_origin", rect.position)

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
	var rect := Rect2(0, 0, VIEW_W, VIEW_H)
	if mode == "bbox":
		rect = _crop_rect(_house_bbox(root_px))
	if mode == "naive":
		cr = _make_shadow_rect(naive_hero_shader, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
		mat.set_shader_parameter("tint", HOUSE_TINT)
		mat.set_shader_parameter("strength", 0.95)
		mat.set_shader_parameter("cast_level", 0.74)
	elif mode == "full":
		cr = _make_shadow_rect(coverage_hero_full, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
	else:
		cr = _make_shadow_rect(coverage_hero_bbox, layer_host, mode, rect)
		mat = cr.material as ShaderMaterial
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", crop_px_per_unit(k))
	mat.set_shader_parameter("yaw", 0.45)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HOUSE_HALF_SIZE)
	mat.set_shader_parameter("sun_dir", sun_dir)
	mat.set_shader_parameter("contact_len", HOUSE_CONTACT_LEN * len_scale)
	mat.set_shader_parameter("cast_len", HOUSE_CAST_LEN * len_scale)
	if mode != "naive":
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

func crop_px_per_unit(k: float) -> float:
	return k * PX_PER_UNIT_AT_K1