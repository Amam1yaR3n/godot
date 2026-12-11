extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Sedan := preload("res://vehicles/compact_sedan/CompactSedan.tscn")
const Convoy := preload("res://vehicles/optimus_prime/OptimusConvoy.tscn")
const Upgrade := VehicleChassis.Upgrade
var door_position := Vector2(-8432, 10815)
var approach_distance := 118.0
var game: Game
var failed := false
var save_path := "user://test_customs_%d.cfg" % OS.get_process_id()


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func start_game() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	game.traffic.set_physics_process(false)
	game.get_node("Pedestrians").set_physics_process(false)


func frames(count: int) -> void:
	for i in count:
		await physics_frame


# World-space extent of every solid part along the driveway.
func vehicle_depth(car: VehicleChassis) -> Vector2:
	var extent := Vector2(INF, -INF)
	for path in ["Footprint", "Trailer/Footprint", "Trailer/Tongue"]:
		var footprint := car.get_node_or_null(path) as CollisionPolygon2D
		if footprint:
			for corner in footprint.polygon:
				var y := footprint.to_global(corner).y
				extent.x = minf(extent.x, y)
				extent.y = maxf(extent.y, y)
	return extent


func arrive(model: PackedScene) -> VehicleChassis:
	var car: VehicleChassis = model.instantiate()
	car.position = door_position + Vector2.DOWN * approach_distance
	car.heading = 6
	game.get_node("Objects").add_child(car)
	game._board_vehicle(car, true)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	await frames(40)
	check(not game.customs_shop.visible, "No offer on the road")
	for i in 420:
		game.touch.move_finger = 0
		game.touch.movement = Vector2.UP
		await physics_frame
		if vehicle_depth(car).x < door_position.y - 2:
			break
	game.touch.movement = Vector2.ZERO
	car.park()
	await frames(12)
	var extent := vehicle_depth(car)
	if extent.x >= door_position.y:
		var hit := car.move_and_collide(Vector2.UP * 10, true)
		print("Entry blocked at ", car.global_position, " by ", hit.get_collider().get_path() if hit else "no forward contact", " driving=",game._driving)
	check(extent.x < door_position.y and extent.y > door_position.y, "Stop across threshold: " + model.resource_path)
	check(not game.customs_shop.visible, "No offer until tail is inside")
	for i in 620:
		game.touch.move_finger = 0
		game.touch.movement = Vector2.UP
		await physics_frame
		if vehicle_depth(car).y < door_position.y - 8:
			break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	await frames(90)
	check(vehicle_depth(car).y < door_position.y, "Entire vehicle must cross shutter: " + model.resource_path)
	check(game.customs_shop.visible == not car.condition.invulnerable, "Offer upgrades only to eligible vehicles: " + model.resource_path)
	return car


func depart(car: VehicleChassis) -> void:
	for i in 820:
		game.touch.move_finger = 0
		game.touch.movement = Vector2.DOWN
		await physics_frame
		if vehicle_depth(car).x > door_position.y + 92:
			break
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	await frames(80)
	check(vehicle_depth(car).x > door_position.y + 92, "Entire vehicle clears driveway: %s, closest corner %.1f from shutter" % [car.scene_file_path, vehicle_depth(car).x - door_position.y])
	check(not game.customs_shop.visible, "No offer after leaving")
	var bays := get_nodes_in_group(&"customs_bays").filter(func(b): return b.global_position == door_position)
	check(bays.size() == 1 and not bays[0].opened, "Shutter closes once the driveway is clear")


func capture(filename: String) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.get_size() == Vector2i(2304, 1280), "Actual game window resolution")
		check(image.save_png("res://buildings/apex_customs/art/" + filename) == OK, "Save workshop frame")


func tap(button: Button) -> void:
	var event := InputEventScreenTouch.new()
	event.index = 2
	event.position = button.get_global_rect().get_center()
	event.pressed = true
	check(game.customs_shop.handle_touch(event), "Touch starts on part")
	event.pressed = false
	check(game.customs_shop.handle_touch(event), "Install on release")


