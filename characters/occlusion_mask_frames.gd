extends RefCounted

const PATH := "res://characters/occlusion_masks.zip"
const CACHE_LIMIT := 48

class Frame:
	var offset: Vector2
	var image: Image

static var archive: ZIPReader
static var index: Dictionary
static var cache: Dictionary[String, Frame] = {}


static func prepare_index() -> void:
	if not archive:
		archive = ZIPReader.new()
		if archive.open(PATH) == OK:
			index = JSON.parse_string(archive.read_file("index.json").get_string_from_utf8())


static func get_frame(texture: Texture2D, rect: Rect2, solid: bool) -> Frame:
	if texture.resource_path.is_empty():
		return null
	if not archive:
		prepare_index()
	var regions: Dictionary = index.get(texture.resource_path, {})
	if regions.is_empty() or rect != Rect2(Rect2i(rect)):
		return null
	var key := "%d,%d,%d,%d" % [rect.position.x, rect.position.y, rect.size.x, rect.size.y]
	var ids = regions.get(key)
	if ids == null:
		return null
	var id: String = ids[int(solid)] if ids is Array else ids
	if cache.has(id):
		return cache[id]
	var bytes := archive.read_file(id)
	var result := Frame.new()
	result.offset = Vector2(bytes.decode_u16(0), bytes.decode_u16(2))
	var width := bytes.decode_u16(4)
	var height := bytes.decode_u16(6)
	if width and height:
		result.image = Image.create_from_data(width, height, false, Image.FORMAT_L8, bytes.slice(8))
	if cache.size() >= CACHE_LIMIT:
		cache.erase(cache.keys()[0])
	cache[id] = result
	return result
