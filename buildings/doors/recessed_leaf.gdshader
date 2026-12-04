shader_type canvas_item;

// Bounds and optional cutout come from the fixed facade, in single-frame texels.
uniform ivec4 bounds;
uniform sampler2D opening_shape : hint_default_white, filter_nearest, repeat_disable;
const int POSES = 7;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

float in_opening(ivec2 p, ivec2 size) {
	if (p.x < bounds.x || p.y < bounds.y || p.x >= bounds.z || p.y >= bounds.w) {
		return 0.0;
	}
	return texture(opening_shape, (vec2(p) + 0.5) / vec2(size)).a;
}

void fragment() {
	ivec2 sheet = textureSize(TEXTURE, 0);
	ivec2 size = ivec2(sheet.x / POSES, sheet.y);
	ivec2 px = clamp(ivec2(UV * vec2(sheet)), ivec2(0), sheet - 1);
	int pose = px.x / size.x;
	ivec2 local = ivec2(px.x % size.x, px.y);
	vec4 ink = texelFetch(TEXTURE, px, 0);
	if (in_opening(local, size) < 0.5) {
		discard;
	}
	if (pose != 0) {
		if (ink.a > 0.0) {
			// The moving face takes the shade of the recess as it retreats.
			ink.rgb *= 1.0 - float(pose) * 0.018;
		} else {
			// Keep the authored stock, counters and glazing visible beyond the jamb.
			// Only the near floor and the shadow cast by the frame are painted here.
			float head = 1.0 - in_opening(local - ivec2(0, 3), size);
			float jamb = 1.0 - min(in_opening(local - ivec2(2, 0), size),
					in_opening(local + ivec2(2, 0), size));
			ink = vec4(0.13, 0.15, 0.14, max(head * 0.38, jamb * 0.30));
			if (in_opening(local + ivec2(0, 4), size) < 0.5) {
				bool lip = in_opening(local + ivec2(0, 1), size) < 0.5;
				ink = vec4(mix(vec3(0.42, 0.40, 0.34), vec3(0.60, 0.56, 0.47), float(lip)), 0.87);
				ink.rgb *= 1.0 - jamb * 0.17;
			}
		}
	}
	COLOR = ink * tint;
}
