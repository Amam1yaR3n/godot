shader_type canvas_item;

uniform sampler2D tractor_elevation : filter_nearest, repeat_disable;
uniform sampler2D trailer_elevation : filter_nearest, repeat_disable;
// Translate a trailer-frame pixel to its position in the tractor's directional strip.
uniform ivec2 tractor_offset;
uniform int tractor_heading;

bool clip_rolling_pixel(ivec2 pixel) {
	ivec2 trailer_size = textureSize(trailer_elevation, 0);
	ivec2 tractor_size = textureSize(tractor_elevation, 0) / ivec2(1, 8);
	ivec2 trailer_pixel = ivec2(pixel.x % trailer_size.x, pixel.y);
	ivec2 tractor_pixel = ivec2(trailer_pixel.x, pixel.y % (trailer_size.y / 8)) + tractor_offset;
	if (all(greaterThanEqual(tractor_pixel, ivec2(0))) && all(lessThan(tractor_pixel, tractor_size))) {
		tractor_pixel.y += tractor_heading * tractor_size.y;
		// Along one screen ray, a higher surface lies closer to this camera.
		return texelFetch(tractor_elevation, tractor_pixel, 0).r > texelFetch(trailer_elevation, trailer_pixel, 0).r;
	}
	return false;
}

#define CLIP_ROLLING_PIXEL
#include "res://vehicles/rolling_tiles.gdshaderinc"
