shader_type canvas_item;
render_mode unshaded;

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	float phase = mod(floor(TIME * 8.0), 4.0);
	COLOR = texture(TEXTURE, UV + vec2(phase * 0.25, 0.0)) * tint;
}
