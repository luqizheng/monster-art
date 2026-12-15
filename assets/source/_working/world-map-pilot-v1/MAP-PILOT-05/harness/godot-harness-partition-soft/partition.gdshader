shader_type canvas_item;

// 探针 J：逐标签 one-hot 通道 mask 的软过渡渲染（技术验证）。
// mask 通道：R=草地，G=麦田，B=裸土占位色。各通道独立线性过滤后按权重归一混合，
// 避免单通道索引值在非相邻标签边界产生错误中间值。
// 过渡带宽受 mask 栅格分辨率约束（512×288 → 单 texel 8 世界单位），正式带宽 OPEN。
// 未做 sRGB↔线性转换；贴图直载，绕过导入器。

uniform sampler2D mask_tex : filter_linear;
uniform sampler2D grass_tex : source_color, repeat_enable, filter_linear;
uniform sampler2D wheat_tex : source_color, repeat_enable, filter_linear;
uniform vec3 soil_color = vec3(0.573, 0.486, 0.376);

varying vec2 v_uv;

void vertex() {
	v_uv = VERTEX / vec2(1024.0, 576.0);
}

void fragment() {
	vec3 m = texture(mask_tex, v_uv).rgb;
	float sum = m.r + m.g + m.b;
	vec3 w = m / max(sum, 1e-4);
	vec3 grass = texture(grass_tex, v_uv).rgb;
	vec3 wheat = texture(wheat_tex, v_uv).rgb;
	vec3 col = w.r * grass + w.g * wheat + w.b * soil_color;
	COLOR = vec4(col, 1.0);
}
