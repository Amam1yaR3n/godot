shader_type canvas_item;
render_mode unshaded, blend_disabled;

uniform sampler2D world_frame : hint_screen_texture, repeat_disable, filter_nearest;
uniform float strength : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec3 scene = texture(world_frame, SCREEN_UV).rgb;
	vec2 offset = (UV - vec2(0.5)) * 2.0;
	float edge = smoothstep(0.10, 1.72, dot(offset, offset));
	float luma = dot(scene, vec3(0.299, 0.587, 0.114));
	vec3 muted = mix(scene, vec3(luma), 0.76);
	vec3 graded = muted * vec3(0.96, 0.89, 1.03) + vec3(0.018, 0.007, 0.029);
	graded *= 1.02 - 0.57 * edge;
	COLOR = vec4(mix(scene, graded, strength), 1.0);
}
