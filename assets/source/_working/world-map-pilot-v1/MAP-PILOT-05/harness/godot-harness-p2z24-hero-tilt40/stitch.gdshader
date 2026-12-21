shader_type canvas_item;
// M7 三地形拼接（草 / 土 / 岩）+ L4 水路 + L5 路网 + L5 农田叠加：单 pass。
// 三地形 one-hot mask（R=草 G=土 B=岩）归一后加权；水路/路网/农田各走独立 mask（不复用三通道归一）。
// 水路 mask：R=覆盖强度（软边），G=水深（0 岸→1 深）；深水/浅水按 G 插值，岸线由 R 软过渡。
// 路网 mask：R=路面覆盖（软边），G=磨损 0 边缘→1 路心；土路按 G 调色，边缘随 R 软混合。
// 农田 mask：R=地块覆盖（软边），G=作物类型 0 金麦→1 绿菜；作物按 G 调色 + 垄行纹理，边缘随 R 软混合。
// 坐标约定：w = VERTEX（0..4096 / 2304）；底图/mask uv = w/world_size；细节 uv = w/tile_<terrain>。
uniform sampler2D base_grass : filter_linear, repeat_disable;
uniform sampler2D detail_grass : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_soil : filter_linear, repeat_disable;
uniform sampler2D detail_soil : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_rock : filter_linear, repeat_disable;
uniform sampler2D detail_rock : repeat_enable, filter_linear_mipmap;
uniform sampler2D mask_tex : filter_linear, repeat_disable;
uniform sampler2D water_mask : filter_linear, repeat_disable;
uniform sampler2D road_mask : filter_linear, repeat_disable;
uniform sampler2D field_mask : filter_linear, repeat_disable;
// p2y 水面细节（程序化可平铺：R 柔和起伏 / G 脊状细纹 / B 稀疏亮点），世界 px / water_tile 采样。
uniform sampler2D water_detail : repeat_enable, filter_linear_mipmap;
uniform vec2 water_tile = vec2(256.0, 256.0);
uniform float mean_grass = 0.5396;
uniform float mean_soil = 0.3478;
uniform float mean_rock = 0.4307;
uniform vec2 world_size = vec2(4096.0, 2304.0);
uniform vec2 tile_grass = vec2(2048.0, 2048.0);
uniform vec2 tile_soil = vec2(512.0, 512.0);
uniform vec2 tile_rock = vec2(2048.0, 2048.0);
// 水色（demo 抽样起点 CANDIDATE）：shallow 灰绿浅 → deep 沉静蓝灰。
uniform vec3 water_shallow = vec3(0.373, 0.482, 0.525);
uniform vec3 water_deep = vec3(0.290, 0.388, 0.424);
// 土路色（demo 抽样起点 CANDIDATE，暖棕偏黄；混入麦田，待美术定版）：边 → 路心。
uniform vec3 road_edge = vec3(0.553, 0.470, 0.294);
uniform vec3 road_center = vec3(0.678, 0.592, 0.298);
// 农田色（demo 抽样起点 CANDIDATE）：金麦暖黄 → 绿菜植被绿。
uniform vec3 field_wheat = vec3(0.824, 0.643, 0.302);
uniform vec3 field_green = vec3(0.431, 0.518, 0.235);

varying vec2 w;

void vertex() {
	w = VERTEX;
}

vec3 terrain(sampler2D base_t, sampler2D detail_t, float mean_t, vec2 tile_t) {
	vec3 bg = texture(base_t, w / world_size).rgb;
	float lg = dot(bg, vec3(0.299, 0.587, 0.114)) / max(mean_t, 1e-4);
	return clamp(texture(detail_t, w / tile_t).rgb * lg, 0.0, 1.0);
}

