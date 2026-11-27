shader_type canvas_item;

uniform float feet_world_y;
varying float world_y;
varying flat vec2 screen_down;

void vertex() {
	world_y = (MODEL_MATRIX * vec4(VERTEX, 0., 1.)).y;
	screen_down = (CANVAS_MATRIX * vec4(0., 1., 0., 0.)).xy;
}

void fragment() {
	// Body and both animated hands test the same side of a ground-level wall.
	SHADOW_VERTEX += screen_down * (feet_world_y - world_y);
}
