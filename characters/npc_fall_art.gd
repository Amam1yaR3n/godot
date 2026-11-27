extends RefCounted

const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")

# Each drawing has its own hip, shoulder and head timing. Coordinates below
# are native map pixels; CharacterRig stores artwork at twice that resolution.
const DURATION := 0.42
const TIMES := [0.0, 0.055, 0.115, 0.175, 0.225, 0.275, 0.34, DURATION]
const TORSO_ANGLE := [0, 8, 23, 45, 67, 83, 76, 79]
const HEAD_ANGLE := [0, 3, 11, 27, 48, 73, 69, 73]
const HIP_TRAVEL := [0.0, 0.01, 0.07, 0.16, 0.26, 0.32, 0.32, 0.32]
const HAND_TRAVEL := [0.0, 0.06, 0.19, 0.43, 0.74, 1.06, 0.97, 1.0]
const SIZE := Vector2i(100, 78)
const ORIGIN := Vector2(49, 58)

var _shirts := {}
var _heads := {}
var _look: Dictionary
var _palette: PackedColorArray
var _initial_hands: Array[Vector2] = []
var _last := -1
var _dead := false
var _death_head: Image
var _eye_center: Vector2
var _eye_span: int
var _head_ink := {}


func _init(rig: CharacterRig) -> void:
	if rig.fall_parts_texture:
		_read_authored_parts(rig.fall_parts_texture.get_image())
	elif "look" in rig:
		_look = rig.get("look")
	else:
		var id := rig.front_texture.resource_path.get_base_dir().get_file()
		for i in Appearance.CATALOG.data.parts.size():
			if Appearance.CATALOG.data.parts[i].id == id:
				for field: String in Appearance.FIELDS:
					_look[field] = i
				_look.face_shape = Appearance.CATALOG.data.faces.size()
				_look.head_size = 0
				break
	if not rig.fall_parts_texture:
		_palette = Wardrobe.colors(_look)
	for i in range(7,15):
		_head_ink[_palette[i].to_rgba32()] = _palette[7] if i <= 9 else _palette[10]
	_head_ink[_palette[13].to_rgba32()] = _palette[13]
	for hand in rig.hands:
		_initial_hands.append(hand.position * 0.5)


# The native atlas holds a 48×32 shirt over a 24×32 head in each direction.
# The bottom scanline stores the same palette slots as the crowd wardrobe.
func _read_authored_parts(atlas: Image) -> void:
	for i in 15:
		_palette.append(atlas.get_pixel(i, 64))
	for row in 3:
		var shirt := atlas.get_region(Rect2i(48 * row, 0, 48, 32))
		_shirts[row] = shirt.get_region(Rect2i(0, 0, 48, shirt.get_used_rect().end.y))
		_heads[row] = atlas.get_region(Rect2i(48 * row, 32, 24, 32))
	var front: Image = _heads[0]
	_death_head = front.duplicate()
	var eyes := PackedVector2Array()
	for y in front.get_height():
		for x in front.get_width():
			if front.get_pixel(x, y) == _palette[13]:
				eyes.append(Vector2(x, y) + Vector2(0.5, 0.5))
				_death_head.set_pixel(x, y, _palette[11])
	_eye_center = (eyes[0] + eyes[1]) * 0.5
	_eye_span = roundi(absf(eyes[1].x - eyes[0].x)) + 1


func _load_view(row: int) -> void:
	if not _shirts.has(row):
		_shirts[row] = Wardrobe.shirt(_look, row, _palette)
		_heads[row] = Wardrobe.head(_look, row, _palette)


# Sample each projected part on the native pixel grid. Only the shirt gets
# a lower side wall: use its actual hem silhouette, seam ink and shadow dye.
func _project(source: Image, pivot: Vector2, basis: Transform2D, thickness: int) -> Image:
	var out := Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	var rect := source.get_used_rect()
	var corners := basis * Rect2(Vector2(rect.position)-pivot, Vector2(rect.size))
	var area := Rect2i(corners.grow(2)).intersection(Rect2i(Vector2i.ZERO,SIZE))
	var inverse := basis.affine_inverse()
	var silhouette := BitMap.new()
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var uv := Vector2i((inverse * (Vector2(x,y)+Vector2(0.5,0.5)) + pivot).floor())
			if rect.has_point(uv):
				out.set_pixel(x, y, source.get_pixelv(uv))
	if thickness > 0:
		for x in range(area.position.x, area.end.x):
			var column_top := -1
			var column_end := -1
			for y in range(area.position.y, area.end.y):
				if out.get_pixel(x,y).a > 0:
					if column_top == -1:
						column_top = y
					column_end = y
			if column_top == -1:
				continue
			var depth := mini(thickness, ceili((column_end-column_top+1)*0.5))
			for d in range(depth+1):
				out.set_pixel(x,column_end+d,_palette[4])
	# Nearest-neighbour sampling of an oblique one-pixel line can skip ink.
	# Re-ink only the exposed boundary after projecting each solid part.
	silhouette.create_from_image_alpha(out)
	var painted := out.get_used_rect()
	for y in range(painted.position.y,painted.end.y):
		for x in range(painted.position.x,painted.end.x):
			if not silhouette.get_bit(x,y):
				continue
			if silhouette.get_bit(x-1,y) and silhouette.get_bit(x+1,y) and silhouette.get_bit(x,y-1) and silhouette.get_bit(x,y+1):
				continue
			var pixel := out.get_pixel(x,y)
			var ink: Color = _palette[1] if thickness > 0 else _head_ink.get(pixel.to_rgba32(),pixel)
			out.set_pixel(x,y,ink)
	return out


