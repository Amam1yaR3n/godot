uniform vec4 source_inks[12] : source_color;
uniform vec4 finish[4] : source_color;
uniform int ink_count;

vec4 painted(vec4 pixel) {
	for (int i = 0; i < ink_count; i++) {
		if (distance(pixel.rgb, source_inks[i].rgb) < 0.002) {
			pixel.rgb = finish[i % 4].rgb;
			break;
		}
	}
	return pixel;
}
