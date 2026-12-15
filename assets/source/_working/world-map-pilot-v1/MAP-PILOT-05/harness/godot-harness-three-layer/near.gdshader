shader_type canvas_item;

// Near layer: same detail image at 1/4 world tile (512 units), low amplitude.
// strength 0 disables the layer (two-layer baseline); 0.25 enables it.
uniform sampler2D detail_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform float strength = 0.0;
uniform vec2 tile_world = vec2(512.0, 512.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + vec2(-2048.0, -1152.0);
}

void fragment() {
	vec4 detail = texture(detail_tex, v_world / tile_world);
	vec4 back = texture(SCREEN_TEXTURE, SCREEN_UV);
	COLOR = vec4(mix(back.rgb, detail.rgb, strength), 1.0);
}
