extends RefCounted

# Cache just the alpha masks of recently encountered atlases. Facing changes and
# animated tiles can then reuse their source pixels without a GPU readback.
const BakedFrames := preload("res://characters/occlusion_mask_frames.gd")
const PAINTED_ROLLING := preload("res://vehicles/painted_rolling.gdshader")
const CACHE_LIMIT := 24
const RECESSED_LEAF := preload("res://buildings/doors/recessed_leaf.gdshader")
const ROLLING_TILES := preload("res://vehicles/rolling_tiles.gdshader")
const SOLID_ALPHA := 254.5 / 255.0
var solid_masks: Dictionary[Resource, Image] = {}
var pose_masks: Dictionary[Resource, Image] = {}
var painted: Image
var silhouette: Image
var ink_bounds: Rect2i
var origin: Vector2
var hit := false
var erasing := false


func begin(bounds: Rect2i) -> void:
	origin = Vector2(bounds.position)
	if not painted or painted.get_size() != bounds.size:
		painted = Image.create_empty(bounds.size.x, bounds.size.y, false, Image.FORMAT_RGBA8)
		silhouette = Image.create_empty(bounds.size.x, bounds.size.y, false, Image.FORMAT_RGBA8)
	else:
		silhouette.fill(Color.TRANSPARENT)
	ink_bounds = Rect2i(Vector2i.ZERO, bounds.size)
	erasing = false


func finish_pose() -> void:
	painted.blit_rect(silhouette, ink_bounds, Vector2i.ZERO)
	ink_bounds = silhouette.get_used_rect()
	erasing = true


func _span(rect: Rect2i) -> void:
	if not rect.has_area():
		return
	if erasing:
		if not hit:
			hit = silhouette.get_region(rect).get_used_rect().has_area()
		painted.fill_rect(rect, Color.TRANSPARENT)
	else:
		silhouette.fill_rect(rect, Color.WHITE)


func _raster_bounds(rect: Rect2) -> Rect2i:
	# Sample the same pixel centers as nearest-neighbor canvas rendering.
	var first := Vector2i((rect.position - origin - Vector2(0.5, 0.5)).ceil())
	var end := Vector2i((rect.end - origin - Vector2(0.5, 0.5)).ceil())
	return Rect2i(first, end - first).intersection(ink_bounds)


func _alpha(texture: Texture2D, lining: ShaderMaterial, solid: bool) -> Image:
	var masks := solid_masks if solid else pose_masks
	var key: Resource = lining if lining else texture
	if masks.has(key):
		return masks[key]
	var image := BakedFrames.street_mask(texture) if solid else null
	if not image:
		var bitmap := BitMap.new()
		bitmap.create_from_image_alpha(texture.get_image(), SOLID_ALPHA if solid else 0.01)
		image = bitmap.convert_to_image()
	if lining:
		# Storefronts clip sliding leaves to an aperture, including when the leaf
		# is split across several independently sorted facade strips.
		var clip: Vector4i = lining.get_shader_parameter("bounds")
		var opening := Rect2i(clip.x, clip.y, clip.z - clip.x, clip.w - clip.y)
		var shape: Texture2D = lining.get_shader_parameter("opening_shape")
		var stencil := shape.get_image() if shape else null
		var cut := Image.create_empty(image.get_width(), image.get_height(), false, image.get_format())
		var frame_size := Vector2i(image.get_width() / 7, image.get_height())
		for frame in 7:
			var offset := Vector2i(frame * frame_size.x, 0)
			if stencil:
				cut.blit_rect_mask(image.get_region(Rect2i(offset, frame_size)), stencil, opening, offset + opening.position)
			else:
				cut.blit_rect(image, Rect2i(offset + opening.position, opening.size), offset + opening.position)
		image = cut
	if masks.size() >= CACHE_LIMIT:
		masks.erase(masks.keys()[0])
	masks[key] = image
	return image


