shader_type canvas_item;

uniform sampler2D runners : source_color, filter_nearest, repeat_disable;
uniform sampler2D bermuda_grass : source_color, filter_nearest, repeat_disable;
uniform sampler2D white_clover : source_color, filter_nearest, repeat_disable;
uniform sampler2D common_yarrow : source_color, filter_nearest, repeat_disable;
uniform vec2 tile_origin;
uniform float variants;
varying vec2 ground_position;
varying vec4 tint;

void vertex() {
	ground_position = VERTEX;
	tint = COLOR;
}

float random_cell(vec2 cell) {
	vec3 h = fract(vec3(cell.xyx) * vec3(.1031, .1030, .0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.x + h.y) * h.z);
}

void fragment() {
	vec2 p = floor(ground_position);
	float tile = floor(random_cell(floor(p / 32.0)) * variants);
	vec2 texel = tile_origin + vec2(tile * 32.0, 0.0) + mod(p, 32.0) + 0.5;
	vec4 grass = texture(TEXTURE, texel * TEXTURE_PIXEL_SIZE);

	// Broad, low-contrast islands of lighter and darker growth cross tile seams.
	vec2 field = vec2(p.x + 0.29 * p.y, p.y - 0.18 * p.x) / vec2(137.0, 79.0);
	vec2 field_cell = floor(field);
	vec2 f = smoothstep(vec2(0.0), vec2(1.0), fract(field));
	float cover = mix(mix(random_cell(field_cell), random_cell(field_cell + vec2(1, 0)), f.x),
	                  mix(random_cell(field_cell + vec2(0, 1)), random_cell(field_cell + 1.0), f.x), f.y);
	float tone = step(0.39, cover) + step(0.61, cover) - 1.0;
	grass.rgb += tone * vec3(0.013, 0.010, 0.015);

	// Each runner fits inside its cell. Longer and shorter forms mingle
	// in loose colonies, with broad uninterrupted stretches between them.
	vec2 pitch = vec2(49.0, 31.0);
	vec2 cell = floor(p / pitch);
	float colony = random_cell(floor(cell / vec2(4.0, 3.0)));
	if (random_cell(cell + 9.0) < 0.14 + 0.66 * colony) {
		vec2 offset = floor(vec2(random_cell(cell + 3.0), random_cell(cell + 7.0)) * (pitch - vec2(32.0, 16.0)));
		vec2 local = mod(p, pitch) - offset;
		if (all(greaterThanEqual(local, vec2(0.0))) && all(lessThan(local, vec2(32.0, 16.0)))) {
			float form = floor(random_cell(cell + 19.0) * 4.0);
			vec4 runner = texture(runners, (local + vec2(form * 32.0, 0.0) + 0.5) / vec2(128.0, 16.0));
			grass.rgb = mix(grass.rgb, runner.rgb, runner.a);
		}
	}
	// Short turf grows between the coarser runners. Jitter whole, native-pixel
	// silhouettes within each cell, keeping every leaf inside the lawn polygon.
	vec2 turf_pitch = vec2(31.0, 20.0);
	vec2 turf_cell = floor((p + vec2(13.0, 7.0)) / turf_pitch);
	vec2 jitter = floor(vec2(random_cell(turf_cell + 29.0), random_cell(turf_cell + 37.0)) * (turf_pitch - vec2(24.0, 12.0)));
	vec2 leaf = mod(p + vec2(13.0, 7.0), turf_pitch) - jitter;
	float stand = random_cell(floor((turf_cell * turf_pitch + vec2(68, 33)) / vec2(115, 81)));
	if (random_cell(turf_cell + 43.0) < 0.40 + 0.44 * stand &&
			all(greaterThanEqual(leaf, vec2(0))) && all(lessThan(leaf, vec2(24, 12)))) {
		float form = floor(4.0 * random_cell(turf_cell + 47.0));
		vec2 uv = (leaf + vec2(form * 24.0, 0) + 0.5) / vec2(96, 12);
		float species = random_cell(turf_cell + 61.0);
		vec4 sprig;
		if (species < 0.10 + 0.38 * stand) {
			sprig = texture(white_clover, uv);
		} else if (species > 0.66 + 0.24 * stand) {
			sprig = texture(common_yarrow, uv);
		} else {
			sprig = texture(bermuda_grass, uv);
		}
		grass.rgb = mix(grass.rgb, sprig.rgb, sprig.a);
	}
	COLOR = grass * tint;
}
