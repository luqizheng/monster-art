extends Node2D
# p2z23：相机倾角对照探针（同一栋 p2z22 比例房屋，分别以 31° / 40° / 47° 偏离垂直的斜投影渲染）。
# 只用于判断“房屋与地图不同角度是否更接近 demo”；仍是 CANDIDATE 探针，不是正式资产。

const OUT_DIR := "res://shots"
const HERO_SCALE := 11.0
const TILTS := [31, 40, 47]
const SHOTS := [
	{"key": "plaster-tile", "roof_kind": 0, "variant": 0, "yaw": 0.45, "size": [34.0, 24.0]},
	{"key": "stone-shingle", "roof_kind": 1, "variant": 0, "yaw": 0.45, "size": [34.0, 24.0]},
	{"key": "timber-thatch", "roof_kind": 2, "variant": 0, "yaw": 0.45, "size": [34.0, 24.0]},
	{"key": "plaster-tile-wing", "roof_kind": 0, "variant": 1, "yaw": 0.45, "size": [34.0, 24.0]},
]

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	for tilt in TILTS:
		for s in SHOTS:
			var root := Node2D.new()
			root.position = Vector2(512.0, 515.0)
			root.scale = Vector2(HERO_SCALE, HERO_SCALE)
			add_child(root)
			var house := ObliqueHouse.new()
			house.tilt_deg = float(tilt)
			house.recompute_projection()
			house.house_size = Vector2(float(s["size"][0]), float(s["size"][1]))
			house.yaw = float(s["yaw"])
			house.roof_kind = int(s["roof_kind"])
			house.color_variation = 1.0
			house.variant = int(s["variant"])
			root.add_child(house)
			for i in 12:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var fname := "hero-base-%s-t%d.png" % [s["key"], int(tilt)]
			img.save_png(OUT_DIR + "/" + fname)
			print("[hero-tilt] %s %dx%d tilt=%d" % [fname, img.get_width(), img.get_height(), int(tilt)])
			root.queue_free()
			await get_tree().process_frame
	get_tree().quit()

