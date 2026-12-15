shader_type canvas_item;

// Probe K: sampler declared without source_color; raw bytes are sampled.
// Godot shading language does not expose built-in sRGB/linear converters,
// so the piecewise sRGB transfer functions are implemented locally.
// mode 0 = raw passthrough (existing harness baseline)
// mode 1 = gamma 2.2 roundtrip (approx EOTF)
// mode 2 = exact sRGB roundtrip (srgb_to_linear -> linear_to_srgb)
// mode 3 = to linear only, no back-conversion (shows darkening if misused)
uniform sampler2D tex : repeat_enable, filter_nearest;
uniform int mode = 0;

varying vec2 v_uv;

vec3 srgb_to_linear(vec3 color) {
	return mix(
		pow((color + 0.055) / 1.055, vec3(2.4)),
		color / 12.92,
		lessThan(color, vec3(0.04045)));
}

vec3 linear_to_srgb(vec3 color) {
	color = clamp(color, vec3(0.0), vec3(1.0));
	return mix(
		(1.0 + 0.055) * pow(color, vec3(1.0 / 2.4)) - 0.055,
		12.92 * color,
		lessThan(color, vec3(0.0031308)));
}

void vertex() {
	v_uv = UV;
}

void fragment() {
	vec3 c = texture(tex, v_uv).rgb;
	if (mode == 1) {
		c = pow(pow(c, vec3(2.2)), vec3(1.0 / 2.2));
	} else if (mode == 2) {
		c = linear_to_srgb(srgb_to_linear(c));
	} else if (mode == 3) {
		c = srgb_to_linear(c);
	}
	COLOR = vec4(c, 1.0);
}
