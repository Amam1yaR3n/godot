@tool
extends RefCounted

const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const SHIRTS := preload("res://characters/crowd/shirts.png")
const SWIMWEAR := [
	preload("res://characters/crowd/swim_halter.png"),
	preload("res://characters/crowd/swim_striped.png"),
	preload("res://characters/crowd/swim_one_piece.png"),
	preload("res://characters/crowd/swim_shorts.png"),
]
const HEADS := preload("res://characters/crowd/heads.png")
const SIZE := 52
const FOOT := 48
const LIFT := [0, 0, 1, 1, 0, 0, 1, 1]
const LEAN := [0, 0, 1, 0, 0, 0, -1, 0]
const PROFILE_LEAN := [0, 1, 1, 0, 0, 1, 1, 0]
static var _shirts: Image
static var _heads: Image
static var _swimwear: Dictionary[int, Image] = {}


static func _indices(texture: Texture2D) -> Image:
	var image := texture.get_image()
	image.convert(Image.FORMAT_R8)
	return image


static func prepare_atlases() -> void:
	if _shirts == null:
		_shirts = _indices(SHIRTS)
	if _heads == null:
		_heads = _indices(HEADS)


static func _colored(atlas: Image, rect: Rect2i, palette: PackedColorArray) -> Image:
	var colors_rgba := PackedInt32Array()
	colors_rgba.resize(palette.size())
	for i in range(1, palette.size()):
		colors_rgba[i] = palette[i].to_abgr32()
	var indices := atlas.get_region(rect).get_data()
	var pixels := PackedInt32Array()
	pixels.resize(indices.size())
	for i in indices.size():
		pixels[i] = colors_rgba[indices[i]]
	return Image.create_from_data(rect.size.x, rect.size.y, false, Image.FORMAT_RGBA8, pixels.to_byte_array())


static func hand_for_skin(size: int, colors: PackedColorArray) -> ImageTexture:
	# Use the same drawn circle and highlights as the matching size of authored hand.
	var image := Image.create_empty(size, size, false, Image.FORMAT_RGBA8)
	var center := Vector2.ONE * (size-1) * 0.5
	for y in size:
		for x in size:
			var p := Vector2(x,y)
			var radius := size * 0.5
			if p.distance_to(center) <= radius:
				var slot := 10
				if p.distance_to(center) <= radius-1:
					slot = 12
				if p.distance_to(center-Vector2.ONE*0.5) <= radius-1.5:
					slot = 11
				image.set_pixel(x,y,colors[slot])
	return ImageTexture.create_from_image(image)


static func colors(look: Dictionary) -> PackedColorArray:
	var parts: Array = Appearance.CATALOG.data.parts
	var palette := PackedColorArray([Color.TRANSPARENT])
	for source: String in ["shirt_color", "accent_color", "hair_color", "skin_color", "hair_style"]:
		var slots: Array = {"shirt_color":[0,1,2,3], "accent_color":[4,5], "hair_color":[6,7,8],
				"skin_color":[9,10,11,12], "hair_style":[13]}[source]
		for slot: int in slots:
			palette.append(Color(parts[look[source]].palette[slot]))
	if look.has("swim_dye"):
		var dyes: Array = Appearance.SWIM_DYES[look.swim_dye]
		for i in dyes.size():
			palette[i+1] = Color(dyes[i])
	return palette


static func shirt(look: Dictionary, row: int, palette: PackedColorArray) -> Image:
	var h := int(Appearance.CATALOG.data.parts[look.body_shape].height[row])
	if look.has("swimwear"):
		var style: int = look.swimwear
		if not _swimwear.has(style):
			_swimwear[style] = _indices(SWIMWEAR[style])
		return _colored(_swimwear[style], Rect2i(look.body_shape*48, row*32, 48, h), palette)
	if _shirts == null:
		_shirts = _indices(SHIRTS)
	return _colored(_shirts, Rect2i(look.body_shape*48, (look.shirt_style*3+row)*32, 48, h), palette)


static func head(look: Dictionary, row: int, palette: PackedColorArray) -> Image:
	if _heads == null:
		_heads = _indices(HEADS)
	var portrait := _colored(_heads, Rect2i(look.hair_style*24, (look.face_shape*3+row)*32, 24, 32), palette)
	var delta := int(look.head_size)*2
	portrait.resize(24+delta, 32+delta, Image.INTERPOLATE_NEAREST)
	return portrait


