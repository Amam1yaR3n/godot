shader_type canvas_item;

varying vec2 ground_position;

void vertex() {
	ground_position = VERTEX;
}

float seed(vec2 cell) {
	vec3 h = fract(vec3(cell.xyx) * vec3(.1031, .1030, .0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

void fragment() {
	vec3 base = COLOR.rgb;
	vec2 p = floor(ground_position);
	// Sparse native-pixel marks stay the same size everywhere on the map.
	vec2 cell = floor(p / vec2(39., 29.));
	float s = seed(cell);
	vec2 mark = mod(p, vec2(39., 29.)) - floor(vec2(s, seed(cell + 17.)) * vec2(30., 22.) + 3.);
	float detail = 0.;
	if (base.g > base.r * 1.14 && base.b < base.g * .87) {
		// Paired grass blades and a few low, irregular patches.
		if (s > .38 && ((mark.y == 0. && abs(mark.x) <= 1.) ||
				(mark.x == -2. && mark.y == -1.) || (mark.x == 1. && mark.y == -2.))) {
			detail = -.063;
		}
		if (s > .83 && mark.y == -1. && mark.x == 0.) { detail = .056; }
	} else if (base.r < base.g * .77) {
		// Broken, slightly staggered crests in the bay and shallows.
		if (s > .46 && mark.x >= 0. && mark.x < 4. + floor(s * 5.) &&
				mark.y == step(3., mark.x)) { detail = .049; }
	} else if (base.r > base.b * 1.17) {
		if (s > .51 && mark.y == 0. && abs(mark.x) <= 1.) { detail = -.048; }
		if (s > .65 && mark.y == -1. && mark.x == 2.) { detail = .051; }
	} else if (s > .7 && mark.y == 0. && abs(mark.x) < 2.) {
		detail = -.024;
	}
	float visibility = 1. - smoothstep(1.5, 7., max(fwidth(ground_position).x, fwidth(ground_position).y));
	COLOR.rgb = clamp(base + detail * visibility, vec3(0.), vec3(1.));
}
