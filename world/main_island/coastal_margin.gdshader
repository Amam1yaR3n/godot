shader_type canvas_item;

varying vec2 map_position;

void vertex() {
	map_position = VERTEX;
}

void fragment() {
	vec2 pixel = floor(map_position);
	vec2 offset = pixel + 0.5 - map_position;
	vec2 screen_offset = inverse(mat2(dFdx(map_position), dFdy(map_position))) * offset;
	float across = abs(2.0 * (UV.y + dot(vec2(dFdx(UV.y), dFdy(UV.y)), screen_offset)) - 1.0);
	// Small clusters break up the outermost steps while the center covers both banks.
	vec2 cluster = mod(floor(pixel / vec2(4.0, 3.0)), 127.0);
	float grain = fract(dot(cluster, vec2(0.382, 0.613)) + 0.13 * sin(cluster.y));
	float distance_to_edge = across + (grain - 0.5) * 0.22;
	float cover = 1.0 - smoothstep(0.12, 0.92, distance_to_edge);
	COLOR.a *= floor(cover * 5.0 + 0.5) / 5.0;
}
