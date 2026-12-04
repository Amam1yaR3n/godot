shader_type canvas_item;
#include "res://vehicles/body_paint.gdshaderinc"

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	COLOR = painted(texture(TEXTURE, UV)) * tint;
}