# p2z18 31° 结构剪影探针：在 p2z17 比例材质基线上增加确定性附属坡屋体量。
# 这是 harness 内程序化候选，不是可复用建筑资产、正式 Godot 组件或真人批准结果。
class ObliqueHouse extends Node2D:
	var house_size := Vector2(36.0, 30.0)
	var yaw := 0.0
	var roof_kind := 0
	var color_variation := 1.0
	var variant := 0

	const TILT_FROM_VERTICAL_DEG := 31.0
	var tilt_deg := TILT_FROM_VERTICAL_DEG
	var ground_y := cos(deg_to_rad(TILT_FROM_VERTICAL_DEG))
	var height_y := sin(deg_to_rad(TILT_FROM_VERTICAL_DEG))

	func recompute_projection() -> void:
		ground_y = cos(deg_to_rad(tilt_deg))
		height_y = sin(deg_to_rad(tilt_deg))
	var wall_h := 26.0
	var roof_h := 26.0
	var eave := 1.5

	func _proj(lx: float, ly: float, z: float = 0.0) -> Vector2:
		var wx := lx * cos(yaw) - ly * sin(yaw)
		var wy := lx * sin(yaw) + ly * cos(yaw)
		return Vector2(wx, wy * ground_y - z * height_y)

	func _world_normal(nx: float, ny: float) -> Vector2:
		return Vector2(nx * cos(yaw) - ny * sin(yaw), nx * sin(yaw) + ny * cos(yaw))

	func _poly(points: Array, fill: Color, stroke := Color(0, 0, 0, 0), stroke_width := 0.0) -> void:
		var arr := PackedVector2Array(points)
		draw_colored_polygon(arr, fill)
		if stroke_width > 0.0:
			var outline := PackedVector2Array(points)
			outline.append(points[0])
			draw_polyline(outline, stroke, stroke_width, true)

	func _edge_point(a: Vector2, b: Vector2, t: float, z: float) -> Vector2:
		return _proj(lerp(a.x, b.x, t), lerp(a.y, b.y, t), z)

	func _edge_quad(a: Vector2, b: Vector2, t0: float, t1: float, z0: float, z1: float, col: Color) -> void:
		_poly([
			_edge_point(a, b, t0, z0),
			_edge_point(a, b, t1, z0),
			_edge_point(a, b, t1, z1),
			_edge_point(a, b, t0, z1),
		], col)

	func _draw() -> void:
		var w := house_size.x
		var d := house_size.y
		var variation := color_variation

		var roof_palettes := [
			{
				"light": Color("a85a38"), "dark": Color("783724"),
				"line": Color(0.20, 0.080, 0.045, 0.13), "ridge": Color("bd744d"),
				"edge": Color("48281d"),
			},
			{
				"light": Color("74695d"), "dark": Color("534b43"),
				"line": Color(0.12, 0.105, 0.09, 0.15), "ridge": Color("8d8173"),
				"edge": Color("39342f"),
			},
			{
				"light": Color("a7905b"), "dark": Color("806b42"),
				"line": Color(0.24, 0.19, 0.09, 0.12), "ridge": Color("b9a56c"),
				"edge": Color("51432b"),
			},
		]
		var wall_palettes := [
			{"wall": Color("b29a72"), "side": Color("7f6349"), "timber": Color("4a3326"), "stone": Color("6f6252"), "opening": Color("33241c")},
			{"wall": Color("857461"), "side": Color("5d4f42"), "timber": Color("382e28"), "stone": Color("625b52"), "opening": Color("28231f")},
			{"wall": Color("ad9564"), "side": Color("7d6344"), "timber": Color("503927"), "stone": Color("71644f"), "opening": Color("3a2a1e")},
		]
		var rp: Dictionary = roof_palettes[clampi(roof_kind, 0, roof_palettes.size() - 1)]
		var wp: Dictionary = wall_palettes[clampi(roof_kind, 0, wall_palettes.size() - 1)]
		var roof_light: Color = rp["light"] * variation
		var roof_dark: Color = rp["dark"] * variation
		var roof_line: Color = rp["line"]
		var ridge_col: Color = rp["ridge"] * variation
		var roof_edge: Color = rp["edge"]
		var wall_col: Color = wp["wall"] * variation
		var side_col: Color = wp["side"] * variation
		var timber_col: Color = wp["timber"] * variation
		var stone_col: Color = wp["stone"] * variation
		var opening_col: Color = wp["opening"]
		timber_col.a = 0.72
		var eave_shadow_col := Color(0.10, 0.070, 0.045, 0.30)

		# 地面接触影：沿用左上光、右下投影；先于墙体绘制。
		var shadow_offset := Vector2(3.0, 4.2)
		var footprint := [
			_proj(-w / 2.0, -d / 2.0) + shadow_offset,
			_proj(w / 2.0, -d / 2.0) + shadow_offset,
			_proj(w / 2.0, d / 2.0) + shadow_offset,
			_proj(-w / 2.0, d / 2.0) + shadow_offset,
		]
		_poly(footprint, Color(0.07, 0.052, 0.035, 0.18))

		# 局部四边：a→b 与外法线。相机固定在南侧（屏幕下方），只画世界法线朝 +y 的立面。
		var edges := [
			{"a": Vector2(-w / 2.0, d / 2.0), "b": Vector2(w / 2.0, d / 2.0), "n": Vector2(0, 1), "side": false},
			{"a": Vector2(w / 2.0, d / 2.0), "b": Vector2(w / 2.0, -d / 2.0), "n": Vector2(1, 0), "side": true},
			{"a": Vector2(w / 2.0, -d / 2.0), "b": Vector2(-w / 2.0, -d / 2.0), "n": Vector2(0, -1), "side": false},
			{"a": Vector2(-w / 2.0, -d / 2.0), "b": Vector2(-w / 2.0, d / 2.0), "n": Vector2(-1, 0), "side": true},
		]
		var main_edge: Dictionary = edges[0]
		var best_facing := -9.0
		for e in edges:
			var nwy := _world_normal(e["n"].x, e["n"].y).y
			if nwy > best_facing:
				best_facing = nwy
				main_edge = e

		for e in edges:
			var nwy := _world_normal(e["n"].x, e["n"].y).y
			if nwy <= 0.03:
				continue
			var a: Vector2 = e["a"]
			var b: Vector2 = e["b"]
			var face_col: Color = side_col if e["side"] else wall_col
			_poly([_proj(a.x, a.y), _proj(b.x, b.y), _proj(b.x, b.y, wall_h), _proj(a.x, a.y, wall_h)],
				face_col)
			# 檐口外挑在墙顶形成窄暗面，避免屋顶像直接贴在墙身上的薄片。
			var en: Vector2 = e["n"]
			var ea := a + en * eave
			var eb := b + en * eave
			_poly([
				_edge_point(a, b, 0.0, wall_h),
				_edge_point(a, b, 1.0, wall_h),
				_proj(eb.x, eb.y, wall_h + 0.15),
				_proj(ea.x, ea.y, wall_h + 0.15),
			], eave_shadow_col)
			# 石基与顶梁提供尺度，但在小尺度下进一步弱化木筋，避免远看变成黑色栅栏。
			_edge_quad(a, b, 0.0, 1.0, 0.0, 2.0, stone_col)
			var beam_col := Color(timber_col)
			beam_col.a = 0.34
			draw_line(_edge_point(a, b, 0.0, wall_h - 0.75), _edge_point(a, b, 1.0, wall_h - 0.75),
				beam_col, 0.65, true)
			var len := a.distance_to(b)
			var posts := maxi(2, int(round(len / 13.0)))
			var post_col := Color(timber_col)
			post_col.a = 0.24
			for i in range(posts + 1):
				var t := float(i) / float(posts)
				draw_line(_edge_point(a, b, t, 2.0), _edge_point(a, b, t, wall_h - 0.7),
					post_col, 0.5, true)

		# 主立面门窗：只在朝南程度最高的边上绘制，避免每个角度都堆满相同符号。
		var ma: Vector2 = main_edge["a"]
		var mb: Vector2 = main_edge["b"]
		var edge_len := ma.distance_to(mb)
		if wall_h * height_y >= 4.2 and edge_len >= 24.0:
			var door_w := minf(4.8, edge_len * 0.15)
			var dt := door_w / edge_len
			var door_top := wall_h * 0.47
			_edge_quad(ma, mb, 0.5 - dt / 2.0, 0.5 + dt / 2.0, 0.15, door_top, opening_col)
			draw_line(_edge_point(ma, mb, 0.5 - dt / 2.0, 0.15), _edge_point(ma, mb, 0.5 - dt / 2.0, door_top), timber_col.lightened(0.06), 0.5, true)
			draw_line(_edge_point(ma, mb, 0.5 + dt / 2.0, 0.15), _edge_point(ma, mb, 0.5 + dt / 2.0, door_top), timber_col.lightened(0.06), 0.5, true)
			draw_line(_edge_point(ma, mb, 0.5 - dt / 2.0, door_top), _edge_point(ma, mb, 0.5 + dt / 2.0, door_top), timber_col.lightened(0.06), 0.55, true)

			var win_w := minf(3.4, edge_len * 0.11) / edge_len
			var win_z0 := wall_h * 0.30
			var win_z1 := wall_h * 0.48
			var win_mid := (win_z0 + win_z1) * 0.5
			var win_positions := [0.20, 0.80] if edge_len >= 31.0 else [0.78]
			for wt in win_positions:
				if abs(wt - 0.5) < dt * 0.9:
					continue
				_edge_quad(ma, mb, wt - win_w / 2.0, wt + win_w / 2.0, win_z0, win_z1, opening_col.lightened(0.05))
				draw_line(_edge_point(ma, mb, wt, win_z0), _edge_point(ma, mb, wt, win_z1), timber_col, 0.4, true)
				draw_line(_edge_point(ma, mb, wt - win_w / 2.0, win_mid), _edge_point(ma, mb, wt + win_w / 2.0, win_mid), timber_col, 0.4, true)

		# 山墙：屋脊沿长轴；若端墙/前后墙朝向南侧，则补三角墙面。
		var ridge_x := w >= d
		if ridge_x:
			for sx in [-1.0, 1.0]:
				if _world_normal(sx, 0.0).y > 0.03:
					_poly([
						_proj(sx * w / 2.0, -d / 2.0, wall_h - 0.2),
						_proj(sx * w / 2.0, d / 2.0, wall_h - 0.2),
						_proj(sx * w / 2.0, 0.0, wall_h + roof_h),
					], side_col)
		else:
			for sy in [-1.0, 1.0]:
				if _world_normal(0.0, sy).y > 0.03:
					_poly([
						_proj(-w / 2.0, sy * d / 2.0, wall_h - 0.2),
						_proj(w / 2.0, sy * d / 2.0, wall_h - 0.2),
						_proj(0.0, sy * d / 2.0, wall_h + roof_h),
					], wall_col)

		# 双坡屋顶与低对比瓦/木/草行线。
		# p2z22：山墙端不做出挑（山墙面与屋脊齐平），只在檐口方向出檐，避免 3/4 yaw 下山墙端出现悬挑尖角。
		var rw := (w if ridge_x else d) / 2.0
		var rd := (d if ridge_x else w) / 2.0 + eave
		var ridge_half := rw
		var z0 := wall_h + 0.15
		var zr := wall_h + roof_h
		var course_fs := [0.28, 0.52, 0.76]

		if ridge_x:
			var fl := _proj(-rw, rd, z0)
			var fr := _proj(rw, rd, z0)
			var bl := _proj(-rw, -rd, z0)
			var br := _proj(rw, -rd, z0)
			var rl := _proj(-ridge_half, 0.0, zr)
			var rr := _proj(ridge_half, 0.0, zr)
			# p2z22：背面（北坡）只有在坡度角 < 相机离铅垂角（31°）时才朝向相机可见；
			# 更陡的屋坡背面不可见，必须跳过绘制，否则会从屋脊后伸出错误薄片。
			var back_pitch := atan2(roof_h, rd)
			var cam_tilt := deg_to_rad(tilt_deg)
			var back_visible := (-sin(back_pitch)) * cos(cam_tilt) + cos(back_pitch) * sin(cam_tilt) > 0.0
			_poly([fl, fr, rr, rl], roof_dark, roof_edge, 0.65)
			if back_visible:
				_poly([br, bl, rl, rr], roof_light, roof_edge, 0.65)
			for f in course_fs:
				draw_line(fl.lerp(rl, f), fr.lerp(rr, f), roof_line, 0.62, true)
				if back_visible:
					draw_line(bl.lerp(rl, f), br.lerp(rr, f), roof_line, 0.62, true)
			draw_line(rl, rr, roof_edge, 1.2, true)
			draw_line(rl + Vector2(0, -0.45), rr + Vector2(0, -0.45), ridge_col, 0.62, true)
		else:
			var lf := _proj(-rw, -rd, z0)
			var lb := _proj(-rw, rd, z0)
			var rf := _proj(rw, -rd, z0)
			var rb := _proj(rw, rd, z0)
			var rbottom := _proj(0.0, -ridge_half, zr)
			var rtop := _proj(0.0, ridge_half, zr)
			_poly([rf, rb, rtop, rbottom], roof_dark, roof_edge, 0.65)
			_poly([lb, lf, rbottom, rtop], roof_light, roof_edge, 0.65)
			for f in course_fs:
				draw_line(rf.lerp(rbottom, f), rb.lerp(rtop, f), roof_line, 0.62, true)
				draw_line(lf.lerp(rbottom, f), lb.lerp(rtop, f), roof_line, 0.62, true)
			draw_line(rbottom, rtop, roof_edge, 1.2, true)
			draw_line(rbottom + Vector2(-0.45, 0), rtop + Vector2(-0.45, 0), ridge_col, 0.62, true)

		# 少量烟囱轮廓变体：由房屋 index 确定性生成，避免每栋房屋完全同形。
		if variant % 3 == 0:
			var chimney_y_sign := 1.0 if _world_normal(0.0, 1.0).y > 0.0 else -1.0
			var chimney_x := (fmod(float(variant) * 7.31, 1.0) - 0.5) * w * 0.42
			var chimney_y := chimney_y_sign * d * 0.20
			var roof_surface_z: float = z0 + (zr - z0) * (1.0 - abs(chimney_y) / rd)
			var chimney_z0: float = roof_surface_z - 1.0
			var chimney_z1: float = zr + 2.4
			var chimney_w := 2.5
			var chimney_d := 2.0
			var c0 := Vector2(chimney_x - chimney_w / 2.0, chimney_y + chimney_d / 2.0)
			var c1 := Vector2(chimney_x + chimney_w / 2.0, chimney_y + chimney_d / 2.0)
			var c2 := Vector2(chimney_x + chimney_w / 2.0, chimney_y - chimney_d / 2.0)
			var c3 := Vector2(chimney_x - chimney_w / 2.0, chimney_y - chimney_d / 2.0)
			var chimney_edges := [
				{"a": c0, "b": c1, "n": Vector2(0, 1), "side": false},
				{"a": c1, "b": c2, "n": Vector2(1, 0), "side": true},
				{"a": c2, "b": c3, "n": Vector2(0, -1), "side": false},
				{"a": c3, "b": c0, "n": Vector2(-1, 0), "side": true},
			]
			for ce in chimney_edges:
				var cn: Vector2 = ce["n"]
				if _world_normal(cn.x, cn.y).y <= 0.03:
					continue
				var ca: Vector2 = ce["a"]
				var cb: Vector2 = ce["b"]
				var chimney_face: Color = stone_col.darkened(0.12) if ce["side"] else stone_col.darkened(0.04)
				_edge_quad(ca, cb, 0.0, 1.0, chimney_z0, chimney_z1, chimney_face)
			var cap_overhang := 0.35
			_poly([
				_proj(chimney_x - chimney_w / 2.0 - cap_overhang, chimney_y + chimney_d / 2.0 + cap_overhang, chimney_z1),
				_proj(chimney_x + chimney_w / 2.0 + cap_overhang, chimney_y + chimney_d / 2.0 + cap_overhang, chimney_z1),
				_proj(chimney_x + chimney_w / 2.0 + cap_overhang, chimney_y - chimney_d / 2.0 - cap_overhang, chimney_z1),
				_proj(chimney_x - chimney_w / 2.0 - cap_overhang, chimney_y - chimney_d / 2.0 - cap_overhang, chimney_z1),
			], roof_edge)

		# 附属坡屋：沿最可见立面的一侧外挑，形成低体量翼房/披屋剪影。
		# 只做绘制层附加体量，不改变 p2z10 的模拟 footprint、碰撞或布局 JSON。
		if (variant % 5 == 1 or variant % 5 == 3) and edge_len >= 30.0:
			var wing_t0: float = 0.05 if variant % 2 == 0 else 0.58
			var wing_t1: float = 0.42 if variant % 2 == 0 else 0.95
			var wing_width: float = edge_len * (wing_t1 - wing_t0)
			var wing_ext: float = 4.8 + fmod(float(variant) * 1.37, 1.4)
			var wing_inner_z: float = wall_h * 0.84
			var wing_outer_z: float = wall_h * 0.58
			var wn: Vector2 = main_edge["n"]
			var wing_tangent: Vector2 = (mb - ma).normalized()

			var wi0: Vector2 = ma.lerp(mb, wing_t0)
			var wi1: Vector2 = ma.lerp(mb, wing_t1)
			var wo0: Vector2 = wi0 + wn * wing_ext
			var wo1: Vector2 = wi1 + wn * wing_ext

			var wing_shadow := [
				_proj(wi0.x, wi0.y) + shadow_offset,
				_proj(wi1.x, wi1.y) + shadow_offset,
				_proj(wo1.x, wo1.y) + shadow_offset,
				_proj(wo0.x, wo0.y) + shadow_offset,
			]
			_poly(wing_shadow, Color(0.07, 0.052, 0.035, 0.13))

			var wing_is_side: bool = bool(main_edge["side"])
			var wing_wall_col: Color = side_col if wing_is_side else wall_col
			var wing_return_col: Color = wing_wall_col.darkened(0.10)

			# 两侧退回墙和外墙；屋面之后会盖住墙顶的轻微高差。
			_poly([
				_proj(wi0.x, wi0.y), _proj(wo0.x, wo0.y),
				_proj(wo0.x, wo0.y, wing_outer_z), _proj(wi0.x, wi0.y, wing_inner_z),
			], wing_return_col)
			_poly([
				_proj(wo1.x, wo1.y), _proj(wi1.x, wi1.y),
				_proj(wi1.x, wi1.y, wing_inner_z), _proj(wo1.x, wo1.y, wing_outer_z),
			], wing_return_col.darkened(0.04))
			_edge_quad(wo0, wo1, 0.0, 1.0, 0.0, wing_outer_z, wing_wall_col)
			_edge_quad(wo0, wo1, 0.0, 1.0, 0.0, 1.8, stone_col)
			var wing_beam_col := Color(timber_col)
			wing_beam_col.a = 0.30
			draw_line(_edge_point(wo0, wo1, 0.0, wing_outer_z - 0.55),
				_edge_point(wo0, wo1, 1.0, wing_outer_z - 0.55), wing_beam_col, 0.55, true)

			if wing_width >= 10.5:
				var wing_win_half: float = minf(1.35, wing_width * 0.16) / wing_width
				var wing_mid_t: float = 0.5
				_edge_quad(wo0, wo1, wing_mid_t - wing_win_half, wing_mid_t + wing_win_half,
					wall_h * 0.26, wall_h * 0.42, opening_col.lightened(0.04))
				draw_line(_edge_point(wo0, wo1, wing_mid_t, wall_h * 0.26),
					_edge_point(wo0, wo1, wing_mid_t, wall_h * 0.42), timber_col, 0.38, true)

			# 单坡屋面：接主墙高处，向外降低并略微出檐。
			var roof_t_overhang: float = 0.35
			var roof_n_overhang: float = 0.45
			var ri0: Vector2 = wi0 - wing_tangent * roof_t_overhang
			var ri1: Vector2 = wi1 + wing_tangent * roof_t_overhang
			var ro0: Vector2 = wo0 + wn * roof_n_overhang - wing_tangent * roof_t_overhang
			var ro1: Vector2 = wo1 + wn * roof_n_overhang + wing_tangent * roof_t_overhang
			var wing_roof := [
				_proj(ri0.x, ri0.y, wing_inner_z),
				_proj(ri1.x, ri1.y, wing_inner_z),
				_proj(ro1.x, ro1.y, wing_outer_z),
				_proj(ro0.x, ro0.y, wing_outer_z),
			]
			_poly(wing_roof, roof_dark.lightened(0.03), roof_edge, 0.65)
			for f in [0.34, 0.67]:
				var l0 := _proj(ri0.x, ri0.y, wing_inner_z).lerp(_proj(ro0.x, ro0.y, wing_outer_z), f)
				var l1 := _proj(ri1.x, ri1.y, wing_inner_z).lerp(_proj(ro1.x, ro1.y, wing_outer_z), f)
				draw_line(l0, l1, roof_line, 0.58, true)
			draw_line(_proj(ro0.x, ro0.y, wing_outer_z), _proj(ro1.x, ro1.y, wing_outer_z),
				roof_edge, 1.05, true)

