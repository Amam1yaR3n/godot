extends RefCounted

const Wardrobe := preload("res://characters/crowd/wardrobe.gd")

# Shorter riders sit nearer the bars. The pelvis and shoulders shift independently
# through the pedal stroke, while the separate hand sprites hold the grips.
static func sheet(look: Dictionary, frame_size: Vector2i, columns: int,
		saddle: Vector3, lean: float, sway: float) -> ImageTexture:
	var palette := Wardrobe.colors(look)
	var body_height: float = Wardrobe.Appearance.CATALOG.data.parts[look.body_shape].height[0]
	var reach_offset := clampf((23.0 - body_height) * 0.42, -2.5, 2.5)
	var atlas := Image.create_empty(frame_size.x * columns, frame_size.y * 8, false, Image.FORMAT_RGBA8)
	# The eight headings share three painted views. Tint and resize each once.
	var shirts: Array[Image] = []
	var heads: Array[Image] = []
	for row in 3:
		var shirt := Wardrobe.shirt(look, row, palette)
		var head := Wardrobe.head(look, row, palette)
		# Rider sheets are drawn at two texels per world pixel.
		for part: Image in [shirt, head]:
			var size := Vector2i((Vector2(part.get_size()) * 1.4).round())
			part.resize(size.x, size.y, Image.INTERPOLATE_NEAREST)
		# One world pixel keeps each authored eye legible on a half-scale chassis.
		for eye in Wardrobe.eye_marks(look, row):
			head.fill_rect(Rect2i(Vector2i((eye * 1.4).floor()), Vector2i(2, 2)), palette[13])
		shirts.append(shirt)
		heads.append(head)
	for heading in 8:
		var row: int = [2, 0, 0, 0, 2, 1, 1, 1][heading]
		var shirt := shirts[row]
		var head := heads[row]
		if heading == 4:
			shirt.flip_x()
			head.flip_x()
		var angle := (heading - 2) * PI / 4
		var poses := {}
		for col in columns:
			var weight := sin(TAU * col / columns)
			var stroke := weight * weight
			var hips := saddle + Vector3(sway * 0.4 * weight, reach_offset + lean * 0.22 + sway * stroke,
					-1.6 + sway * 1.8 * stroke)
			var ground := Vector2(hips.x, hips.y).rotated(angle)
			var hem := Vector2i(frame_size.x / 2, frame_size.y - 2)
			hem += Vector2i(Vector2(ground.x * 2, ground.y * 1.2 - hips.z * 1.6).round())
			var shift := Vector2(sway * weight, lean).rotated(angle)
			shift *= Vector2(2.0, 1.2)
			var height := maxi(2, shirt.get_height() - roundi(shift.y))
			# Opposite phases of the pedal cycle often project onto the same
			# pixels. Reuse only identical hem, height and horizontal shear.
			var key := [hem, height, shift.x]
			var dest := Vector2i(col, heading) * frame_size
			if poses.has(key):
				atlas.blit_rect(poses[key], Rect2i(Vector2i.ZERO, frame_size), dest)
				continue
			var frame := Image.create_empty(frame_size.x, frame_size.y, false, Image.FORMAT_RGBA8)
			poses[key] = frame
			var top := hem - Vector2i(0, height)
			for y in height:
				var displacement := roundi(shift.x * (1.0 - float(y) / height))
				var source_y := roundi(float(y) * (shirt.get_height() - 1) / (height - 1))
				frame.blit_rect(shirt, Rect2i(0, source_y, shirt.get_width(), 1),
					top + Vector2i(displacement - shirt.get_width() / 2, y))
			var neck := top + Vector2i(roundi(shift.x), 0)
			frame.blend_rect(head, Rect2i(Vector2i.ZERO, head.get_size()),
				neck + Vector2i(-head.get_width() / 2, 4 - roundi(22.0 * head.get_height() / 32)))
			atlas.blit_rect(frame, Rect2i(Vector2i.ZERO, frame_size), dest)
	return ImageTexture.create_from_image(atlas)
