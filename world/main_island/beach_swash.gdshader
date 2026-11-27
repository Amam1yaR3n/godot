shader_type canvas_item;

uniform float shore_length;
uniform float beach_phase = -1.0;
uniform vec4 shoal : source_color = vec4(0.4902, 0.8118, 0.7608, 1.0);
uniform vec4 foam : source_color = vec4(0.966, 0.974, 0.898, 1.0);
varying vec2 map_position;

void vertex() {
	map_position = VERTEX;
}

float shore_noise(float x) {
	vec2 cells = floor(x) + vec2(0.0, 1.0);
	vec2 h = fract(cells * 0.1031);
	h *= h + 33.33;
	h = fract(h * (h + h));
	return mix(h.x, h.y, smoothstep(0.0, 1.0, fract(x)));
}

float droplet(vec2 offset, vec2 radii) {
	return 1.0 - smoothstep(0.72, 1.15, length(offset / radii));
}

void fragment() {
	// Evaluate the ribbon at native pixel centers at every camera zoom.
	vec2 shore = vec2(UV.x * shore_length, (UV.y - 0.5) * 112.0);
	vec2 pixel_offset = floor(map_position) + 0.5 - map_position;
	vec2 screen_offset = inverse(mat2(dFdx(map_position), dFdy(map_position))) * pixel_offset;
	shore += mat2(dFdx(shore), dFdy(shore)) * screen_offset;
	float along = shore.x;
	float inland = shore.y;
	float ends = smoothstep(0.0, 120.0, min(along, shore_length - along));
	float phase = beach_phase >= 0.0 ? beach_phase : TIME * TAU / 7.2;
	float surge = 0.5 + 0.5 * sin(phase);
	// The local beach shape sets the low and high marks. The whole shore turns together.
	float bank = shore_noise(along / 86.0);
	float scallop = sin(along * 0.092 + 4.2 * shore_noise(along / 39.0));
	float low_mark = 1.6 + 1.3 * scallop;
	float high_mark = 26.0 + 4.0 * scallop + 5.0 * bank;
	float reach = mix(low_mark, high_mark, surge);
	float breakup = 2.0 * shore_noise(along / 9.0 + 0.8 * sin(phase)) - 1.0;
	float lip = mix(5.0, 2.2 + 3.7 * surge + 1.6 * breakup, ends);
	float behind = reach * ends - inland;

	// A thin sheet covers the old foam band, revealing the wet sand as it recedes.
	float wash = 1.0 - smoothstep(3.0, 17.0, behind);
	vec3 water = mix(shoal.rgb, foam.rgb, wash * 0.19);
	// Lobes of foam fold back onto the water, with little channels between them.
	float cluster = shore_noise(along / 15.0 + 0.6 * sin(phase));
	float lobe = smoothstep(0.24, 0.81, cluster);
	float skirt = lip + (0.24 + lobe * 0.76) * (5.0 + 10.5 * surge);
	float fringe = 1.0 - smoothstep(lip - 0.4, lip + 0.4, behind);
	float froth = 1.0 - smoothstep(skirt - 0.5, skirt + 0.5, behind);
	float channel = (1.0 - smoothstep(0.45, 1.5, abs(behind - lip - 1.7 - breakup)))
		* smoothstep(0.48, 0.78, cluster);
	// Open small pools through the thickest foam, leaving bright rims.
	float row = floor((behind + 1.6 * scallop) / 7.0);
	float lane = along + row * 9.0 + 2.0 * sin(phase);
	float seed = shore_noise(floor(lane / 18.0) + 31.0 * row);
	vec2 pool = vec2(mod(lane, 18.0) - 7.0 - 4.0 * seed,
		mod(behind + 1.6 * scallop, 7.0) - 3.5);
	float hole = droplet(pool, vec2(2.0 + 3.2 * seed, 1.1 + 1.1 * seed));
	float white = max(fringe * (0.91 + 0.08 * breakup),
		froth * (0.89 - 0.64 * max(hole, channel)));
	// An incoming broken crest approaches the beach, then dissolves into the wash.
	float arrival = fract(phase / TAU + 0.25);
	float crest_depth = mix(-44.0, high_mark * ends - 12.0, surge) + 2.5 * scallop;
	float crest_strength = smoothstep(0.0, 0.18, arrival) * (1.0 - smoothstep(0.34, 0.60, arrival));
	float crest = (1.0 - smoothstep(1.3, 3.6, abs(inland - crest_depth)))
		* crest_strength * smoothstep(-0.45, 0.6, scallop + 0.55 * breakup);
	float remnant = (1.0 - smoothstep(1.0, 2.35, abs(behind - skirt - 4.3 - 2.0 * breakup)))
		* smoothstep(-0.36, 0.48, breakup) * (0.87 - 0.22 * surge);
	vec3 surface = mix(water, foam.rgb, max(max(white, remnant), 0.86 * crest));
	float cover = max(smoothstep(-13.0, -6.0, inland), sqrt(crest));
	cover *= smoothstep(-0.5, 0.5, behind);

	// Short bursts fan out from individual lobes, then fall back into the wash.
	float group = floor(along / 34.0);
	float scatter = shore_noise(group + 71.0);
	float flight = clamp((arrival - 0.16 - 0.27 * scatter) / 0.23, 0.0, 1.0);
	float arc = 4.0 * flight * (1.0 - flight);
	vec2 drop = vec2(mod(along, 34.0) - 14.0 - 5.0 * scatter, behind);
	float height = arc * (7.5 + 5.5 * scatter);
	float spray = droplet(drop + vec2(-5.5 * flight, height), vec2(2.4, 2.0))
		+ droplet(drop + vec2(7.0 * flight + 2.0, 0.62 * height), vec2(2.0, 1.45))
		+ droplet(drop + vec2(-8.0 * flight - 2.0, 0.42 * height), vec2(1.6, 1.15));
	spray = min(spray, 1.0) * smoothstep(0.0, 0.38, arc);
	COLOR = vec4(mix(surface, foam.rgb, spray), max(cover, spray) * ends);
}
