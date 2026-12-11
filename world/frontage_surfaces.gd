extends RefCounted

const FRONTAGE := preload("res://world/frontage_light.gdshader")
const STREET_MASK := 5
const REACH := 48.0

# Repeated buildings share both their column profiles and their paint variants.
var profiles := {}
var flat_profiles: Dictionary[Vector2, ShaderMaterial] = {}
var paints := {}


func install(building: Node2D, surface: Sprite2D, feet: Array[LightOccluder2D]) -> void:
	var id := String(building.scene_file_path) + ":" + String(building.get_path_to(surface))
	if not profiles.has(id):
		profiles[id] = _profile(surface, feet)
	var material: ShaderMaterial = profiles[id]
	var paint: ShaderMaterial = building.get_meta(&"facade_paint") if building.has_meta(&"facade_paint") else null
	if paint:
		var key := "%d:%d" % [material.get_instance_id(), paint.get_instance_id()]
		if not paints.has(key):
			var tinted := material.duplicate() as ShaderMaterial
			for ink in ["base", "accent", "new_base", "new_accent"]:
				tinted.set_shader_parameter(ink, paint.get_shader_parameter(ink))
			tinted.set_shader_parameter("repainted", true)
			paints[key] = tinted
		material = paints[key]
	surface.material = material
	surface.light_mask = STREET_MASK


func _profile(sprite: Sprite2D, feet: Array[LightOccluder2D]) -> ShaderMaterial:
	var rect := sprite.get_rect()
	# The sprite origin is the authored sorting depth, including narrow facade slices.
	# Prefer its named solid. Older buildings split the art and collision differently.
	var outline := PackedVector2Array()
	var nearest := INF
	for foot in feet:
		var points: PackedVector2Array = (sprite.global_transform.affine_inverse() * foot.global_transform) * foot.occluder.polygon
		if points.size() < 3:
			continue
		var bounds := Rect2(points[0], Vector2.ZERO)
		for point in points:
			bounds = bounds.expand(point)
		var gap := maxf(rect.position.x, bounds.position.x) - minf(rect.end.x, bounds.end.x)
		if gap > 1:
			continue
		var error := absf(bounds.end.y) + maxf(gap, 0.)
		if foot.get_parent().name == sprite.name:
			outline = points
			break
		if error < nearest and error <= 28.0:
			nearest = error
			outline = points
	if outline.is_empty():
		return _flat_profile(Vector2(0.0, REACH))
	var columns := maxi(1, ceili(rect.size.x))
	var profile := Image.create_empty(columns, 1, false, Image.FORMAT_RGF)
	var first := Vector2.ZERO
	var varies := false
	for x in columns:
		var at := rect.position.x + x + .5
		var near_y := -INF
		var far_y := INF
		var a := outline[-1]
		for b in outline:
			if (a.x <= at and at < b.x) or (b.x <= at and at < a.x):
				var y := lerpf(a.y, b.y, (at-a.x)/(b.x-a.x))
				near_y = maxf(near_y, y)
				far_y = minf(far_y, y)
			a = b
		var edge := Vector2(0., REACH)
		if is_finite(near_y):
			edge = Vector2(near_y, clampf(far_y - rect.position.y, 3.0, REACH))
		if x == 0:
			first = edge
		elif not first.is_equal_approx(edge):
			varies = true
		profile.set_pixel(x, 0, Color(edge.x, edge.y, 0., 1.))
	if not varies:
		return _flat_profile(first)
	var material := ShaderMaterial.new()
	material.shader = FRONTAGE
	material.set_shader_parameter("shaped", true)
	material.set_shader_parameter("left_x", rect.position.x)
	material.set_shader_parameter("footprint", ImageTexture.create_from_image(profile))
	return material


# Identical flat fronts share a material even when they belong to different
# buildings. Their local vertices still supply the original lighting height.
func _flat_profile(edge: Vector2) -> ShaderMaterial:
	if not flat_profiles.has(edge):
		var material := ShaderMaterial.new()
		material.shader = FRONTAGE
		material.set_shader_parameter("front_y", edge.x)
		material.set_shader_parameter("lit_height", edge.y)
		flat_profiles[edge] = material
	return flat_profiles[edge]