# Read the two authored eye marks before small head sizes resample them away.
static func eye_marks(look: Dictionary, row := 0) -> PackedVector2Array:
	if _heads == null:
		_heads = _indices(HEADS)
	var start := Vector2i(look.hair_style*24, (look.face_shape*3+row)*32)
	var delta := int(look.head_size)*2
	var scale := Vector2((24+delta)/24.0,(32+delta)/32.0)
	var eyes := PackedVector2Array()
	# _heads is R8, so each byte is a palette index.
	var indices := _heads.get_region(Rect2i(start, Vector2i(24, 32))).get_data()
	var at := indices.find(13)
	while at >= 0:
		eyes.append((Vector2(at % 24, at / 24) + Vector2(0.5, 0.5)) * scale)
		at = indices.find(13, at + 1)
	return eyes


static func apply(rig: CharacterRig, look: Dictionary) -> void:
	var shape: Dictionary = Appearance.CATALOG.data.parts[look.body_shape]
	var palette := colors(look)
	var shirts: Array[Image] = []
	var heads: Array[Image] = []
	for row in 3:
		shirts.append(shirt(look, row, palette))
		heads.append(head(look, row, palette))
	apply_gait(rig, shirts, heads)
	rig.front_hand_offset = Vector2(shape.hands[0],shape.hands[1])
	rig.side_hand_offset = Vector2(0,shape.hands[1])
	rig.hand_texture = hand_for_skin(shape.hand_size,palette)


# Three native directional layers; all portraits register by their chin at row 22.
static func apply_gait(rig: CharacterRig, shirts: Array[Image], heads: Array[Image], with_run := false) -> void:
	rig.walk_texture = gait_sheet(shirts, heads, false)
	if with_run:
		rig.run_texture = gait_sheet(shirts, heads, true)
	var poses: Array[Texture2D] = []
	for row in 3:
		var pose := AtlasTexture.new()
		pose.atlas = rig.walk_texture
		pose.region = Rect2(0,row*SIZE*2,SIZE*2,SIZE*2)
		poses.append(pose)
	rig.front_texture = poses[0]
	rig.back_texture = poses[1]
	rig.side_texture = poses[2]
	rig.body_offset = Vector2(-SIZE,-2*FOOT)


static func gait_sheet(shirts: Array[Image], heads: Array[Image], running: bool) -> ImageTexture:
	var sheet := Image.create_empty(SIZE*8, SIZE*3, false, Image.FORMAT_RGBA8)
	for row in 3:
		var cloth := shirts[row]
		var portrait := heads[row]
		var h := cloth.get_height()
		var poses := {}
		var head_origin := Vector2i((SIZE-portrait.get_width())>>1, 3-roundi(22.0*portrait.get_height()/32.0))
		for frame in 8:
			var lift: int = LIFT[frame]
			var lean: int = PROFILE_LEAN[frame] if row == 2 else LEAN[frame]
			if running:
				lean = 2 + PROFILE_LEAN[frame] if row == 2 else lean * 2
				lift += 1
			var bounce: int = LIFT[frame] * 3 if running else 0
			var pose := Vector3i(lean, lift, bounce)
			var cell := Vector2i(SIZE * frame, SIZE * row)
			if poses.has(pose):
				sheet.blit_rect(sheet, Rect2i(poses[pose], Vector2i(SIZE, SIZE)), cell)
				continue
			poses[pose] = cell
			var top := Vector2i(SIZE*frame, SIZE*row+FOOT-h-lift-bounce)
			if lean == 0 and lift == 0:
				sheet.blend_rect(cloth, Rect2i(Vector2i.ZERO, cloth.get_size()), top+Vector2i(2,0))
			else:
				for y in h+lift:
					var t := float(y)/(h+lift-1)
					var strip := Rect2i(0, roundi(t*(h-1)), cloth.get_width(), 1)
					# Blit only occupied pixels to keep each frame inside its own cell.
					sheet.blend_rect(cloth, strip, top+Vector2i(2+roundi(lean*(1-t)),y))
			sheet.blend_rect(portrait, Rect2i(Vector2i.ZERO,portrait.get_size()), top+head_origin+Vector2i(lean,0))
	sheet.resize(SIZE*16,SIZE*6,Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(sheet)
