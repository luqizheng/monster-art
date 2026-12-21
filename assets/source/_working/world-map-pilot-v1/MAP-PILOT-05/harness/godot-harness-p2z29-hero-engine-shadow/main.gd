extends Node2D
# p2z29: hero-house engine-drawn shadow probe.
# Loads the four shadowless RGBA hero-house sprites (p2z29a, NO baked shadow) and draws the ground shadow
# procedurally with hero_shadow.gdshader (footprint 34x24, yaw 0.45, 40-degree ground squash, light from upper-left).
# Screenshots:
#   - closeup 2x2 on village grass crop (k=0.25)
#   - village map 1x scale (k=0.03022, same placement/scale as p2z28)
#   - strength variants 0.55 / 0.80 / 1.00 for plaster-tile closeup
# CANDIDATE probe only; not an approved asset, not integrated into the game repository.

const TEX_DIR := "res://textures/"
const OUT_DIR := "res://shots/"
const SLUGS := ["plaster-tile", "stone-shingle", "timber-thatch", "plaster-tile-wing"]
const ANCHOR_TEX := Vector2(768.0, 1002.0)  # footprint-centre root in 1536x1536 sprite (p2z28 calibration)
const TEX_HALF := Vector2(768.0, 768.0)
const PX_PER_UNIT_AT_K1 := 21.6            # 1536 output = 1.5 x p2z24 1024 render at 14.4 px/world unit
const GROUND_Y := 0.766044                 # cos(40 deg)
const YAW := 0.45
const HALF_SIZE := Vector2(17.0, 12.0)     # 34 x 24 world units footprint
const VIEW := Vector2i(1024, 1024)
const VIEW_GRASS_K := 0.25
const VIEW_VILLAGE_K := 0.03022            # same uniform map scale as p2z28
const VILLAGE_BG_Y := 224                  # 1024x576 backdrop centred vertically in 1024x1024 viewport

var shadow_shader: Shader

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	shadow_shader = load("res://hero_shadow.gdshader")
	await _shot_closeup()
	await _shot_village()
	await _shot_strength_variants()
	print("[p2z29] done")
	get_tree().quit()

func _tex(name: String) -> ImageTexture:
	var img := Image.load_from_file(ProjectSettings.globalize_path(TEX_DIR + name))
	if img == null or img.is_empty():
		push_error("load failed: " + name)
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func _clear() -> void:
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame

func _add_backdrop(name: String, pos: Vector2) -> void:
	var sp := Sprite2D.new()
	sp.texture = _tex(name)
	sp.centered = false
	sp.position = pos
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 0
	add_child(sp)

func _add_shadow(root_px: Vector2, k: float, strength: float) -> void:
	var cr := ColorRect.new()
	cr.position = Vector2.ZERO
	cr.size = Vector2(VIEW)
	cr.color = Color(1, 1, 1, 1)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = shadow_shader
	mat.set_shader_parameter("rect_size", Vector2(VIEW))
	mat.set_shader_parameter("root_px", root_px)
	mat.set_shader_parameter("px_per_unit", k * PX_PER_UNIT_AT_K1)
	mat.set_shader_parameter("yaw", YAW)
	mat.set_shader_parameter("ground_y", GROUND_Y)
	mat.set_shader_parameter("half_size", HALF_SIZE)
	mat.set_shader_parameter("strength", strength)
	cr.material = mat
	cr.z_index = 1
	add_child(cr)

func _add_house(slug: String, root_px: Vector2, k: float) -> void:
	var sp := Sprite2D.new()
	sp.texture = _tex("hero-shadowless-%s.png" % slug)
	sp.centered = true
	sp.scale = Vector2(k, k)
	sp.position = root_px - (ANCHOR_TEX - TEX_HALF) * k
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sp.z_index = 2
	add_child(sp)

func _capture(fname: String, crop: Rect2i = Rect2i()) -> void:
	for i in 10:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	if crop.size.x > 0:
		img = img.get_region(crop)
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + fname))
	print("[shot] %s %dx%d" % [fname, img.get_width(), img.get_height()])

func _shot_closeup() -> void:
	await _clear()
	_add_backdrop("backdrop_grass_1024.png", Vector2.ZERO)
	var roots := [Vector2(296, 430), Vector2(736, 430), Vector2(296, 830), Vector2(736, 830)]
	for i in SLUGS.size():
		_add_shadow(roots[i], VIEW_GRASS_K, 0.92)
		_add_house(SLUGS[i], roots[i], VIEW_GRASS_K)
	await _capture("p2z29-engine-shadow-closeup.png")

func _shot_village() -> void:
	await _clear()
	_add_backdrop("backdrop_village_1024x576.png", Vector2(0, VILLAGE_BG_Y))
	var roots := [Vector2(430, 372), Vector2(548, 360), Vector2(470, 398), Vector2(600, 345)]
	for i in SLUGS.size():
		var r: Vector2 = roots[i] + Vector2(0, VILLAGE_BG_Y)
		_add_shadow(r, VIEW_VILLAGE_K, 0.92)
		_add_house(SLUGS[i], r, VIEW_VILLAGE_K)
	await _capture("p2z29-engine-shadow-village-1x.png", Rect2i(0, VILLAGE_BG_Y, 1024, 576))

func _shot_strength_variants() -> void:
	var strengths := {"070": 0.70, "092": 0.92, "110": 1.10}
	for key in strengths.keys():
		await _clear()
		_add_backdrop("backdrop_grass_1024.png", Vector2.ZERO)
		_add_shadow(Vector2(512, 680), 0.42, float(strengths[key]))
		_add_house("plaster-tile", Vector2(512, 680), 0.42)
		await _capture("p2z29-strength-%s.png" % key)