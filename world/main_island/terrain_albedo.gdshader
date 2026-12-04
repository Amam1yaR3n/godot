shader_type canvas_item;

uniform sampler2D terrain : hint_screen_texture, repeat_disable, filter_nearest;

void fragment() {
	COLOR = texture(terrain, SCREEN_UV);
}
