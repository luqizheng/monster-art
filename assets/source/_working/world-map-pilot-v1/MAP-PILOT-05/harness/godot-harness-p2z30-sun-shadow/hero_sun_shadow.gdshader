shader_type canvas_item;
render_mode blend_mul;
// p2z30: hero-house engine shadow driven by the SAME global sun as sprite_sun_shadow.gdshader.
// Shadow is computed procedurally from the 34x24 footprint (yaw 0.45, 40-degree ground squash).
// off_contact / off_cast are derived in GDScript from sun azimuth + elevation: sun_dir * length.
// No shadow texture is baked into the house sprite.

uniform vec2 rect_size = vec2(1024.0, 1024.0);
uniform vec2 root_px = vec2(512.0, 660.0);
uniform float px_per_unit = 5.4;
uniform float yaw = 0.45;
uniform float ground_y = 0.766044;
uniform vec2 half_size = vec2(17.0, 12.0);
uniform vec2 sun_dir = vec2(0.891, 0.454);
uniform float contact_len = 3.6;
uniform float cast_len = 10.2;
uniform float inflate_contact = 0.9;
uniform float inflate_cast = 0.3;
uniform float feather = 2.8;
uniform float strength = 0.92;
uniform float cast_level = 0.64;
uniform vec3 tint = vec3(0.46, 0.43, 0.40);
uniform float grain = 0.14;

float sd_round_box(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - (b - vec2(r));
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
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

float layer_sdf(vec2 g, vec2 off, float inflate) {
	vec2 l = g - off;
	float c = cos(yaw);
	float s = sin(yaw);
	vec2 r = vec2(l.x * c + l.y * s, -l.x * s + l.y * c);
	float d = sd_round_box(r, half_size + vec2(inflate), 2.2);
	float edge_noise = (vnoise(g * 0.55) - 0.5) * 0.8 + (vnoise(g * 1.9) - 0.5) * 0.35;
	return d + edge_noise * feather * 0.6;
}

void fragment() {
	vec2 screen = UV * rect_size;
	vec2 g = vec2(screen.x - root_px.x, (screen.y - root_px.y) / ground_y) / px_per_unit;
	vec2 off_contact = sun_dir * contact_len;
	vec2 off_cast = sun_dir * cast_len;
	float d1 = layer_sdf(g, off_contact, inflate_contact);
	float d2 = layer_sdf(g, off_cast, inflate_cast);
	float a1 = 1.0 - smoothstep(-feather * 0.55, feather, d1);
	float a2 = 1.0 - smoothstep(-feather * 0.55, feather, d2);
	float a = max(a1, a2 * cast_level);
	a *= strength;
	a *= 1.0 - grain * (0.5 - vnoise(g * 0.8 + vec2(13.0, 7.0))) * 2.0 * 0.5;
	COLOR = vec4(mix(vec3(1.0), tint, clamp(a, 0.0, 1.0)), 1.0);
}