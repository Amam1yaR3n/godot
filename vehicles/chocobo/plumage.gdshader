shader_type canvas_item;

uniform sampler2D indices : filter_nearest, repeat_disable;
uniform sampler2D palette : source_color, filter_nearest, repeat_disable;
uniform bool in_front_of_rider = false;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	int index = int(round(texture(indices, UV).r * 255.0));
	vec4 feather = texelFetch(palette, ivec2(index & 127, 0), 0);
	if (in_front_of_rider && index < 128) {
		feather.a = 0.0;
	}
	COLOR = feather * tint;
}
