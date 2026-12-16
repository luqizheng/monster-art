shader_type canvas_item;
// M3 裸岩地表：单 pass detail-on-base（底图低频亮度调制 1024 细节层）。
// 坐标约定同 M1b：VERTEX 是 ColorRect 局部坐标 0..size（0..4096 / 0..2304）；
// 底图 uv = w / world_size；细节 uv = w / tile（tile = 2048 世界 px = 离线周期）。
uniform sampler2D base_a : filter_linear, repeat_disable;
uniform sampler2D detail_a : repeat_enable, filter_linear_mipmap;
uniform float mean_a = 0.445;
uniform vec2 world_size = vec2(4096.0, 2304.0);
uniform vec2 tile_a = vec2(2048.0, 2048.0);

varying vec2 w;

void vertex() {
	w = VERTEX;
}

void fragment() {
	vec3 bg = texture(base_a, w / world_size).rgb;
	float lg = dot(bg, vec3(0.299, 0.587, 0.114)) / max(mean_a, 1e-4);
	vec3 col = clamp(texture(detail_a, w / tile_a).rgb * lg, 0.0, 1.0);
	COLOR = vec4(col, 1.0);
}