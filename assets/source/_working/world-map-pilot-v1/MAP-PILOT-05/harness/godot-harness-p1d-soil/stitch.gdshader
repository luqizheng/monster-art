shader_type canvas_item;
// M7 三地形拼接（草 / 土 / 岩）：单 pass，one-hot mask（R=草 G=土 B=岩）归一后加权。
// 每类地形各自 detail-on-base：detail × luma(base)/mean(base)。
// 坐标约定：w = VERTEX（0..4096 / 2304）；底图/mask uv = w/world_size；细节 uv = w/tile_<terrain>。
// P1d：soil tile 1024 世界 px（细节 1024²，1 texel=1 世界 px，土块世界尺度较 P1b 2048@2048 减半）；草/岩 tile 2048。
uniform sampler2D base_grass : filter_linear, repeat_disable;
uniform sampler2D detail_grass : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_soil : filter_linear, repeat_disable;
uniform sampler2D detail_soil : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_rock : filter_linear, repeat_disable;
uniform sampler2D detail_rock : repeat_enable, filter_linear_mipmap;
uniform sampler2D mask_tex : filter_linear, repeat_disable;
uniform float mean_grass = 0.5396;
uniform float mean_soil = 0.3478;
uniform float mean_rock = 0.4307;
uniform vec2 world_size = vec2(4096.0, 2304.0);
uniform vec2 tile_grass = vec2(2048.0, 2048.0);
uniform vec2 tile_soil = vec2(1024.0, 1024.0);
uniform vec2 tile_rock = vec2(2048.0, 2048.0);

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
	COLOR = vec4(col, 1.0);
}
