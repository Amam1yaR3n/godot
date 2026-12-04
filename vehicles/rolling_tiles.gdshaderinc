uniform sampler2D wheel_map : filter_nearest, repeat_disable;
uniform sampler2D wheel_tiles : source_color, filter_nearest, repeat_disable;

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	ivec2 pixel = ivec2(floor(UV / TEXTURE_PIXEL_SIZE));
	int width = textureSize(TEXTURE, 0).x;
#ifdef CLIP_ROLLING_PIXEL
	if (clip_rolling_pixel(pixel)) {
		discard;
	}
#endif
	ivec2 tile = ivec2(0);
	if (pixel.x >= width) {
		tile = ivec2(round(texelFetch(wheel_map, pixel / 8, 0).rg * 255.0));
	}
	vec4 ink;
	if (tile == ivec2(0)) {
		ink = texelFetch(TEXTURE, ivec2(pixel.x % width, pixel.y), 0);
	} else {
		ink = texelFetch(wheel_tiles, tile * 8 + pixel % 8, 0);
	}
#ifdef BODY_PAINT
	ink = painted(ink);
#endif
	COLOR = ink * tint;
}
