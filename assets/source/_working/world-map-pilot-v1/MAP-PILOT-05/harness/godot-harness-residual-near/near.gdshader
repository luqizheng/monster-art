shader_type canvas_item;

// Near layer: gray-centered high-pass residual, added to background (not mixed
// toward the near texture's own color), so mean brightness is not pulled and
// contrast is not flattened. sRGB-space simplification; linear conversion OPEN.
uniform sampler2D near_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform float strength = 0.0;
uniform vec2 tile_world = vec2(512.0, 512.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + vec2(-2048.0, -1152.0);
}

void fragment() {
	vec3 back = texture(SCREEN_TEXTURE, SCREEN_UV).rgb;
	vec3 near = texture(near_tex, v_world / tile_world).rgb;
	vec3 col = clamp(back + (near - 0.5) * strength, 0.0, 1.0);
	COLOR = vec4(col, 1.0);
}
