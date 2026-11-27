shader_type canvas_item;

uniform vec4 base : source_color;
uniform vec4 accent : source_color;
uniform vec4 new_base : source_color;
uniform vec4 new_accent : source_color;
varying vec4 modulation;

void vertex() {
	modulation = COLOR;
}

void fragment() {
	vec4 ink = texture(TEXTURE, UV);
	if (distance(ink.rgb, base.rgb) < 0.002) {
		ink.rgb = new_base.rgb;
	} else if (distance(ink.rgb, accent.rgb) < 0.002) {
		ink.rgb = new_accent.rgb;
	}
	COLOR = ink * modulation;
}
