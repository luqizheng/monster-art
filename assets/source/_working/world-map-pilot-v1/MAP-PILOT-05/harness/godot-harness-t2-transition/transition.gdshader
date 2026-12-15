shader_type canvas_item;

// T2 草地 ↔ 麦田 mask 过渡（探针 F，技术验证）。
// 边界沿 y 方向用两层正弦近似离线随机游走扰动；带宽由 uniform 控制。
// 本 shader 未做 sRGB↔线性转换；直载 PNG 口径，绕过 Godot 导入器。

uniform sampler2D grass_tex : source_color, repeat_enable, filter_linear;
uniform sampler2D wheat_tex : source_color, repeat_enable, filter_linear;
uniform float band_px : hint_range(0.0, 256.0) = 64.0;
uniform float center_x = 512.0;
uniform float perturb_amp = 48.0;

varying vec2 v_world;

void vertex() {
	v_world = VERTEX;
}

void fragment() {
	vec2 uv = v_world / 1024.0;
	float boundary = center_x
		+ perturb_amp * (0.6 * sin(v_world.y * 0.011) + 0.4 * sin(v_world.y * 0.031 + 1.7));
	float d = v_world.x - boundary;
	float alpha;
	if (band_px <= 0.0) {
		alpha = step(0.0, d);
	} else {
		float t = clamp(d / (2.0 * band_px) + 0.5, 0.0, 1.0);
		alpha = t * t * (3.0 - 2.0 * t);
	}
	vec3 grass = texture(grass_tex, uv).rgb;
	vec3 wheat = texture(wheat_tex, uv).rgb;
	COLOR = vec4(mix(grass, wheat, alpha), 1.0);
}
