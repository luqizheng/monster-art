shader_type canvas_item;

// Single-pass compositor: base comes from SCREEN_TEXTURE, mid detail and
// near residual are sampled in the same fragment. Avoids chained
// screen-reading ColorRect passes that snapshot a stale back buffer.
uniform sampler2D detail_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D near_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D SCREEN_TEXTURE : hint_screen_texture, filter_linear_mipmap;
uniform float mid_strength = 0.85;
uniform float near_strength = 0.0;
uniform vec2 mid_tile = vec2(2048.0, 2048.0);
uniform vec2 near_tile = vec2(512.0, 512.0);

varying vec2 v_world;

void vertex() {
	v_world = VERTEX + vec2(-2048.0, -1152.0);
}

void fragment() {
	vec3 back = texture(SCREEN_TEXTURE, SCREEN_UV).rgb;
	vec3 mid = texture(detail_tex, v_world / mid_tile).rgb;
	vec3 col = mix(back, mid, mid_strength);
	if (near_strength > 0.0) {
		vec3 near = texture(near_tex, v_world / near_tile).rgb;
		col = clamp(col + (near - 0.5) * near_strength, 0.0, 1.0);
	}
	COLOR = vec4(col, 1.0);
}
