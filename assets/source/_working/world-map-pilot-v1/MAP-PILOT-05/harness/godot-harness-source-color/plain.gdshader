shader_type canvas_item;

// Probe P baseline: sampler without source_color hint, raw bytes sampled.
uniform sampler2D tex : repeat_enable, filter_nearest;

varying vec2 v_uv;

void vertex() {
	v_uv = UV;
}

void fragment() {
	COLOR = vec4(texture(tex, v_uv).rgb, 1.0);
}
