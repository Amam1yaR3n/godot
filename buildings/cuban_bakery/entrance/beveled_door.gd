extends StorefrontDoor

# The angled wall is drawn in strips, each sorted at its own ground contact.
# Attach the matching columns of the moving leaf to those same wall sections.
var strips: Array[Sprite2D] = []

func _ready() -> void:
	super()
	var bounds := Rect2i(leaf.get_rect())
	bounds.position += Vector2i(position)
	for child in get_parent().get_children():
		var wall := child as Sprite2D
		if not wall or not wall.name.begins_with("Facade"):
			continue
		var wall_left := roundi(wall.position.x + wall.get_rect().position.x)
		var left := maxi(wall_left, bounds.position.x)
		var right := mini(wall_left + roundi(wall.get_rect().size.x), bounds.end.x)
		if left >= right:
			continue
		var strip := Sprite2D.new()
		strip.texture = leaf.texture
		strip.material = leaf.material
		strip.centered = false
		strip.region_enabled = true
		strip.position = Vector2(left, bounds.position.y) - wall.position
		strip.region_rect = Rect2(left - bounds.position.x, 0, right - left, bounds.size.y)
		wall.add_child(strip)
		strips.append(strip)
	if strips.is_empty():
		return
	leaf.self_modulate.a = 0
	leaf.frame_changed.connect(_update_frame)
	leaf.visibility_changed.connect(_update_visibility)
	_update_frame()
	_update_visibility()

func _update_frame() -> void:
	var width := roundi(leaf.get_rect().size.x)
	for strip in strips:
		var region := strip.region_rect
		region.position.x = int(region.position.x) % width + leaf.frame * width
		strip.region_rect = region

func _update_visibility() -> void:
	for strip in strips:
		strip.visible = leaf.is_visible_in_tree()
