shader_type canvas_item;

uniform sampler2D detail_tex : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform float detail_strength : hint_range(0.0, 1.0) = 0.85;
uniform vec2 rect_position = vec2(-2048.0, -1152.0);
uniform vec2 detail_tile_world = vec2(2048.0, 2048.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + rect_position;
}

void fragment() {
	vec2 duv = v_world / detail_tile_world;
	vec4 detail = texture(detail_tex, duv);
	vec4 back = texture(SCREEN_TEXTURE, SCREEN_UV);
	vec3 col = mix(back.rgb, detail.rgb, detail_strength);
	COLOR = vec4(col, 1.0);
}
