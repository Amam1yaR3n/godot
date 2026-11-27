shader_type canvas_item;

uniform vec4 original[4] : source_color;
uniform vec4 paint[4] : source_color;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 pixel = texture(TEXTURE, UV);
	for (int i = 0; i < 4; i++) {
		if (distance(pixel.rgb, original[i].rgb) < 0.002) {
			pixel.rgb = paint[i].rgb;
			break;
		}
	}
	COLOR = pixel * tint;
}
