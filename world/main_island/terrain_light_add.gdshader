shader_type canvas_item;
render_mode blend_add;

uniform sampler2D terrain : hint_screen_texture, repeat_disable, filter_nearest;

void fragment() {
	COLOR = vec4(0.0, 0.0, 0.0, 1.0);
}

void light() {
	LIGHT = vec4(texture(terrain, SCREEN_UV).rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY, LIGHT_COLOR.a);
}
