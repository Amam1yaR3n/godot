extends SceneTree
## Refresh the six street_day.png source photographs with the project window settings.

const Game := preload("res://world/main_island/island_game.gd")


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := "user://estate_photos_%d.cfg" % OS.get_process_id()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	game.get_node("HUD").hide()
	game.player.hide()
	var lighting := game.get_node("StreetEvening")
	lighting.day_seconds = 0.0
	lighting.apply_hour(12.0)

	for id: String in game.vehicle_registry.Garages.LISTINGS:
		var garage: Node2D = game.get_node("Objects/" + id)
		var roof: Sprite2D = garage.get_node("Roof")
		var chunks := game.get_node("SceneryChunks")
		var door := garage.global_position
		# Keep the player outside the frame and the door trigger, even for the full street view.
		game.player.global_position = door + Vector2(0, 350)
		var roof_top := roof.position.y + roof.get_rect().position.y
		var center := door + Vector2(0, (roof_top + 20.0) * 0.5)
		game.camera.offset = center - game.camera.global_position
		game.camera.reset_smoothing()
		game.camera.force_update_scroll()
		for tick in 600:
			await process_frame
			if tick > 2 and not chunks._settled_areas.is_empty():
				break
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if frame.get_size() != Vector2i(2304, 1280) or chunks._settled_areas.is_empty():
			push_error("Estate photograph needs the full native window and loaded street: " + id)
			quit(1)
			return
		var file := garage.scene_file_path.get_base_dir().path_join("art/street_day.png")
		if frame.save_png(file) != OK:
			push_error("Could not write " + file)
			quit(1)
			return
	game.free()
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	quit()
