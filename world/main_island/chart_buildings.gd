extends SceneTree
## Export one ground-plane rectangle per placed building for the offline chart.


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var game: Node = load(args[0]).instantiate()
	var footprints := []
	collect(game.get_node("Objects"), footprints)
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	output.store_string(JSON.stringify(footprints))
	game.free()
	quit()


func collect(node: Node, footprints: Array) -> void:
	if node.scene_file_path.begins_with("res://buildings/"):
		var bounds := Rect2()
		for child in node.find_children("*", "", true, false):
			if not child.get_parent() is StaticBody2D:
				continue
			var part := Rect2()
			if child is CollisionPolygon2D and not child.polygon.is_empty():
				part = Rect2(child.polygon[0], Vector2.ZERO)
				for point in child.polygon:
					part = part.expand(point)
			elif child is CollisionShape2D and child.shape:
				part = child.shape.get_rect()
			else:
				continue
			part = child.global_transform * part
			bounds = bounds.merge(part) if bounds.has_area() else part
		if bounds.has_area():
			footprints.append([bounds.position.x, bounds.position.y, bounds.end.x, bounds.end.y])
		return
	for child in node.get_children():
		collect(child, footprints)
