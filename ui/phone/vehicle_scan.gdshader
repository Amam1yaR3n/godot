shader_type canvas_item;
render_mode unshaded;

uniform sampler2D street : hint_screen_texture, repeat_disable, filter_nearest;
uniform float logical_height = 320.0;

void fragment() {
	vec3 original = texture(street, SCREEN_UV).rgb;
	float light = dot(original, vec3(0.28, 0.59, 0.13));
	vec3 film = mix(vec3(0.032, 0.093, 0.117), vec3(0.70, 0.87, 0.81), light);
	vec2 edge = 2.0 * SCREEN_UV - 1.0;
	float shade = 1.0 - 0.15 * dot(edge, edge);
	float line = step(3.0, mod(floor(UV.y * logical_height), 4.0));
	COLOR = vec4(mix(film, original, 0.26) * (shade - 0.034 * line), 1.0);
}
