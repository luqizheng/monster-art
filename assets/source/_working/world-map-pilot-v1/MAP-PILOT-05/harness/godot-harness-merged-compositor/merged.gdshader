shader_type canvas_item;

// 探针 Q：单 pass 闭环合成。
// 1) one-hot 通道 mask（R 草地 / G 麦田 / B 裸土占位）独立过滤后归一混合地形贴图；
// 2) 近景高频残差加法叠加。单 Shader 内完成，不读取 SCREEN_TEXTURE，避免链式屏读陈旧缓冲。
// 未做 sRGB↔线性转换；贴图直载，绕过导入器。HDR 2D 关闭（主游戏默认）。
uniform sampler2D mask_tex : filter_linear;
uniform sampler2D grass_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D wheat_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D near_tex : repeat_enable, filter_linear_mipmap;
uniform vec3 soil_color = vec3(0.573, 0.486, 0.376);
uniform float near_strength = 0.0;
uniform vec2 near_tile = vec2(512.0, 512.0);

varying vec2 v_uv;
varying vec2 v_world;

void vertex() {
	v_uv = UV;
	v_world = VERTEX + vec2(-512.0, -288.0);
}

void fragment() {
	vec3 m = texture(mask_tex, v_uv).rgb;
	float sum = m.r + m.g + m.b;
	vec3 w = m / max(sum, 1e-4);

	vec3 grass = texture(grass_tex, v_uv).rgb;
	vec3 wheat = texture(wheat_tex, v_uv).rgb;
	vec3 col = w.r * grass + w.g * wheat + w.b * soil_color;

	if (near_strength > 0.0) {
		vec3 near = texture(near_tex, v_world / near_tile).rgb;
		col = clamp(col + (near - 0.5) * near_strength, 0.0, 1.0);
	}
	COLOR = vec4(col, 1.0);
}
