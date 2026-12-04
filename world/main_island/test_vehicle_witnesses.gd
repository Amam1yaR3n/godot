extends SceneTree
## Run with --headless --fixed-fps 60 --script res://world/main_island/test_vehicle_witnesses.gd.

const Game := preload("res://world/main_island/island_game.gd")
const Traffic := preload("res://world/main_island/traffic.gd")
const Wanted := preload("res://world/main_island/wanted.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const Bicycle := preload("res://vehicles/beach_cruiser/BeachCruiser.tscn")

var game: Game
var wanted: Wanted
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func trip_at(offset: Vector2, model: PackedScene) -> Traffic.Trip:
	var point := game.player.position + offset
	var lane := Traffic.Lane.new()
	lane.path.add_point(point - Vector2(200, 0))
	lane.path.add_point(point + Vector2(800, 0))
	lane.length = lane.path.get_baked_length()
	lane.junction = lane.path.get_point_position(1)
	var trip := game.traffic._spawn([lane, 200.0, point], true, false, Rect2(), model)
	trip.responding = false
	trip.cruise = 48
	return trip


func hold_aim(point: Vector2) -> void:
	game._reset_aim_threat()
	for i in 200:
		game._observe_aim(point, 1.0 / 60.0)


func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	game.set_physics_process(false)
	game.traffic.set_physics_process(false)
	wanted = game.get_node("Wanted")
	wanted.set_physics_process(false)
	game.player.position = Vector2(-2400, -2400)
	var bike := trip_at(Vector2(90, 0), Bicycle)
	var car := trip_at(Vector2(0, 105), Sedan)
	var distant := trip_at(Vector2(600, 0), Sedan)
	await physics_frame
	await physics_frame
	var rider: CharacterRig = bike.car.driver_view.rig
	var aim := rider.body.to_global(rider.body.get_rect().get_center())
	hold_aim(aim)
	check(bike.fleeing_for > 0 and wanted.level == 0, "The targeted rider reacts as a victim")
	check(car.wary_for > 0 and car.fleeing_for == 0, "A passing driver slows for a visible drawn weapon")
	check(wanted.pending_crimes.size() == 1, "One threat schedules one alert regardless of nearby drivers")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	check(wanted.level == 1, "The sustained threat triggers a delayed star")
	wanted._clear()
	car.claimed = true
	hold_aim(aim)
	check(wanted.pending_crimes.size() == 1, "The threat still triggers without another driver")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	wanted._clear()
	car.claimed = false

	var wall := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(130, 7)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	wall.add_child(collider)
	wall.position = game.player.position + Vector2(0, 52)
	game.add_child(wall)
	await physics_frame
	await physics_frame
	hold_aim(car.car.position)
	check(car.fleeing_for == 0 and wanted.pending_crimes.is_empty(), "Cover blocks aim and the driver's view of the suspect")
	game.gunshot_fired.emit(game.player.position)
	check(car.startled_for > 0 and distant.fleeing_for == 0 and wanted.pending_crimes.is_empty(), "Nearby drivers hear a shot through cover without identifying the shooter")
	game._equip(game.PISTOL)
	game._try_fire(game.player.position + Vector2.UP * 100)
	check(wanted.pending_crimes.size() == 1, "A discharge triggers a single delayed alert")
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	wall.free()
	wanted._clear()

	car.car.velocity = Vector2.RIGHT * 48
	game.traffic._drive(car, 1.0 / 60.0)
	check(car.car.velocity.length() < 48, "A startled driver brakes")
	for i in 100:
		game.traffic._drive(car, 1.0 / 60.0)
	check(car.road_speed > car.cruise and car.fleeing_for > 0, "The driver moves away along the lane")
	game.crime_committed.emit(2, [], "抢劫车辆")
	var delay := wanted.pending_crimes[0].delay
	var driver: CharacterRig = game.get_node("Pedestrians").disembark_driver(car.car.position, car.car, car.driver_seed, car.driver_look)
	car.claimed = true
	var combat := driver.get_node("Combat") as Game.NpcCombat
	check(wanted.pending_crimes.size() == 1 and wanted.pending_crimes[0].delay == delay,
			"A dismounting driver does not restart the crime delay")
	combat._knock_out(true)
	wanted._advance_crimes(Wanted.MAX_CRIME_DELAY)
	check(wanted.level == 2, "Incapacitating a nearby driver cannot cancel the stars")
	game.queue_free()
	await process_frame
	await process_frame
	# Fixed-FPS simulation can end before the independent audio mixer releases the gunshot.
	OS.delay_msec(300)
	await process_frame
	if not failed:
		print("Occupied vehicles, hearing, line of sight, aiming, escape and automatic alerts passed.")
	quit(int(failed))
