shader_type canvas_item;

uniform sampler2D terrain : repeat_disable, filter_nearest;

uniform vec4 ground_uv;

void fragment() {
	COLOR = texture(terrain, SCREEN_UV * ground_uv.xy + ground_uv.zw);
}
