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
	float wa = clamp(wm.r, 0.0, 1.0);
	float d = clamp(wm.g, 0.0, 1.0);
	vec3 water = mix(water_shallow, water_deep, smoothstep(0.0, 1.0, d));
	// p2y 水面材质（CANDIDATE）：水纹细节贴图按世界坐标平铺；demo 河面是平静蓝灰渐变，只做克制处理。
	vec3 wd = texture(water_detail, w / water_tile).rgb;
	float deep = smoothstep(0.05, 0.45, d);
	// R：柔和低频明暗起伏
	water *= 1.0 + (wd.r - 0.5) * 0.16 * (0.5 + 0.5 * deep);
	// G：大块柔和亮区（水光斑，不是细线）
	float sheen = smoothstep(0.55, 0.95, wd.g) * deep;
	water = mix(water, vec3(0.62, 0.74, 0.78), sheen * 0.12);
	// B：稀疏柔和碎亮斑
	float glint = smoothstep(0.25, 0.90, wd.b) * deep;
	water = mix(water, vec3(0.80, 0.87, 0.89), glint * 0.18);
	// 贴岸水色略暗（岸影），浅滩水色略亮偏绿
	float bank = smoothstep(0.45, 0.88, wa) * (1.0 - smoothstep(0.92, 1.0, wa));
	water *= 1.0 - 0.06 * bank;
	float shore = 1.0 - smoothstep(0.0, 0.22, d);
	water = mix(water, water_shallow * 1.08, shore * 0.55);
	col = mix(col, water, wa);

	// 路网叠加：rm.r 为路面覆盖（软边），rm.g 为磨损；土路在边/路心之间插值，边缘随覆盖软混合。
	// 路网叠在水面之上（跨河处为占位桥，本轮不做桥体/渡口）。
	vec4 rm = texture(road_mask, w / world_size);
	float ra = clamp(rm.r, 0.0, 1.0);
	float wear = clamp(rm.g, 0.0, 1.0);
	vec3 road = mix(road_edge, road_center, wear);
	// 路面细碎斑驳：低频起伏叠加极弱颗粒，避免纯色路带。
	road *= 0.95 + 0.05 * sin(w.x * 0.05) * sin(w.y * 0.043);
	col = mix(col, road, ra);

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
