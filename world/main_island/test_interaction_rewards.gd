extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")
var save_path := "user://interaction_rewards_%d.cfg" % OS.get_process_id()
var failed := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, detail: String) -> void:
	if not ok:
		failed = true
		push_error(detail)


func open_game() -> Game:
	var game: Game = load("res://world/IslandGame.tscn").instantiate()
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	return game


func only_current(registry: Registry, expected: VehicleChassis) -> bool:
	var outside := registry.registered_vehicles().filter(func(car): return car.stored_garage.is_empty())
	return outside == [expected] and registry._locations == PackedVector2Array([expected.global_position])


func run() -> void:
	var game := open_game()
	for i in 12:
		await physics_frame
	var registry := game.vehicle_registry
	var starter := game.get_node("Objects/StarterCar") as VehicleChassis
	game._board_vehicle(starter, true)
	var street := starter.global_position
	var panel = game.get_node("HUD/Settings").interaction
	game.get_node("HUD/Settings").gift.pressed.emit()
	for i in 3:
		await process_frame
	check(paused and panel.is_visible_in_tree(), "Gift opens the interaction panel")
	check(root.get_visible_rect().encloses(game.get_node("HUD/Settings/Center/Card").get_global_rect()), "Full panel fits the game viewport")
	for button: Button in [panel.bmw, panel.gatling, panel.sign_in]:
		check(root.get_visible_rect().encloses(button.get_global_rect()) and not button.disabled, "Reward button visible and available")
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.get_size() == Vector2i(2304, 1280), "Native game render dimensions")
		frame.save_png("res://ui/interaction/art/interaction_in_game.png")
	var wallet := registry.wallet
	var initial := wallet.balance
	var cars := registry.registered_vehicles().size()
	var previous_capacity := registry.capacity()
	var previous_price := registry.next_garage_price()
	var garage_id := Registry.Garages.CSL
	var index: int = game.minimap._garage_indices[garage_id]
	check(not registry.can_enter(garage_id) and not registry.buy_garage(garage_id), "Reward garage locked and cannot be purchased")
	check(not game.get_node("PlayerPhone").apps.estate.LISTINGS.has(garage_id), "Reward garage absent from property market")
	var configured_skip := Registry.skip_interaction_verification()
	ProjectSettings.set_setting(Registry.SKIP_INTERACTION_VERIFICATION, false)
	panel._refresh()
	check(panel.bmw.text == "点赞领取" and panel.gatling.text == "投币并收藏领取" and panel.sign_in.text == "关注并签到", "Verified-mode button labels")
	if not OS.has_feature("web"):
		for button: Button in [panel.bmw, panel.gatling, panel.sign_in]:
			button.pressed.emit()
		check(registry.rewards.is_empty() and wallet.balance == initial, "Formal mode requires platform verification")
	check(not registry.rewards.has("check_in_day") and registry.claim_check_in(false) == "请先关注作者" and wallet.balance == initial, "Follow required before first sign-in")
	check(Registry.check_in_day(57599) == 0 and Registry.check_in_day(57600) == 1, "Day changes at UTC+8 midnight")
	ProjectSettings.set_setting(Registry.SKIP_INTERACTION_VERIFICATION, true)
	panel._refresh()
	check(panel.bmw.text == "领取" and panel.gatling.text == "领取" and panel.sign_in.text == "签到领取", "Direct claim button labels")
	panel.bmw.pressed.emit()
	registry.claim_reward_bmw()
	check(registry.registered_vehicles().size() == cars + 1 and registry.rewards.has("bmw"), "Exactly one car in addition to starter")
	var bmw := registry.registered_vehicles().back() as VehicleChassis
	check(bmw.has_meta(&"reward_bmw") and only_current(registry, bmw), "Claim leaves only the BMW active on the map")
	check(registry.parked.get(garage_id) == starter and Registry.Garages.bay_at(starter.global_position) == garage_id,
			"The previous vehicle occupies the newly awarded garage")
	check(not game._driving and game.player.global_position.distance_to(street) < 128,
			"Claiming while driving leaves the player at the original street")
	check(registry.deeds.count(garage_id) == 1 and registry.can_enter(garage_id), "BMW grants a single garage deed")
	check(registry.capacity() == previous_capacity + 1 and registry.next_garage_price() == previous_price, "CSL adds one garage bay at the existing market price")
	check(wallet.balance == initial and game.minimap.markers.overview_badges.has(game.minimap.places.locations[index]), "Free garage is marked as owned")
	panel.gatling.pressed.emit()
	game.arsenal.loaded[game.GATLING] -= 23
	registry.claim_reward_gatling()
	var rounds: int = game.arsenal.loaded[game.GATLING]
	check(rounds == game.arsenal.GATLING_CAPACITY - 23, "Repeated gun claim preserves remaining ammunition")
	panel.sign_in.pressed.emit()
	check(not registry.check_in_unlocked(), "Test sign-in does not certify a follow")
	registry.claim_check_in(false)
	check(wallet.balance == initial + 10000, "Only one daily payout")
	panel._refresh()
	check(panel.bmw.disabled and panel.gatling.disabled and panel.sign_in.disabled, "Claimed buttons disabled")
	game.free()
	# Old claims left the starter and BMW outside, even in saves predating the CSL deed.
	var legacy := ConfigFile.new()
	check(legacy.load(save_path) == OK, "Read isolated legacy fixture")
	legacy.set_value("estate", "deeds", [])
	var records: Array = legacy.get_value("garage", "vehicles")
	for record: Dictionary in records:
		if record.property == garage_id:
			record.property = ""
			record.position = street
			record.erase("garage_door")
	legacy.set_value("garage", "vehicles", records)
	check(legacy.save(save_path) == OK, "Save pre-garage BMW fixture")
	game = open_game()
	registry = game.vehicle_registry
	starter = game.get_node("Objects/StarterCar")
	bmw = registry.registered_vehicles().back()
	check(registry.registered_vehicles().size() == cars + 1 and registry.capacity() == previous_capacity + 1, "Both personal vehicles restored")
	check(only_current(registry, bmw) and registry.parked.get(garage_id) == starter, "Legacy claim returns the starter and keeps the BMW current")
	check(registry.deeds.count(garage_id) == 1 and registry.can_enter(garage_id) and registry.next_garage_price() == previous_price, "Older BMW claims receive the garage on load")
	check(legacy.load(save_path) == OK and garage_id in legacy.get_value("estate", "deeds", []), "Backfilled deed saved")
	check(registry.registered_vehicles().any(func(car): return car.scene_file_path == Registry.REWARD_BMW.resource_path and car.has_meta(&"reward_bmw")), "Reward BMW restored")
	check(game.arsenal.owned.has(game.GATLING) and game.arsenal.loaded[game.GATLING] == rounds, "Gatling and rounds restored")
	check(registry.claim_check_in(false) == "今日已签到" and registry.wallet.balance == initial + 10000, "Reload preserves date and cash")
	panel = game.get_node("HUD/Settings").interaction
	game.get_node("HUD/Settings").gift.pressed.emit()
	registry.rewards.check_in_day -= 1
	await create_timer(1.2, true, false, true).timeout
	check(not panel.sign_in.disabled, "Open panel enables sign-in after rollover")
	for tap in 2:
		for down in [true, false]:
			var event := InputEventScreenTouch.new()
			event.position = panel.sign_in.get_global_rect().get_center()
			event.pressed = down
			root.push_input(event, true)
	check(registry.wallet.balance == initial + 20000 and panel.sign_in.disabled, "Next day pays exactly once")
	ProjectSettings.set_setting(Registry.SKIP_INTERACTION_VERIFICATION, false)
	registry.rewards.check_in_day -= 1
	panel._refresh()
	check(panel.sign_in.text == "关注并签到" and registry.claim_check_in(false) == "请先关注作者" and registry.wallet.balance == initial + 20000, "Test sign-in requires a real follow after restoring formal mode")
	registry.claim_check_in(true)
	check(registry.check_in_unlocked() and registry.wallet.balance == initial + 30000, "Verified follow unlocks future daily claims")
	ProjectSettings.set_setting(Registry.SKIP_INTERACTION_VERIFICATION, configured_skip)
	check(registry.take_out(starter) and only_current(registry, starter) and registry.parked.get(garage_id) == bmw,
			"Collecting the starter parks the BMW in the vacated bay")
	game.free()
	game = open_game()
	registry = game.vehicle_registry
	starter = game.get_node("Objects/StarterCar")
	bmw = registry.parked.get(garage_id)
	check(only_current(registry, starter) and bmw != null and bmw.has_meta(&"reward_bmw"), "Parked BMW stays parked on reload")
	if bmw:
		check(registry.deliver(bmw, registry.delivery_price(bmw)).is_empty() and only_current(registry, bmw)
				and registry.parked.get(garage_id) == starter, "Phone delivery exchanges the BMW for the current car")
	game.free()
	DirAccess.remove_absolute(save_path)
	# Give the audio mixer time to release the last payout and ambience playbacks.
	var deadline := Time.get_ticks_msec() + 600
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(10)
		await process_frame
	print("Interaction reward checks ", "failed" if failed else "passed")
	quit(1 if failed else 0)
