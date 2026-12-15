shader_type canvas_item;

// Probe P: sampler declared with source_color hint (albedo/sRGB data).
// Whether the renderer converts on read depends on backend / HDR 2D; measured by harness.
uniform sampler2D tex : source_color, repeat_enable, filter_nearest;

varying vec2 v_uv;

void vertex() {
	v_uv = UV;
}

void fragment() {
	COLOR = vec4(texture(tex, v_uv).rgb, 1.0);
}