func _sprite_source(art: Sprite2D) -> Rect2:
	var source := art.region_rect if art.region_enabled else Rect2(Vector2.ZERO, art.texture.get_size())
	var cell := source.size / Vector2(art.hframes, art.vframes)
	source = Rect2(source.position + Vector2(art.frame_coords) * cell, cell)
	var lining := art.material as ShaderMaterial
	if lining and lining.shader in [ROLLING_TILES, PAINTED_ROLLING]:
		# The base strip carries the exact silhouette for every wheel phase.
		source.position.x = 0
	return source


# Conservative test for a transparent opening inside a large facade or lamp
# rectangle. Keep the full raster test for rotated art and texel boundaries.
func _may_cover(sprite: Sprite2D, project: Transform2D, center: Vector2) -> bool:
	if not sprite or not sprite.texture or sprite.flip_h or sprite.flip_v:
		return true
	var pose := project * sprite.global_transform
	if pose.x.y != 0 or pose.y.x != 0 or pose.x.x <= 0 or pose.y.y <= 0:
		return true
	var source := _sprite_source(sprite)
	var dest := sprite.get_rect()
	if not source.has_area() or not dest.has_area():
		return true
	var uv := (pose.affine_inverse() * center - dest.position) / dest.size * source.size
	if absf(uv.x - roundf(uv.x)) < 0.01 or absf(uv.y - roundf(uv.y)) < 0.01:
		return true
	var frame := BakedFrames.get_frame(sprite.texture, source, true)
	var mask: Image
	if frame:
		mask = frame.image
		uv -= frame.offset
	else:
		mask = _alpha(sprite.texture, null, true)
		uv += source.position
	var pixel := Vector2i(uv.floor())
	return mask and Rect2i(Vector2i.ZERO, mask.get_size()).has_point(pixel) and mask.get_pixelv(pixel).r > 0.5


# One uncovered opaque output pixel proves that the subject is still visible.
func has_exposed_pixel(art: Sprite2D, project: Transform2D, covers: Array[Rect2], sprites: Array[Sprite2D]) -> bool:
	var source := _sprite_source(art)
	var frame := BakedFrames.get_frame(art.texture, source, false)
	if not frame or not frame.image:
		return false
	var dest := art.get_rect()
	var size := dest.size / source.size
	var start := dest.position
	if art.flip_h:
		size.x = -size.x
		start.x = dest.end.x
	if art.flip_v:
		size.y = -size.y
		start.y = dest.end.y
	var to_screen := project * art.global_transform * Transform2D(Vector2(size.x, 0), Vector2(0, size.y), start + frame.offset * size)
	if is_zero_approx(to_screen.determinant()):
		return false
	var inv := to_screen.affine_inverse()
	var extent := Vector2(frame.image.get_size())
	for uv: Vector2 in [Vector2(0.15, 0.5), Vector2(0.85, 0.5), Vector2(0.5, 0.22), Vector2(0.5, 0.78), Vector2(0.5, 0.5)]:
		var center := (to_screen * (uv * extent)).floor() + Vector2(0.5, 0.5)
		var sample := Vector2i((inv * center).floor())
		if not Rect2i(Vector2i.ZERO, frame.image.get_size()).has_point(sample) or frame.image.get_pixelv(sample).r <= 0.5:
			continue
		var covered := false
		for i in covers.size():
			if covers[i].has_point(center) and _may_cover(sprites[i], project, center):
				covered = true
				break
		if not covered:
			return true
	return false


func sprite(art: Sprite2D, transform: Transform2D) -> void:
	if not art.texture:
		return
	var source := _sprite_source(art)
	var lining := art.material as ShaderMaterial
	if lining and lining.shader != RECESSED_LEAF:
		lining = null
	texture_rect(art.texture, source, art.get_rect(), transform, art.flip_h, art.flip_v, lining)


