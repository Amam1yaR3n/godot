extends RefCounted

const SHAPES := preload("res://characters/action_shapes.json")
const ACTIONS := ["punch", "swing", "rise", "hit"]
const VIEWS := ["front", "back", "side"]

# Build only poses this resident actually uses, from its own current directional pixels.
var _originals: Array[Texture2D] = [null, null, null]
var _images: Array[Image] = [null, null, null]
var _frames: Array[Dictionary] = [{}, {}, {}]


func frame(rig: CharacterRig, action: int, row: int, phase: int) -> Texture2D:
	var views := [rig.front_texture, rig.back_texture, rig.side_texture]
	if views[row] != _originals[row]:
		_originals[row] = views[row]
		_images[row] = _originals[row].get_image()
		var raw := _images[row]
		raw.resize(raw.get_width() >> 1, raw.get_height() >> 1, Image.INTERPOLATE_NEAREST)
		_frames[row].clear()
	var id := action * 5 + phase
	if not _frames[row].has(id):
		var key: Array = SHAPES.data[ACTIONS[action]][VIEWS[row]][phase]
		_frames[row][id] = _draw(_images[row], key)
	return _frames[row][id]


func _draw(source: Image, key: Array) -> Texture2D:
	var bounds := source.get_used_rect()
	var picture := Image.create_empty(source.get_width(), source.get_height(), false, Image.FORMAT_RGBA8)
	var ratio := bounds.size.y / 66.0
	var hem := bounds.end.y - 1
	var collar := bounds.position.y + roundi(bounds.size.y * 0.36)
	var shift := roundi(key[1] * ratio)
	var top := collar + shift
	for y in range(maxi(0,bounds.position.y + shift - 2), hem + 1):
		# The head moves as a single piece. Blend its follow-through into the collar.
		var weight := clampf(float(hem-y) / (hem-top), 0, 1)
		var head := clampf(float(top-y) / 4.0, 0, 1)
		var sy := roundi(y - shift*weight - key[4]*ratio*head)
		if sy < bounds.position.y or sy >= bounds.end.y:
			continue
		var dx := roundi((key[0]*weight + key[3]*head)*ratio)
		var spread := roundi(key[2]*ratio*weight*(1.0-head))
		var strip := source.get_region(Rect2i(bounds.position.x,sy,bounds.size.x,1))
		if spread:
			strip.resize(strip.get_width()+spread*2,1,Image.INTERPOLATE_NEAREST)
		picture.blit_rect(strip,Rect2i(Vector2i.ZERO,strip.get_size()),Vector2i(bounds.position.x+dx-spread,y))
	picture.resize(picture.get_width()*2,picture.get_height()*2,Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(picture)
