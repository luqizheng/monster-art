shader_type canvas_item;
render_mode blend_add, unshaded;
// p2z31: sprite sun-shadow COVERAGE pass (rendered into an offscreen SubViewport, additive).
// Same silhouette projection math as p2z30 sprite_sun_shadow.gdshader, but outputs raw coverage
// (no tint, no multiply) so overlapping shadows accumulate in one buffer and are soft-capped once
// by shadow_composite.gdshader. No pre-baked shadow texture exists.

uniform sampler2D sprite_tex : filter_linear, repeat_disable;
uniform vec2 rect_size = vec2(1024.0, 1024.0);
uniform vec2 quad_origin = vec2(0.0, 0.0);
uniform vec2 root_px = vec2(512.0, 600.0);
uniform float scale = 1.0;
uniform vec2 tex_size = vec2(70.0, 70.0);
uniform vec2 root_canvas = vec2(33.3, 66.0);
uniform vec2 shear = vec2(0.62, 0.21);
uniform float squash_y = 0.72;
uniform float crown_px = 60.0;
uniform float cx_f = 0.34;
uniform float cy_f = 0.10;
uniform float sigma_f = 0.12;
uniform float taper = 0.30;
uniform float strength = 0.95;
uniform float alpha_lo = 0.20;
uniform float alpha_hi = 0.78;
uniform float grain = 0.10;
uniform bool flip_x = false;

float sample_sil(vec2 g) {
	float denom = max(squash_y - shear.y, 0.08);
	float uy = g.y / denom;
	float ux = g.x + shear.x * uy;
	if (flip_x) {
		ux = -ux;
	}
	vec2 uv = (root_canvas + vec2(ux, uy)) / tex_size;
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		return 0.0;
	}
	return texture(sprite_tex, uv).a;
}

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	vec2 screen = quad_origin + UV * rect_size;
	vec2 g_raw = (screen - root_px) / scale;
	vec2 g = g_raw - vec2(cx_f, cy_f) * crown_px;
	float r = max(sigma_f * crown_px, 0.6);
	float acc = sample_sil(g) * 0.24;
	acc += (sample_sil(g + vec2(r, 0.0)) + sample_sil(g - vec2(r, 0.0)) + sample_sil(g + vec2(0.0, r)) + sample_sil(g - vec2(0.0, r))) * 0.12;
	acc += (sample_sil(g + vec2(r, r)) + sample_sil(g + vec2(r, -r)) + sample_sil(g - vec2(r, r)) + sample_sil(g - vec2(r, -r))) * 0.07;
	float a = smoothstep(alpha_lo, alpha_hi, acc);
	vec2 sd = normalize(shear + vec2(1e-5, 0.0));
	float d = dot(g_raw, sd) / max(0.95 * crown_px, 1.0);
	a *= 1.0 - taper * smoothstep(0.30, 1.0, d);
	a *= strength;
	a *= 1.0 - grain * (0.5 - vnoise(g_raw * 0.55 + vec2(17.0, 9.0)));
	a = clamp(a, 0.0, 1.0);
	COLOR = vec4(vec3(a), 1.0);
}