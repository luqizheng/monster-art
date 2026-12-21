shader_type canvas_item;
render_mode blend_mul;
// p2v 阴影乘色着色器（PROPOSED）：水面裁影 + 乘色，保留草纹。
// a 来自阴影贴图 alpha（p2v 树类：树冠剪影投影；灌木/碎石/芦苇：p2u 平台暗斑）。
uniform vec3 tint = vec3(0.44, 0.49, 0.55);
uniform float strength = 1.0;
uniform sampler2D water_mask : filter_linear, repeat_disable;
uniform vec2 world_size = vec2(4096.0, 2304.0);
uniform vec2 world_origin = vec2(-2048.0, -1152.0);  // 地形 ColorRect 的世界左上角（局部 0,0）
varying vec2 wp;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	float a = texture(TEXTURE, UV).a * strength;
	// 水面裁影：water_mask.r 为覆盖强度；0.10–0.35 软过渡，避免树影压到水面上。
	float wa = texture(water_mask, (wp - world_origin) / world_size).r;
	a *= 1.0 - smoothstep(0.10, 0.35, wa);
	COLOR = vec4(mix(vec3(1.0), tint, clamp(a, 0.0, 1.0)), 1.0);
}