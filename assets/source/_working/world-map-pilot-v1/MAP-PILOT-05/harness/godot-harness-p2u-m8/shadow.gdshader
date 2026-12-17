shader_type canvas_item;
render_mode blend_mul;
// p2t 阴影乘色着色器（PROPOSED）：草地 × (1 − a·(1 − tint))，保留草纹；a 来自平台型暗斑贴图 alpha。
uniform vec3 tint = vec3(0.44, 0.49, 0.55);
uniform float strength = 1.0;

void fragment() {
	float a = texture(TEXTURE, UV).a * strength;
	COLOR = vec4(mix(vec3(1.0), tint, clamp(a, 0.0, 1.0)), 1.0);
}