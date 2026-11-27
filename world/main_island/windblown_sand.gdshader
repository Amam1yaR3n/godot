shader_type canvas_item;

// Low, broken crests in the exposed dry sand. All lookups use native map
// pixels, so the sand relief stays fixed as the camera moves.
varying vec2 map_pixel;

void vertex() {
	map_pixel = VERTEX;
}

float random_cell(vec2 p) {
	vec3 h = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

float smooth_field(vec2 p) {
	vec2 c = floor(p);
	vec2 f = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(mix(random_cell(c), random_cell(c + vec2(1,0)), f.x),
			   mix(random_cell(c + vec2(0,1)), random_cell(c + vec2(1,1)), f.x), f.y);
}

void fragment() {
	vec2 p = floor(map_pixel);
	vec2 wind = vec2(p.x + p.y * .34, p.y - p.x * .16);
	float bank = smooth_field(wind / vec2(237.0, 100.0));
	float sweep = smooth_field(wind / vec2(83.0, 34.0) + vec2(5,1));
	float strength = smoothstep(.48, .85, bank * .72 + sweep * .28);
	float ridge = fract(wind.y / 10.0 + sweep * 1.45 + bank * 3.1);
	float fleck = random_cell(floor(p / vec2(4,2)));
	vec4 shade = vec4(.67,.54,.39, floor(strength * 4.0) * .012);
	if (strength > .35 && ridge < .23 && fleck < .89) {
		shade.a += .12 * strength;
	} else if (strength > .5 && ridge > .86 && fleck < .74) {
		shade = vec4(.99,.93,.78,.20 * strength);
	}
	COLOR = shade;
}
