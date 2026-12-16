shader_type canvas_item;
// M7 三地形拼接（草 / 土 / 岩）：单 pass，one-hot mask（R=草 G=土 B=岩）归一后加权。
// 每类地形各自 detail-on-base：detail × luma(base)/mean(base)。
// 坐标约定同 M1b：w = VERTEX（0..4096 / 0..2304）；底图/mask uv = w/world_size；细节 uv = w/tile（tile=2048 世界 px）。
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
uniform vec2 tile = vec2(2048.0, 2048.0);

varying vec2 w;

void vertex() {
	w = VERTEX;
}

vec3 terrain(sampler2D base_t, sampler2D detail_t, float mean_t) {
	vec3 bg = texture(base_t, w / world_size).rgb;
	float lg = dot(bg, vec3(0.299, 0.587, 0.114)) / max(mean_t, 1e-4);
	return clamp(texture(detail_t, w / tile).rgb * lg, 0.0, 1.0);
}

void fragment() {
	vec3 m = texture(mask_tex, w / world_size).rgb;
	m = m / max(m.r + m.g + m.b, 1e-4);
	vec3 col = vec3(0.0);
	if (m.r > 0.001) { col += terrain(base_grass, detail_grass, mean_grass) * m.r; }
	if (m.g > 0.001) { col += terrain(base_soil, detail_soil, mean_soil) * m.g; }
	if (m.b > 0.001) { col += terrain(base_rock, detail_rock, mean_rock) * m.b; }
	COLOR = vec4(col, 1.0);
}