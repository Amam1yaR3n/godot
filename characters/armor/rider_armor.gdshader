shader_type canvas_item;
#include "res://vehicles/body_paint.gdshaderinc"

uniform sampler2D fit_map : filter_nearest, repeat_disable;
uniform sampler2D vest : source_color, filter_nearest, repeat_disable;
uniform bool foreground = false;
uniform float feet_world_y;
varying float world_y;
varying flat vec2 screen_down;
varying vec4 tint;

void vertex() {
	tint = COLOR;
	world_y = (MODEL_MATRIX * vec4(VERTEX, 0., 1.)).y;
	screen_down = (CANVAS_MATRIX * vec4(0., 1., 0., 0.)).xy;
}

void fragment() {
	vec4 base = texture(TEXTURE, UV);
	vec4 fit = texture(fit_map, UV);
	// Blue-grey polo fabric only. The rig's detached skin-coloured hands inherit this material.
	if (fit.a > 0.5 && base.b > base.r && (!foreground || fit.b > 0.5)) {
		vec2 pixel = floor(fit.rg * 255.0 + 0.5);
		vec4 layer = texture(vest, (pixel + 0.5) / vec2(240.0, 80.0));
		base.rgb = mix(base.rgb, layer.rgb, layer.a);
	}
	if (foreground && ink_count > 0) {
		base = painted(base);
	}
	COLOR = tint * base;
	SHADOW_VERTEX += screen_down * (feet_world_y - world_y);
}
