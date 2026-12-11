shader_type canvas_item;
render_mode blend_add;

uniform sampler2D terrain : repeat_disable, filter_nearest;

uniform vec4 ground_uv;

void fragment() {
	COLOR = vec4(0.0, 0.0, 0.0, 1.0);
}

void light() {
	LIGHT = vec4(texture(terrain, SCREEN_UV * ground_uv.xy + ground_uv.zw).rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY, LIGHT_COLOR.a);
}
