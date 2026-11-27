shader_type canvas_item;
uniform float sunlight = 1.0;

void fragment() {
	COLOR.a *= sunlight;
}