func draw(rig: CharacterRig, side: float, elapsed: float, dead := false) -> void:
	var frame := TIMES.size()-1
	while elapsed < float(TIMES[frame]):
		frame -= 1
	if frame == _last and _dead == dead:
		return
	_dead = dead
	_last = frame
	if frame == 0:
		return
	var standing := mini(int(rig.facing),2)
	var row := standing
	if standing == 2 and frame >= 3:
		row = 0 # The shoulder rolls open towards the camera.
	_load_view(row)
	var cloth: Image = _shirts[row]
	var h := float(cloth.get_height())
	var w := float(cloth.get_used_rect().size.x)
	var a := deg_to_rad(TORSO_ANGLE[frame])
	var roll := sin(a)
	var hip := Vector2(-side*h*float(HIP_TRAVEL[frame]), -roll*(w*0.24+2))
	var along := Vector2(-side*roll*0.93, cos(a)*(1.0-0.18*roll))
	var across := Vector2(cos(a), side*roll*0.58)
	if standing == 2 and row == 2 and rig.facing == CharacterRig.Facing.LEFT:
		across = -across
	var cloth_basis := Transform2D(across, along, ORIGIN+hip)
	var image := _project(cloth, Vector2(24,h), cloth_basis, roundi(roll*w*0.17))
	var neck := hip-along*(h-2.5)
	var head_row := standing if frame <= 3 else row
	if dead and frame >= 3:
		head_row = 0
	_load_view(head_row)
	var portrait: Image = _heads[head_row]
	if dead and head_row == 0:
		if _death_head == null:
			var colors := _palette.duplicate()
			colors[13] = colors[11]
			_death_head = Wardrobe.head(_look, 0, colors)
			var eyes := Wardrobe.eye_marks(_look)
			_eye_center = (eyes[0] + eyes[1]) * 0.5
			_eye_span = floori(eyes[1].x) - floori(eyes[0].x) + 1
		portrait = _death_head
	var tilt := deg_to_rad(HEAD_ANGLE[frame])*side
	var head_x := Vector2.RIGHT.rotated(tilt)
	if head_row == 2 and rig.facing == CharacterRig.Facing.LEFT:
		head_x = -head_x
	var head_basis := Transform2D(head_x, Vector2.DOWN.rotated(tilt), ORIGIN+neck)
	var pivot := Vector2(portrait.get_width()*0.5,22.0*portrait.get_height()/32.0)
	var head := _project(portrait, pivot, head_basis, 0)
	if dead and head_row == 0:
		var center := head_basis * (_eye_center - pivot)
		var middle_pixel := Vector2i(center.floor())
		var half_width := (_eye_span - 1) * 0.5
		# Project the four tips with the face, then join them at one native pixel.
		for x: float in [-half_width, half_width]:
			for y: float in [-1.0, 1.0]:
				var tip := center + head_basis.basis_xform(Vector2(x, y))
				for pixel in Geometry2D.bresenham_line(middle_pixel, Vector2i(tip.floor())):
					head.set_pixelv(pixel, _palette[13])
	image.blend_rect(head,Rect2i(Vector2i.ZERO,SIZE),Vector2i.ZERO)
	if frame >= 3:
		_ground_shadow(rig,image,roll)
	image.resize(SIZE.x*2,SIZE.y*2,Image.INTERPOLATE_NEAREST)
	rig.body.hframes = 1
	rig.body.vframes = 1
	rig.body.texture = ImageTexture.create_from_image(image)
	rig.body.offset = -ORIGIN*2
	rig.body.flip_h = false

	var near_hand := CharacterRig.Hand.RIGHT if rig.facing == CharacterRig.Facing.RIGHT else CharacterRig.Hand.LEFT
	if standing != 2:
		near_hand = CharacterRig.Hand.LEFT if _initial_hands[0].x * side < 0 else CharacterRig.Hand.RIGHT
	var t := float(HAND_TRAVEL[frame])
	for which: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		var target := Vector2(side*h*0.33, -0.5) if which == near_hand else Vector2(side*h*0.74,-w*0.38-6)
		var hand := _initial_hands[which].lerp(target,t)
		hand.y -= sin(PI*minf(t,1.0))*(1 if which == near_hand else 3)
		rig.pose_hand(which, hand.round()*2, 0, which != near_hand)


# Project the assembled silhouette onto the ground. Stepping each column
# keeps the shadow tight under a small head as well as a broad shirt.
func _ground_shadow(rig: CharacterRig, image: Image, roll: float) -> void:
	var shadow: Polygon2D = rig.get_node("ContactShadow")
	var core: Polygon2D = shadow.get_node("Core")
	shadow.scale = Vector2.ONE
	var bounds := image.get_used_rect()
	var far := PackedVector2Array()
	var near := PackedVector2Array()
	for x in range(bounds.position.x,bounds.end.x):
		var top := bounds.position.y
		var bottom := bounds.end.y-1
		while top <= bottom and image.get_pixel(x,top).a == 0:
			top += 1
		if top > bottom:
			continue
		while image.get_pixel(x,bottom).a == 0:
			bottom -= 1
		var ground_x := x-ORIGIN.x+1
		var far_y := floorf((top-ORIGIN.y)*0.5*roll)+2
		var near_y := maxf(far_y+1,ceilf((bottom-ORIGIN.y)*0.72*roll)+2)
		for step in 2:
			far.append(Vector2(ground_x+step,far_y)*2)
			near.append(Vector2(ground_x+step,near_y)*2)
	near.reverse()
	far.append_array(near)
	shadow.polygon = far
	core.polygon = far
	core.scale = Vector2(0.92,0.84)
