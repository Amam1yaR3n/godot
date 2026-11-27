extends SceneTree
## Export the actual ground footprints in the shopping districts after fitting the streets.

func _initialize() -> void:
	call_deferred("survey")


func survey() -> void:
	var args := OS.get_cmdline_user_args()
	var bounds: Array = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var game = load("res://world/main_island/FullIsland.tscn").instantiate()
	game.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(game)
	var footprints := []
	for body: Node in game.get_node("Objects").find_children("*", "PhysicsBody2D", true, false):
		if body == game.player or (body.collision_layer & (1 | 2)) == 0:
			continue
		for owner_id in body.get_shape_owners():
			if body.is_shape_owner_disabled(owner_id):
				continue
			var transform: Transform2D = body.global_transform * body.shape_owner_get_transform(owner_id)
			for i in body.shape_owner_get_shape_count(owner_id):
				var shape: Shape2D = body.shape_owner_get_shape(owner_id, i)
				var rect := transform * shape.get_rect()
				if not bounds.any(func(b): return rect.intersects(Rect2(b[0], b[1], b[2], b[3]))):
					continue
				var points := PackedVector2Array()
				if shape is ConvexPolygonShape2D:
					points = shape.points
				elif shape is CircleShape2D:
					for j in 16:
						points.append(Vector2.RIGHT.rotated(j*TAU/16) * shape.radius)
				else:
					var box := shape.get_rect()
					points = [box.position, Vector2(box.end.x, box.position.y),
						box.end, Vector2(box.position.x, box.end.y)]
				var ring := []
				for point in transform * points:
					ring.append([point.x, point.y])
				footprints.append(ring)
	FileAccess.open(args[1], FileAccess.WRITE).store_string(JSON.stringify(footprints))
	quit()
