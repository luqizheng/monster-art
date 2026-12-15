shader_type canvas_item;

uniform sampler2D detail_tex : source_color, repeat_enable;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform int blend_mode : hint_enum("mix", "overlay", "multiply") = 0;
uniform float detail_strength : hint_range(0.0, 1.0) = 0.85;
uniform vec2 rect_position = vec2(-2048.0, -1152.0);
uniform vec2 detail_tile_world = vec2(2048.0, 2048.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + rect_position;
}

vec3 overlay_blend(vec3 a, vec3 b) {
	vec3 r;
	r.r = a.r < 0.5 ? 2.0 * a.r * b.r : 1.0 - 2.0 * (1.0 - a.r) * (1.0 - b.r);
	r.g = a.g < 0.5 ? 2.0 * a.g * b.g : 1.0 - 2.0 * (1.0 - a.g) * (1.0 - b.g);
	r.b = a.b < 0.5 ? 2.0 * a.b * b.b : 1.0 - 2.0 * (1.0 - a.b) * (1.0 - b.b);
	return r;
}

void fragment() {
	vec2 duv = v_world / detail_tile_world;
	vec4 detail = texture(detail_tex, duv);
	vec4 back = texture(SCREEN_TEXTURE, SCREEN_UV);
	vec3 col = back.rgb;
	if (blend_mode == 0) {
		col = mix(back.rgb, detail.rgb, detail_strength);
	} else if (blend_mode == 1) {
		col = mix(back.rgb, overlay_blend(back.rgb, detail.rgb), detail_strength);
	} else {
		col = back.rgb * detail.rgb;
	}
	COLOR = vec4(col, 1.0);
}
