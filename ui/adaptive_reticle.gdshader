shader_type canvas_item;
render_mode unshaded;

uniform sampler2D background : hint_screen_texture, repeat_disable, filter_nearest;

void fragment() {
	// Keep the colored result marker distinct from the two-tone crosshair.
	if (abs(COLOR.r - COLOR.b) < 0.12) {
		float luminance = dot(texture(background, SCREEN_UV).rgb, vec3(0.299, 0.587, 0.114));
		float core = step(0.55, COLOR.r);
		float ink = mix(core, 1.0 - core, step(0.5, luminance));
		COLOR.rgb = mix(vec3(0.12), vec3(0.94), ink);
	}
}
