shader_type canvas_item;
render_mode blend_mul;
// p2z31: single-pass shadow composite.
// Reads accumulated coverage from the offscreen shadow buffer (all sprites + houses additively
// combined), applies a monotonic soft cap so dense overlaps cannot multiply into black, clips the
// shadow against the water mask (old pipeline's water-mask cut), then multiplies tint once.

uniform sampler2D shadow_buf : filter_linear, repeat_disable;
uniform sampler2D water_mask : filter_linear, repeat_disable;
uniform vec2 rect_size = vec2(1024.0, 1024.0);
uniform bool apply_water_cut = true;
uniform float soft_knee = 0.86;   // below this coverage passes through unchanged
uniform float soft_ceil = 0.92;   // asymptotic ceiling for extreme overlap
uniform float soft_len = 0.50;    // how fast overlap approaches the ceiling
uniform float strength = 1.0;
uniform vec3 tint = vec3(0.43, 0.47, 0.50);

void fragment() {
	vec2 uv = UV;
	float cov = texture(shadow_buf, uv).r;
	float a = cov;
	if (cov > soft_knee) {
		a = soft_knee + (soft_ceil - soft_knee) * (1.0 - exp(-(cov - soft_knee) / soft_len));
	}
	a *= strength;
	if (apply_water_cut) {
		float wet = texture(water_mask, uv).r;
		a *= 1.0 - smoothstep(0.10, 0.35, wet);
	}
	COLOR = vec4(mix(vec3(1.0), tint, clamp(a, 0.0, 1.0)), 1.0);
}