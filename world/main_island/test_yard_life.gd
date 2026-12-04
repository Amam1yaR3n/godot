extends SceneTree
## Sweep the actual parked cars from their residential bays to the street and back.

func _initialize() -> void:
	call_deferred("verify")

func verify() -> void:
	var game = load("res://world/main_island/FullIsland.tscn").instantiate()
	root.add_child(game)
	game.set_physics_process(false)
	game.get_node("Traffic").process_mode = Node.PROCESS_MODE_DISABLED
	game.get_node("Pedestrians").process_mode = Node.PROCESS_MODE_DISABLED
	await physics_frame
	var counts := {}
	var themes := {}
	var start: Vector2 = game.player.global_position
	var cars := 0
	var failed := false
	for block in game.get_node("Objects/StreetScenery").get_children():
		for item in block.get_children():
			if not item.has_meta("yard_activity"):
				continue
			themes[item.get_meta("yard_activity")] = true
			counts[item.scene_file_path] = counts.get(item.scene_file_path,0) + 1
			if not item.has_meta("road_point"):
				continue
			var car := item as CharacterBody2D
			var bay := car.global_position
			var street: Vector2 = item.get_meta("road_point")
			var exit: Vector2 = car.exit_position(game.player,game._map_bounds)
			if exit == Vector2.INF or not car.can_board(exit):
				printerr("Inaccessible car door at ",bay)
				failed = true
			if exit.is_finite():
				game.player.global_position = exit
				if not game._toggle_vehicle() or game.car!=car or not game._driving:
					printerr("Unable to board assigned car at ",bay)
					failed = true
				if game._driving:
					game._toggle_vehicle()
				if game._driving or not game.player.visible:
					printerr("Unable to leave car at ",bay)
					failed = true
				game.player.global_position = start
			var hit := car.move_and_collide(street-bay)
			if not hit:
				hit = car.move_and_collide(bay-car.global_position)
			if hit:
				printerr("Blocked residential drive ",bay," to ",street," by ",hit.get_collider().get_path())
				failed = true
			car.global_position = bay
			cars += 1
	var folder := "res://street_props/yard_life/"
	for file in DirAccess.get_files_at(folder):
		if file == "ChildTricycle.tscn":
			if counts.has(folder+file):
				printerr("Decorative tricycle found in a residential yard")
				failed = true
		elif file.ends_with(".tscn") and not counts.has(folder+file):
			printerr("Asset missing from residential yards: ",file)
			failed = true
	if cars==0 or themes.size()!=7:
		failed = true
	print("Residential furnishings: ",counts.size()," assets in ",themes.size()," activities, ",cars," car bays tested in both directions")
	game.free()
	quit(int(failed))
