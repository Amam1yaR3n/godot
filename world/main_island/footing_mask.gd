extends Resource
## Shared 32×32 bit tiles keep the large uniform areas of land and sea compact.
@export var size: Vector2i
@export var tile_ids: PackedByteArray
@export var tiles: PackedByteArray


func get_bitv(pixel: Vector2i) -> bool:
	if pixel.x < 0 or pixel.y < 0 or pixel.x >= size.x or pixel.y >= size.y:
		return false
	var columns := (size.x + 31) >> 5
	var cell := (pixel.y >> 5) * columns + (pixel.x >> 5)
	var tile := tile_ids.decode_u16(cell * 2)
	var offset := tile * 128 + (pixel.y & 31) * 4 + ((pixel.x & 31) >> 3)
	return (tiles[offset] & (128 >> (pixel.x & 7))) != 0
