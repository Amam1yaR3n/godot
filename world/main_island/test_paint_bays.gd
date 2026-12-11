extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_paint_bays.gd.

const BOAT_TOW := preload("res://vehicles/boat_tow/BoatTow.tscn")
# Positions on each public approach and the direction toward its shutter.
const APPROACHES := [
	[Vector2(-12006, 7968), Vector2.UP, 194],
	[Vector2(-16416, 9380), Vector2.LEFT, 236],
	[Vector2(-812, 3415), Vector2.RIGHT, 246],
	[Vector2(8628, -4971), Vector2.RIGHT, 246],
]

var game
var convoy: VehicleChassis
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = "user://test_bays_%d.cfg" % OS.get_process_id()
	root.add_child(game)
	game.traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)
	current_scene = game
	convoy = BOAT_TOW.instantiate()
	game.get_node("Objects").add_child(convoy)
	game._board_vehicle(convoy, true)
	for approach: Array in APPROACHES:
		await _drive_through(approach[0], approach[1], approach[2])
	game.queue_free()
	await process_frame
	await process_frame
	quit(int(failed))


func _drive_through(road: Vector2, inward: Vector2, distance: float) -> void:
	var gate := road + inward * distance
	convoy.park()
	convoy.global_position = road
	convoy.heading = posmod(roundi(inward.angle() / (PI / 4.0)), 8)
	game.player.global_position = road
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	for i in 40:
		await physics_frame
	var partial := false
	var trailer: CollisionPolygon2D = convoy.get_node("Trailer/Footprint")
	for i in 600:
		game.touch.move_finger = 1
		game.touch.movement = inward
		await physics_frame
		var tail_inside := true
		for vertex in trailer.polygon:
			if (trailer.to_global(vertex) - gate).dot(inward) <= 0:
				tail_inside = false
				break
		if not tail_inside and (convoy.global_position - gate).dot(inward) > 0:
			partial = true
		if game.paint_shop.visible:
			if not partial or not tail_inside:
				_fail("Offer appeared before the entire trailer crossed", gate)
			break
	if not game.paint_shop.visible:
		_fail("Could not park the whole convoy", gate)
	for i in 720:
		game.touch.movement = -inward
		await physics_frame
		if (convoy.global_position - road).dot(inward) < 8:
			break
	if game.paint_shop.visible or (convoy.global_position - road).dot(inward) >= 8:
		_fail("Could not return to the road", gate)
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO


func _fail(message: String, gate: Vector2) -> void:
	failed = true
	push_error("%s at %s" % [message, gate])
