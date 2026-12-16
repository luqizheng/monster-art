shader_type canvas_item;
// M7 三地形拼接（草 / 土 / 岩）+ L4 水路叠加：单 pass。
// 三地形 one-hot mask（R=草 G=土 B=岩）归一后加权；水路走独立 mask（不复用三通道归一）。
// 水路 mask：R=覆盖强度（软边），G=水深（0 岸→1 深）；深水/浅水按 G 插值，岸线由 R 软过渡。
// 坐标约定：w = VERTEX（0..4096 / 2304）；底图/mask uv = w/world_size；细节 uv = w/tile_<terrain>。
uniform sampler2D base_grass : filter_linear, repeat_disable;
uniform sampler2D detail_grass : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_soil : filter_linear, repeat_disable;
uniform sampler2D detail_soil : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_rock : filter_linear, repeat_disable;
uniform sampler2D detail_rock : repeat_enable, filter_linear_mipmap;
uniform sampler2D mask_tex : filter_linear, repeat_disable;
uniform sampler2D water_mask : filter_linear, repeat_disable;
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
	vec3 water = mix(water_shallow, water_deep, d);
	// 极弱低频明暗波动，避免水面纯色；不生成波纹/反光（待美术定版）。
	water *= 0.96 + 0.04 * sin(w.x * 0.013) * sin(w.y * 0.017);
	col = mix(col, water, wa);
	COLOR = vec4(col, 1.0);
}
