shader_type canvas_item;

// 探针 H：标签 mask 驱动的多标签地形渲染（技术验证）。
// mask 灰度值：1=草地，2=麦田，3=裸土占位色。mask 用最近邻采样，避免标签值在
// 边界被插值成中间值。本 shader 未做 sRGB↔线性转换；贴图直载，绕过导入器。

uniform sampler2D mask_tex : filter_nearest;
uniform sampler2D grass_tex : source_color, repeat_enable, filter_linear;
uniform sampler2D wheat_tex : source_color, repeat_enable, filter_linear;
uniform vec3 soil_color = vec3(0.573, 0.486, 0.376);

varying vec2 v_uv;

void vertex() {
	v_uv = VERTEX / vec2(1024.0, 576.0);
}

void fragment() {
	float label = texture(mask_tex, v_uv).r * 255.0;
	vec3 grass = texture(grass_tex, v_uv).rgb;
	vec3 wheat = texture(wheat_tex, v_uv).rgb;
	vec3 col = soil_color;
	if (label > 1.5 && label < 2.5) {
		col = wheat;
	} else if (label > 0.5 && label < 1.5) {
		col = grass;
	}
	COLOR = vec4(col, 1.0);
}
