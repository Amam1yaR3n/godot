shader_type canvas_item;
render_mode unshaded;

// Style reference: https://www.gtavicecityhub.com/assets/img/hud/hud-mk-minimap-pink-route.webp
// The compact radar samples the same survey as the pause map.
uniform sampler2D chart : filter_linear_mipmap, repeat_disable;
uniform vec2 extent;
uniform vec4 chart_uv; // top-left UV and UV span
uniform vec2 zone_center;
uniform float zone_radius;
uniform vec4 zone_color : source_color;

// build_map.py paints surveyed building footprints with this exact palette entry.
bool building_at(ivec2 cell) {
	vec3 rgb = texelFetch(chart, cell, 0).rgb;
	vec3 delta = abs(rgb - vec3(152.0, 126.0, 108.0) / 255.0);
	return max(max(delta.r, delta.g), delta.b) < 0.5 / 255.0;
}

void fragment() {
	vec2 p = UV * extent;
	vec2 uv = chart_uv.xy + UV * chart_uv.zw;
	vec3 terrain = texture(chart, uv).rgb;
	if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
		terrain = vec3(0.314, 0.561, 0.600);
	}

	// Keep roads bright and retain the survey colours for grass, buildings and water.
	float light = dot(terrain, vec3(0.28, 0.53, 0.19));
	vec3 ink = mix(vec3(light), terrain, 0.74) * 0.97 + 0.035;
	ivec2 chart_size = textureSize(chart, 0);
	ivec2 cell = ivec2(floor(uv * vec2(chart_size)));
	if (all(greaterThanEqual(cell, ivec2(0))) && all(lessThan(cell, chart_size)) && building_at(cell)) {
		ink = vec3(0.69, 0.40, 0.29);
	}
	if (zone_radius > 0.0) {
		float d = length(p - zone_center) - zone_radius;
		float fill = 0.31 * (1.0 - smoothstep(-0.3, 0.3, d));
		float outline = 0.78 * (1.0 - smoothstep(0.2, 0.7, abs(d)));
		ink = mix(ink, zone_color.rgb, max(fill, outline));
	}

	float radius = 4.6;
	vec2 q = abs(p - 0.5 * extent) - (0.5 * extent - radius);
	float edge = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - radius;
	float aa = max(fwidth(edge), 0.15);
	float mask = 1.0 - smoothstep(-aa, 0.0, edge);
	float rim = smoothstep(-0.55 - aa, -0.55, edge);
	COLOR = vec4(mix(ink, vec3(0.87, 0.87, 0.85), rim * 0.58), mask * 0.87);
}