void fragment() {
	vec3 m = texture(mask_tex, w / world_size).rgb;
	m = m / max(m.r + m.g + m.b, 1e-4);
	vec3 col = vec3(0.0);
	if (m.r > 0.001) { col += terrain(base_grass, detail_grass, mean_grass, tile_grass) * m.r; }
	if (m.g > 0.001) { col += terrain(base_soil, detail_soil, mean_soil, tile_soil) * m.g; }
	if (m.b > 0.001) { col += terrain(base_rock, detail_rock, mean_rock, tile_rock) * m.b; }

	// 水路叠加：wm.r 为覆盖强度（软边），wm.g 为水深；水色在浅/深之间插值，岸线随覆盖强度软混合。
	vec4 wm = texture(water_mask, w / world_size);
	float wa_raw = clamp(wm.r, 0.0, 1.0);
	float d = clamp(wm.g, 0.0, 1.0);
	vec3 water = mix(water_shallow, water_deep, smoothstep(0.0, 1.0, d));
	vec3 wd = texture(water_detail, w / water_tile).rgb;
	float deep = smoothstep(0.05, 0.45, d);
	water *= 1.0 + (wd.r - 0.5) * 0.16 * (0.5 + 0.5 * deep);
	float sheen = smoothstep(0.55, 0.95, wd.g) * deep;
	water = mix(water, vec3(0.62, 0.74, 0.78), sheen * 0.12);
	float glint = smoothstep(0.25, 0.90, wd.b) * deep;
	water = mix(water, vec3(0.80, 0.87, 0.89), glint * 0.18);
	float bank = smoothstep(0.45, 0.88, wa_raw) * (1.0 - smoothstep(0.92, 1.0, wa_raw));
	water *= 1.0 - 0.06 * bank;
	float shore = 1.0 - smoothstep(0.0, 0.22, d);
	water = mix(water, water_shallow * 1.08, shore * 0.55);
	// p2z 河岸带（PROPOSED）：水陆之间加一圈窄的湿泥->砂砾岸带（断续，不是等宽描边），水缘收窄并加极淡浅色水线。
	float wa = smoothstep(0.30, 0.70, wa_raw);
	float bpos = texture(water_detail, w / (water_tile * 1.75)).r;
	float bank_band = smoothstep(0.03, 0.22, wa_raw) * (1.0 - smoothstep(0.36, 0.62, wa_raw));
	bank_band *= 0.35 + 0.65 * smoothstep(0.28, 0.62, bpos);
	vec3 soil_t = texture(detail_soil, w / tile_soil).rgb / max(mean_soil, 1e-4);
	float grain = clamp(dot(soil_t, vec3(0.299, 0.587, 0.114)), 0.4, 1.6);
	vec3 wet_mud = vec3(0.365, 0.330, 0.245) * (0.55 + 0.45 * grain);
	vec3 sand = vec3(0.575, 0.515, 0.385) * (0.60 + 0.40 * grain);
	float wetw = smoothstep(0.10, 0.34, wa_raw);
	vec3 bank_col = mix(sand, wet_mud, wetw);
	col = mix(col, bank_col, bank_band);
	float rim = smoothstep(0.55, 0.63, wa_raw) * (1.0 - smoothstep(0.66, 0.80, wa_raw));
	rim *= 0.30 + 0.70 * smoothstep(0.40, 0.62, bpos);
	water = mix(water, vec3(0.70, 0.79, 0.80), rim * 0.17);
	col = mix(col, water, wa);

	// 路网叠加：rm.r 为路面覆盖（软边），rm.g 为磨损；土路在边/路心之间插值，边缘随覆盖软混合。
	// 路网叠在水面之上（跨河处为占位桥，本轮不做桥体/渡口）。
	vec4 rm = texture(road_mask, w / world_size);
	float ra = clamp(rm.r, 0.0, 1.0);
	float wear = clamp(rm.g, 0.0, 1.0);
	vec3 road = mix(road_edge, road_center, wear);
	// 路面细碎斑驳：低频起伏叠加极弱颗粒，避免纯色路带。
	road *= 0.95 + 0.05 * sin(w.x * 0.05) * sin(w.y * 0.043);
	// p2z7 陆地土路车辙（PROPOSED）：沿局部路向在归一化路宽两侧加低对比压实车辙；跨河水段由 wsub 淡出，桥面仍走独立木板分支。
	float wsub = smoothstep(0.10, 0.38, wa_raw);
	if (ra > 0.35 && wsub < 0.35) {
		float rmxx = 0.0, rmxy = 0.0, rmyy = 0.0;
		for (int rj = 0; rj < 2; rj++) {
			float rr = rj == 0 ? 24.0 : 48.0;
			float rw = rj == 0 ? 0.65 : 1.0;
			for (int rk = 0; rk < 12; rk++) {
				float ra0 = float(rk) * 0.5235988;
				vec2 ru = vec2(cos(ra0), sin(ra0));
				float rrv = texture(road_mask, (w + ru * rr) / world_size).r;
				rmxx += rw * rrv * ru.x * ru.x; rmxy += rw * rrv * ru.x * ru.y; rmyy += rw * rrv * ru.y * ru.y;
			}
		}
		float rth = 0.5 * atan(2.0 * rmxy, rmxx - rmyy);
		// 陆地车辙需要跟随弯道，使用连续切线；15° 量化只用于跨河桥横板，避免弯道出现折线。
		vec2 rtan = vec2(cos(rth), sin(rth));
		vec2 rnrm = vec2(-rtan.y, rtan.x);
		float raniso = sqrt(max((rmxx - rmyy) * (rmxx - rmyy) + 4.0 * rmxy * rmxy, 0.0)) / max(rmxx + rmyy, 1e-4);
		float rdir_fade = smoothstep(0.16, 0.34, raniso);
		// 沿法线扫描路面覆盖范围，估出当前截面中心与半宽；比直接用 wear 更能区分路心和两条车辙。
		float min_s = 1e3;
		float max_s = -1e3;
		for (int pk = 0; pk < 33; pk++) {
			float ps = -64.0 + float(pk) * 4.0;
			float prv = texture(road_mask, (w + rnrm * ps) / world_size).r;
			if (prv > 0.22) {
				min_s = min(min_s, ps);
				max_s = max(max_s, ps);
			}
		}
		if (max_s > min_s) {
			float center_s = (min_s + max_s) * 0.5;
			float half_w = clamp((max_s - min_s) * 0.5, 6.0, 42.0);
			float lateral = -center_s;
			float along_r = dot(w, rtan);
			// 左右辙距轻微不对称并沿纵向慢漂，避免像等距轨道线；辙痕本身宽而软，只做压实色差。
			float wander = sin(along_r * 0.028 + sin(along_r * 0.011) * 2.0);
			float track_l = half_w * (0.395 + 0.022 * wander);
			float track_r = half_w * (0.425 - 0.018 * wander);
			float track_w = clamp(half_w * 0.17, 2.4, 4.6);
			float d_l = abs(lateral - track_l);
			float d_r = abs(lateral + track_r);
			float rut_l = 1.0 - smoothstep(track_w * 0.25, track_w, d_l);
			float rut_r = 1.0 - smoothstep(track_w * 0.25, track_w, d_r);
			float rut_line = max(rut_l, rut_r);
			float patch = 0.62 + 0.22 * sin(along_r * 0.045 + 1.7) + 0.16 * sin(along_r * 0.013 + 4.2);
			float rut_vary = clamp(patch, 0.32, 1.0);
			float width_fade = 1.0 - smoothstep(40.0, 52.0, half_w);
			float shore_fade = 1.0 - smoothstep(0.05, 0.30, wsub);
			float rut = rut_line * rut_vary * rdir_fade * width_fade * shore_fade;
			vec3 rut_col = road * vec3(0.78, 0.745, 0.665);
			road = mix(road, rut_col, rut * 0.22);
			// 路心轻微干土提亮，弱化两条车辙之间的均匀色块。
			float center_dust = exp(-pow(lateral / max(half_w * 0.16, 1.0), 2.0));
			road = mix(road, vec3(0.720, 0.632, 0.392), center_dust * 0.045 * rdir_fade * width_fade * shore_fade);
		}
	}
	// p2z6 跨河桥/渡口占位 v4（PROPOSED）：在 p2z5 基础上让栏杆/立柱随桥头覆盖淡入，立柱收敛为栏杆外缘的小方点。
	if (wsub > 0.001) {
		// 桥落影：向 (-12,-6) 偏移采 road_mask，仅水面侧形成朝右下（+x/+y）的软暗带。
		float rail = smoothstep(0.15, 0.50, ra);
		float sh_r = texture(road_mask, (w - vec2(12.0, 6.0)) / world_size).r;
		col *= 1.0 - 0.34 * wsub * sh_r * (1.0 - rail) * wa;
	}
	if (wsub > 0.001 && ra > 0.001) {
		// 路向：半径 r 圆周 12 方向采 road_mask.r 二阶矩求主方向 = 路切线，再量化 15° 步进锁成常量。
		float r = 30.0;
		float mxx = 0.0, mxy = 0.0, myy = 0.0;
		for (int k = 0; k < 12; k++) {
			float a = float(k) * 0.5235988;
			vec2 u = vec2(cos(a), sin(a));
			float rv = texture(road_mask, (w + u * r) / world_size).r;
			mxx += rv * u.x * u.x; mxy += rv * u.x * u.y; myy += rv * u.y * u.y;
		}
		float th = 0.5 * atan(2.0 * mxy, mxx - myy);
		float thq = floor(th / 0.2617994 + 0.5) * 0.2617994;
		vec2 tan = vec2(cos(thq), sin(thq));
		vec2 nrm = vec2(-tan.y, tan.x);
		float along = dot(w, tan);
		float across = dot(w, nrm);
		// 横向铺板：周期 6 世界 px；板缝垂直于行进方向、略随 across 微弯；逐板独立深浅（hash，不用长周期正弦）。
		float pf = along / 6.0 + 0.30 * sin(across * 0.04);
		float idx = floor(pf);
		float h = fract(sin(idx * 12.9898 + 4.1) * 43758.5453);
		float fr = fract(pf);
		float seam = 1.0 - smoothstep(0.03, 0.14, fr);
		// 中性灰褐木色（比土路更灰、更暗一档）；逐板深浅 0.42→0.545（灰褐）。
		vec3 wood = mix(vec3(0.420, 0.355, 0.275), vec3(0.545, 0.475, 0.375), h);
		wood *= 1.0 - 0.22 * seam;
		wood *= 0.96 + 0.04 * sin(across * 0.29 + along * 0.17);
		// 栏杆只在桥跨主体上出现，靠近两岸时随 wsub 淡入/淡出，避免在水线处硬切。
		float rail_fade = smoothstep(0.16, 0.50, wsub);
		// 两侧栏杆：wear 0.28–0.70 之间为栏杆带（路肩内侧）；栏顶受光提亮、外缘压暗。
		float railm = smoothstep(0.28, 0.42, wear) * (1.0 - smoothstep(0.52, 0.70, wear));
		vec3 rail_col = vec3(0.60, 0.52, 0.40);
		wood = mix(wood, rail_col, railm * 0.85 * rail_fade);
		wood *= mix(0.78, 1.0, smoothstep(0.30, 0.50, wear));   // 栏杆外侧暗边
		// 栏杆立柱：沿桥向每 14 世界 px 一个小方点，且只落在每侧栏杆的外半幅，避免变成横贯栏杆的虚线。
		float pfr = fract((along + 7.0) / 14.0);
		float post_along = 1.0 - smoothstep(0.0, 0.14, min(pfr, 1.0 - pfr));
		float post_across = smoothstep(0.28, 0.34, wear) * (1.0 - smoothstep(0.40, 0.48, wear));
		float post = post_along * post_across * rail_fade;
		wood *= 1.0 - 0.34 * post;
		// 右下侧立面（最外缘 wear 很低）压暗，暗示桥面厚度；左上侧外缘保留亮边。
		wood *= mix(0.45, 1.0, smoothstep(0.03, 0.26, wear));
		// 桥头：靠岸线（wa_raw 低）处混入暗土/石收口，减少木板直接切断的硬边。
		float abut = 1.0 - smoothstep(0.14, 0.32, wa_raw);
		wood = mix(wood, vec3(0.395, 0.345, 0.275) * (0.85 + 0.15 * h), abut * 0.75);
		col = mix(col, mix(road, wood, wsub), ra);
	} else {
		col = mix(col, road, ra);
	}

	// 农田叠加：fm.r 为地块覆盖（软边），fm.g 为作物类型（0 麦 → 1 菜）；作物按类型调色 + 垄行纹理。
	// 农田叠在路网之上（田埂/围栏/房屋另接建筑套件，本轮不做）。
	vec4 fm = texture(field_mask, w / world_size);
	float fa = clamp(fm.r, 0.0, 1.0);
	float crop = clamp(fm.g, 0.0, 1.0);
	vec3 field = mix(field_wheat, field_green, crop);
	// 垄行：沿地块局部方向的平行细条（探针用世界坐标正弦，周期 ≈ 18 世界 px），深浅交替。
	float ridge = 0.5 + 0.5 * sin(w.y * 0.35 + w.x * 0.12);
	field *= 0.93 + 0.07 * ridge;
	// 低频斑驳避免纯色田块。
	field *= 0.97 + 0.03 * sin(w.x * 0.021) * sin(w.y * 0.019);
	col = mix(col, field, fa);
	COLOR = vec4(col, 1.0);
}
