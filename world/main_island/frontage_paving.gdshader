shader_type canvas_item;

// Sample a repeating interior tile from the project's native ground atlases.
uniform vec2 tile_origin = vec2(0.0);
uniform vec2 repeat_size = vec2(32.0);
uniform vec2 variant_step = vec2(32.0, 0.0);
uniform float variants = 1.0;
varying vec2 ground_position;
varying vec4 v_modulate;

void vertex() {
	ground_position = VERTEX;
	v_modulate = COLOR;
}

void fragment() {
	vec2 cell = floor(ground_position / 32.0);
	vec3 h = fract(vec3(cell.xyx) * vec3(0.1031, 0.1030, 0.0973));
	h += dot(h, h.yzx + 33.33);
	float choice = floor(fract((h.x + h.y) * h.z) * variants);
	vec2 texel = tile_origin + choice * variant_step + mod(floor(ground_position), repeat_size) + 0.5;
	COLOR = texture(TEXTURE, texel * TEXTURE_PIXEL_SIZE) * v_modulate;
}
