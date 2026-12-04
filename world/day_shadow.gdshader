shader_type canvas_item;

uniform float sunlight = 1.0;
uniform sampler2D lamp_coverage : filter_linear, repeat_disable;

void fragment() {
	if (sunlight < 1.0) {
		float lamplight = texture(lamp_coverage, SCREEN_UV).r;
		COLOR.a *= max(sunlight, smoothstep(0.0, 0.15, lamplight));
	}
}
