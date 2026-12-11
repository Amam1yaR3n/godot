shader_type canvas_item;
render_mode blend_add;

varying vec3 road_color;

void fragment() {
	road_color = COLOR.rgb;
	COLOR = vec4(0.0, 0.0, 0.0, 1.0);
}

void light() {
	LIGHT = vec4(road_color * LIGHT_COLOR.rgb * LIGHT_ENERGY, LIGHT_COLOR.a);
}
