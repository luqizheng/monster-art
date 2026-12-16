shader_type canvas_item;
// M1b：单 pass 全闭环（不读 SCREEN_TEXTURE）——detail-on-base 合成 + mask 混合。
// 坐标约定（2026-12-16 修正）：canvas_item 的 VERTEX 是 ColorRect 局部坐标 0..size（=0..4096 / 0..2304），
// 直接用 w = VERTEX 作为"底图坐标"：底图/mask 用 uv = w / world_size（0..1），细节层用 uv = w / tile（按 tile 周期）。
// 此前错误写法 v_world = VERTEX + (-2048,-1152) 得到的是以 0 为中心的 −2048..2048，
// 导致底图/mask 的 uv 落在 −0.5..0.5 被 repeat_disable 钳到边缘（mask 第 0 行恒 0），细节层错位半个 tile。
// 地块 A（草地）：detail_a × luma(base_a)/mean_a
// 地块 B（裸土，has_b=1 时）：detail_b × luma(base_b)/mean_b
// 最终：mix(A, B, mask.r)；mask 已在离线烘焙为 0..1 平滑权重。
uniform sampler2D base_a : filter_linear, repeat_disable;
uniform sampler2D detail_a : repeat_enable, filter_linear_mipmap;
uniform sampler2D base_b : filter_linear, repeat_disable;
uniform sampler2D detail_b : repeat_enable, filter_linear_mipmap;
uniform sampler2D mask_tex : filter_linear, repeat_disable;
uniform float has_b = 0.0;
uniform float mean_a = 0.5396;
uniform float mean_b = 0.42;
uniform vec2 world_size = vec2(4096.0, 2304.0);
uniform vec2 tile_a = vec2(1024.0, 1024.0);
uniform vec2 tile_b = vec2(2048.0, 2048.0);

varying vec2 w;

void vertex() {
	w = VERTEX;
}

void fragment() {
	vec3 bg = texture(base_a, w / world_size).rgb;
	float lg = dot(bg, vec3(0.299, 0.587, 0.114)) / max(mean_a, 1e-4);
	vec3 col = clamp(texture(detail_a, w / tile_a).rgb * lg, 0.0, 1.0);
	if (has_b > 0.5) {
		vec3 sb = texture(base_b, w / world_size).rgb;
		float ls = dot(sb, vec3(0.299, 0.587, 0.114)) / max(mean_b, 1e-4);
		vec3 soil = clamp(texture(detail_b, w / tile_b).rgb * ls, 0.0, 1.0);
		float m = texture(mask_tex, w / world_size).r;
		col = mix(col, soil, m);
	}
	COLOR = vec4(col, 1.0);
}