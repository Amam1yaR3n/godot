extends SceneTree
## Offline input to build_neighborhoods.py. Include attached props and rotated colliders.


func _initialize() -> void:
	var catalog := {}
	for family in DirAccess.get_directories_at("res://buildings"):
		var directory := "res://buildings/" + family + "/"
		for file in DirAccess.get_files_at(directory):
			if not (file.ends_with("Front.tscn") or file.ends_with("Back.tscn")
					or file.ends_with("Side.tscn") or file.ends_with("West.tscn")):
				continue
			var scene: Node2D = load(directory + file).instantiate()
			var occupants := scene.find_children("*", "CharacterBody2D", true, false)
			var floor_box := Rect2()
			var visual_box := Rect2()
			for node in scene.find_children("*", "", true, false):
				if occupants.any(func(actor): return actor == node or actor.is_ancestor_of(node)):
					continue
				# A door sensor can extend across the sidewalk without occupying the lot.
				if node.get_parent() is Area2D and (node is CollisionShape2D or node is CollisionPolygon2D):
					continue
				var bounds := Rect2()
				var floor_piece := true
				if node is CollisionPolygon2D and not node.polygon.is_empty():
					bounds = Rect2(node.polygon[0], Vector2.ZERO)
					for point in node.polygon:
						bounds = bounds.expand(point)
				elif node is CollisionShape2D and node.shape:
					bounds = node.shape.get_rect()
				elif node is Sprite2D and node.texture:
					bounds = node.get_rect()
					var item := node as CanvasItem
					var layer := 0
					while item != scene and item:
						layer += item.z_index
						item = item.get_parent() as CanvasItem
					floor_piece = layer < 0
				else:
					continue
				bounds = node.global_transform * bounds
				visual_box = visual_box.merge(bounds)
				if floor_piece:
					floor_box = floor_box.merge(bounds)
			catalog[directory + file] = [floori(visual_box.position.x), floori(floor_box.position.y),
					ceili(visual_box.end.x), ceili(maxf(floor_box.end.y, visual_box.end.y)), floori(visual_box.position.y)]
			scene.free()
	var output := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	output.store_string(JSON.stringify(catalog))
	quit()