func run() -> void:
	start_game()
	game.arsenal.wallet.balance = 500
	var car := await arrive(Sedan)
	var shop = game.customs_shop
	var wallet := game.arsenal.wallet
	var speed := car.drive_speed
	var accel := car.acceleration
	var brake := car.reversal_deceleration
	var turn := car.turn_speed
	game.vehicle_registry.release(game.get_node("Objects/StarterCar"))
	check(game.vehicle_registry.register(car), "Register a test sedan")
	var starting_balance := wallet.balance
	tap(shop.buttons[0])
	check(wallet.balance == starting_balance and car.upgrade_levels == Vector4i.ZERO, "Reject unaffordable first level")
	wallet.collect(20000)
	await frames(10)
	var expected := wallet.balance
	var stock_health := car.condition.max_health
	car.condition.take_damage(12)
	for index: int in [3, 0, 0, 0, 1, 2, 1, 1, 2, 2, 3, 3]:
		var level := car.upgrade_levels[index] + 1
		var price: int = [900, 540, 540, 720][index] * level
		var previous_value := car.modified_value()
		check(shop.buttons[index].accessibility_name.ends_with("$%d" % price), "Show the next level's price")
		tap(shop.buttons[index])
		check(shop.buttons[index].text.contains("已装%d级" % level), "Receipt identifies the committed level")
		expected -= price
		check(car.modified_value() == previous_value + price, "Each purchased level raises resale valuation")
		check(wallet.balance == expected and car.upgrade_levels[index] == level, "Charge once per level")
		match index:
			Upgrade.ARMOR:
				check(car.condition.max_health == roundi(stock_health * (1.0 + 0.25 * level)), "Armor scales from stock HP")
				check(car.condition.max_health - car.condition.health == 12, "Installing armor preserves existing damage")
			Upgrade.POWER:
				check(is_equal_approx(car.drive_speed, speed * (1.0 + 0.05 * level)) and is_equal_approx(car.acceleration, accel * (1.0 + 0.15 * level)), "Power scales with level")
			Upgrade.BRAKES:
				check(is_equal_approx(car.reversal_deceleration, brake * (1.0 + 0.20 * level)), "Braking scales with level")
			Upgrade.STEERING:
				check(is_equal_approx(car.turn_speed, turn * (1.0 + 0.20 * level)), "Steering scales with level")
		if car.upgrade_levels == Vector4i(3, 1, 0, 1):
			await capture("performance_in_game.png")
		if level == 3:
			check(shop.buttons[index].disabled and shop.buttons[index].accessibility_name.ends_with("已满级"), "Show max level")
			tap(shop.buttons[index])
			check(wallet.balance == expected, "No charge for a maxed part")
	car.condition.take_damage(ceili(car.condition.max_health * 0.55))
	check(is_equal_approx(car.drive_speed, speed * 1.15 * 0.65), "Damage applies to upgraded performance")
	car.condition.repair()
	check(is_equal_approx(car.drive_speed, speed * 1.15), "Repair restores tuned speed")
	check(car.condition.health == car.condition.max_health, "Repair restores full armored HP")
	await depart(car)
	car.condition.take_damage(8)
	var armored_health := car.condition.health
	game._leave_vehicle(door_position + Vector2(60, 24))
	check(not shop.visible, "Hide offer on foot")
	car.global_position += Vector2.LEFT * 450
	check(game.vehicle_registry.save(), "Save sedan parked clear of the driveway")
	game.free()
	start_game()
	var saved := get_first_node_in_group(&"personal_vehicles") as VehicleChassis
	check(saved != null and saved.upgrade_levels == Vector4i(3, 3, 3, 3) and is_equal_approx(saved.drive_speed, speed * 1.15), "Restore installed parts and tuned performance")
	check(saved.condition.max_health == roundi(stock_health * 1.75) and saved.condition.health == armored_health, "Restore armor before saved HP")
	var special := await arrive(Convoy)
	check(not game.customs_shop.visible, "No performance upgrades offered for a special convoy")
	game.arsenal.wallet.collect(2000)
	var special_balance := game.arsenal.wallet.balance
	for button in game.customs_shop.buttons:
		button.pressed.emit()
	check(special.upgrade_levels == Vector4i.ZERO and game.arsenal.wallet.balance == special_balance, "Block every special-vehicle purchase")
	await capture("convoy_in_game.png")
	await depart(special)
	game.free()
	var legacy := ConfigFile.new()
	check(legacy.load(save_path) == OK, "Read test save")
	var records: Array = legacy.get_value("garage", "vehicles")
	records[0]["upgrade_levels"] = Vector3i(2, 1, 3)
	records[0]["health"] = stock_health - 4
	legacy.set_value("garage", "vehicles", records)
	check(legacy.save(save_path) == OK, "Write previous three-part save")
	start_game()
	saved = get_first_node_in_group(&"personal_vehicles") as VehicleChassis
	check(saved.upgrade_levels == Vector4i(2, 1, 3, 0) and saved.condition.health == stock_health - 4, "Import previous three-part levels and HP")
	game.free()
	records[0].erase("upgrade_levels")
	records[0]["performance_parts"] = 5
	legacy.set_value("garage", "vehicles", records)
	check(legacy.save(save_path) == OK, "Write legacy save fixture")
	start_game()
	saved = get_first_node_in_group(&"personal_vehicles") as VehicleChassis
	check(saved != null and saved.upgrade_levels == Vector4i(1, 0, 1, 0), "Restore only purchased legacy parts at level one")
	game.free()
	DirAccess.remove_absolute(save_path)
	if not failed:
		print("Apex Customs transactions and performance passed")
	quit(int(failed))
