shader_type canvas_item;

// M1 草地候选 shader（单 pass；不读取 SCREEN_TEXTURE 以外的多级链式屏读）。
// 底图 = SCREEN_TEXTURE 下的低频 Sprite2D；细节 = 平铺的 CC0 手绘草。
// mode 0: mix(back, mid, mid_strength)             —— 探针 O 基线混合
// mode 1: mid * (luma(back) / base_mean)           —— 低频亮度调制细节
uniform sampler2D detail_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform float mode = 0.0;
uniform float mid_strength = 0.85;
uniform float base_mean = 0.47;
uniform vec2 mid_tile = vec2(1024.0, 1024.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + vec2(-2048.0, -1152.0);
}

void fragment() {
	vec3 back = texture(SCREEN_TEXTURE, SCREEN_UV).rgb;
	vec3 mid = texture(detail_tex, v_world / mid_tile).rgb;
	vec3 col;
	if (mode < 0.5) {
		col = mix(back, mid, mid_strength);
	} else {
		float bl = dot(back, vec3(0.299, 0.587, 0.114));
		col = clamp(mid * (bl / max(base_mean, 0.0001)), 0.0, 1.0);
	}
	COLOR = vec4(col, 1.0);
}