func texture_rect(texture: Texture2D, source: Rect2, dest: Rect2, transform: Transform2D,
		flip_h := false, flip_v := false, lining: ShaderMaterial = null) -> void:
	var clip := _raster_bounds(transform * dest)
	if not clip.has_area() or not source.has_area():
		return
	var size := dest.size / source.size
	var start := dest.position
	if flip_h:
		size.x = -size.x
		start.x = dest.end.x
	if flip_v:
		size.y = -size.y
		start.y = dest.end.y
	var tex_to_screen := transform * Transform2D(Vector2(size.x, 0), Vector2(0, size.y), start - source.position * size)
	var alpha: Image
	var frame := BakedFrames.get_frame(texture, source, erasing) if not lining else null
	if frame:
		alpha = frame.image
		if not alpha:
			return
		tex_to_screen = tex_to_screen.translated_local(source.position + frame.offset)
		source = Rect2(Vector2.ZERO, alpha.get_size())
		clip = clip.intersection(_raster_bounds(tex_to_screen * source))
		if not clip.has_area():
			return
	else:
		alpha = _alpha(texture, lining, erasing)
	var inverse := tex_to_screen.affine_inverse()
	# A whole rectangular wall, roof or sign is the common full-cover case.
	var sample_bounds := inverse * Rect2(origin + Vector2(clip.position) + Vector2(0.5, 0.5), Vector2(clip.size - Vector2i.ONE))
	var texels := Rect2i(Vector2i(sample_bounds.position.floor()), Vector2i(sample_bounds.end.floor()) - Vector2i(sample_bounds.position.floor()) + Vector2i.ONE)
	var texture_rect := Rect2i(Vector2i.ZERO, alpha.get_size())
	if texture_rect.encloses(texels) and is_zero_approx(tex_to_screen.x.y) and is_zero_approx(tex_to_screen.y.x):
		var region := alpha.get_region(texels).get_data()
		if not region.has(255):
			return
		if not region.has(0):
			_span(clip)
			return
		# Emit one rectangle per solid run, at its projected pixel boundaries.
		var row_start := 0
		for y in range(texels.position.y, texels.end.y):
			var row := region.slice(row_start, row_start + texels.size.x)
			row_start += texels.size.x
			var x := row.find(255)
			while x >= 0:
				var end := row.find(0, x)
				if end < 0:
					end = row.size()
				var run := Rect2(texels.position.x + x, y, end - x, 1)
				_span(_raster_bounds(tex_to_screen * run).intersection(clip))
				x = row.find(255, end) if end < row.size() else -1
		return
	# Rotating props and overhanging/flipped atlas regions keep their real silhouette.
	for y in range(clip.position.y, clip.end.y):
		var local := inverse * (origin + Vector2(clip.position.x + 0.5, y + 0.5))
		var run := -1
		for x in range(clip.position.x, clip.end.x):
			var at := Vector2i(local.floor())
			var ink := source.has_point(local) and texture_rect.has_point(at) and alpha.get_pixelv(at).r > 0.5
			if ink and run < 0:
				run = x
			elif not ink and run >= 0:
				_span(Rect2i(run, y, x - run, 1))
				run = -1
			local += inverse.x
		if run >= 0:
			_span(Rect2i(run, y, clip.end.x - run, 1))


func polygon(points: PackedVector2Array) -> void:
	if points.size() < 3:
		return
	var bounds := Rect2(points[0], Vector2.ZERO)
	for p in points:
		bounds = bounds.expand(p)
	var clip := _raster_bounds(bounds)
	for y in range(clip.position.y, clip.end.y):
		var scan := origin.y + y + 0.5
		var crossings := PackedFloat32Array()
		var a := points[-1]
		for b in points:
			if (a.y <= scan and scan < b.y) or (b.y <= scan and scan < a.y):
				crossings.append(lerpf(a.x, b.x, (scan - a.y) / (b.y - a.y)))
			a = b
		crossings.sort()
		for i in range(0, crossings.size() - 1, 2):
			_span(_raster_bounds(Rect2(crossings[i], origin.y + y, crossings[i + 1] - crossings[i], 1)))
