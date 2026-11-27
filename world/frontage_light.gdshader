shader_type canvas_item;

// Heights and footprint samples use the local pixel grid of the artwork.
uniform float front_y = 0.0;
uniform float lit_height = 48.0;
// A non-rectangular footprint stores its facing edge and wall height per column.
uniform bool shaped = false;
uniform float left_x;
uniform sampler2D footprint : filter_nearest, repeat_disable;
uniform bool repainted = false;
uniform vec4 base : source_color;
uniform vec4 accent : source_color;
uniform vec4 new_base : source_color;
uniform vec4 new_accent : source_color;
varying vec4 modulation;
varying vec2 local_pixel;
varying flat vec2 screen_down;
varying float surface_gain;

void vertex() {
	modulation = COLOR;
	local_pixel = VERTEX;
	screen_down = (CANVAS_MATRIX * MODEL_MATRIX * vec4(0., 1., 0., 0.)).xy;
}

void fragment() {
	float front = front_y;
	float reach = lit_height;
	if (shaped) {
		int x = clamp(int(floor(local_pixel.x - left_x)), 0, textureSize(footprint, 0).x - 1);
		vec2 edge = texelFetch(footprint, ivec2(x, 0), 0).rg;
		front = edge.x;
		reach = edge.y;
	}
	float height = max(front - local_pixel.y, 0.);
	if (repainted) {
		vec4 ink = texture(TEXTURE, UV);
		if (distance(ink.rgb, base.rgb) < .002) {
			ink.rgb = new_base.rgb;
		} else if (distance(ink.rgb, accent.rgb) < .002) {
			ink.rgb = new_accent.rgb;
		}
		COLOR = ink * modulation;
	}
	// Query the pavement just outside the solid, including its own shadow polygon.
	SHADOW_VERTEX += screen_down * (height + 2.);
	surface_gain = 1. - smoothstep(reach * .3, reach, height);
}

void light() {
	LIGHT = vec4(COLOR.rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY * surface_gain, LIGHT_COLOR.a);
}
