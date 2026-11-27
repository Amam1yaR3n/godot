extends "res://street_props/street_props_test.gd"


const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const Traffic := preload("res://world/main_island/traffic.gd")
const VehicleKey := preload("res://ui/vehicle_key.gd")
const Minimap := preload("res://ui/minimap/minimap.gd")
const STARTING_PROGRESS := 0.30
const PROGRESS_PER_TAP := 0.16
const LOSS_PER_SECOND := 0.18

@onready var traffic: Traffic = get_node_or_null("Traffic")
@onready var _vehicle_key: VehicleKey = get_node_or_null("HUD/VehicleKey")
@onready var minimap: Minimap = $HUD/Minimap
var _held_item: WorldItem
var _struggle: Traffic.Trip
var _progress := 0.0
var _board_lock := 0.0
var _entry_point := Vector2.ZERO


func _enter_tree() -> void:
	if has_node("SceneryChunks"):
		$SceneryChunks.prepare(self)


func _ready() -> void:
	car.global_position = $City/CarStart.global_position
	player.global_position = $City/PlayerStart.global_position
	super()
	camera.reset_smoothing()
	camera.force_update_scroll()
	if has_node("SceneryChunks"):
		$SceneryChunks.update_view()
	minimap.set_world_bounds(_map_bounds)
	if touch:
		touch.setup(minimap, [PISTOL, REVOLVER, UZI, CARBINE, SHOTGUN, AK47])
		touch.action_pressed.connect(_touch_action)
		touch.fire_pressed.connect(_touch_fire)
		touch.activated.connect(_enable_touch_hud)
		if touch.visible:
			_enable_touch_hud()
	_update_minimap()


func _process(delta: float) -> void:
	if not _held_item and not player.ejecting():
		super(delta)
	_update_minimap()


func _enable_touch_hud() -> void:
	if _vehicle_key:
		_vehicle_key.texture = preload("res://ui/touch/vehicle_meter.png")
	vehicle_hint.self_modulate.a = 0
	ammo_label.self_modulate.a = 0
	_update_touch_hud()


func _update_touch_hud() -> void:
	var fighting := not (_driving or _seated or _held_item or player.ejecting())
	var context := ""
	if _struggle:
		context = "争夺"
	elif not player.ejecting() and actions.current == ActionPoses.Action.IDLE:
		if _driving:
			context = "下车"
		elif _vehicle_key and _vehicle_key.visible:
			context = "抢车"
		elif vehicle_hint.visible:
			context = interaction_text
	var operation := ""
	if _driving and not _struggle and car.has_method("operation_label"):
		operation = car.operation_label()
	touch.set_state(fighting, context, operation, _progress if _struggle else -1.0, _equipped, ammo_label.text)


func _touch_fire() -> void:
	if not (_driving or _seated or _held_item or player.ejecting()) and actions.current == ActionPoses.Action.IDLE:
		_try_fire(_aim_target())


func _touch_action(action: StringName) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = true
	if action == &"operate_vehicle":
		if _driving and not _struggle and car.has_method("operation_label"):
			car.operate()
	else:
		_unhandled_input(event)
	_update_touch_hud()


func _update_minimap() -> void:
	minimap.track(car.global_position if _driving else player.global_position)
	if touch and touch.visible:
		_update_touch_hud()


func _map_area() -> Rect2:
	var ocean: Polygon2D = $City/Ground/Ocean
	var bounds := Rect2(ocean.polygon[0], Vector2.ZERO)
	for corner in ocean.polygon:
		bounds = bounds.expand(corner)
	return ocean.global_transform * bounds


func _aim_held() -> bool:
	return not _held_item and super()


func _nearest_item() -> WorldItem:
	if _driving or _seated or _reload or _aim_held() or sidearm.visible or actions.current != ActionPoses.Action.IDLE:
		return null
	var nearest: WorldItem
	var best := INF
	for item: WorldItem in get_tree().get_nodes_in_group(&"everyday_items"):
		var distance := player.global_position.distance_squared_to(item.global_position)
		if distance < best and item.reachable(player):
			nearest = item
			best = distance
	return nearest


func _update_interaction_hint(near_car: DrivableVehicle) -> void:
	if _held_item:
		if _held_item.consuming:
			vehicle_hint.hide()
			return
		if _held_item.shows_clock:
			var minutes := floori($StreetEvening.hour * 60)
			_set_hint("放下", "%02d:%02d  " % [floori(minutes / 60.0), minutes % 60])
		else:
			_set_hint(_held_item.use_label)
		vehicle_hint.show()
		return
	var item := _nearest_item()
	if item:
		if _vehicle_key:
			_vehicle_key.track(null)
		_set_hint("拿起" + item.item_name)
		vehicle_hint.show()
		return
	var trip: Traffic.Trip = traffic.trips.get(near_car) if traffic and near_car else null
	if trip and not trip.claimed:
		vehicle_hint.hide()
		_vehicle_key.track(near_car)
	else:
		if _vehicle_key:
			_vehicle_key.track(null)
		super(near_car)


func _toggle_vehicle() -> bool:
	if _board_lock > 0 or player.ejecting():
		return true
	return super()


func _board_vehicle(selected: DrivableVehicle, running_engine := false) -> void:
	var trip: Traffic.Trip = traffic.trips.get(selected) if traffic else null
	if not trip or trip.claimed:
		if trip:
			trip.parked_by_npc = false
		if _vehicle_key:
			_vehicle_key.track(null)
		super(selected, running_engine)
		return
	_entry_point = player.global_position
	_struggle = trip
	_struggle.contested = true
	trip.pull_over = null
	selected.park()
	super(selected, true)
	vehicle_hint.hide()
	_vehicle_key.track(selected)
	_progress = STARTING_PROGRESS
	_vehicle_key.update_struggle(_progress)


func _unhandled_input(event: InputEvent) -> void:
	if _struggle:
		var click := event as InputEventMouseButton
		var clicked_ring := (click and click.pressed and click.button_index == MOUSE_BUTTON_LEFT
				and _vehicle_key.ring_contains(click.position))
		if event.is_action_pressed("interact_vehicle") or clicked_ring:
			_progress = minf(1, _progress + PROGRESS_PER_TAP)
			_vehicle_key.update_struggle(_progress)
			if _progress >= 1:
				_finish_struggle(true)
			get_viewport().set_input_as_handled()
		return
	if _held_item:
		if event.is_action_pressed("interact_vehicle"):
			if _held_item.shows_clock:
				_put_down_item(true)
			else:
				_held_item.consuming = true
			get_viewport().set_input_as_handled()
		return
	if player.ejecting():
		return
	if event.is_action_pressed("interact_vehicle"):
		var item := _nearest_item()
		if item:
			_held_item = item
			item.take_in_hand(player)
			_update_interaction_hint(null)
			get_viewport().set_input_as_handled()
			return
	super(event)


func _physics_process(delta: float) -> void:
	_board_lock = maxf(0, _board_lock - delta)
	if _struggle:
		engine_audio.update_mix(0, delta)
		_progress = maxf(0, _progress - LOSS_PER_SECOND * delta)
		_vehicle_key.update_struggle(_progress)
		if _progress <= 0:
			_finish_struggle(false)
		return
	if player.ejecting():
		player.advance_ejection(delta)
		return
	super(delta)
	if _held_item and actions.current == ActionPoses.Action.IDLE and _held_item.advance_hold(player, delta):
		_put_down_item(true)


func _put_down_item(completed: bool) -> void:
	_held_item.finish_use(player, completed)
	_held_item = null
	vehicle_hint.hide()


func play_player_hit() -> void:
	if _held_item and _held_item.drops_when_hit:
		_put_down_item(false)
	super()


func _finish_struggle(won: bool) -> void:
	_vehicle_key.track(null)
	var trip := _struggle
	_struggle = null
	trip.contested = false
	trip.claimed = won
	trip.stopped = 0
	var original_mask := player.collision_mask
	player.set_collision_mask_value(2, true)
	var curb_side := Vector2.from_angle(car.heading * PI / 4 + PI / 2)
	var exit := car.exit_position(player, _player_bounds, curb_side)
	if not exit.is_finite():
		exit = _clear_ejection_point()
	player.collision_mask = original_mask
	if won:
		var cruiser_driver := car.driver_view as Traffic.CruiserDriver
		var officer := cruiser_driver.release_officer() if cruiser_driver else null
		if cruiser_driver and not officer:
			officer = cruiser_driver.release_officer(true)
		var seed_value := officer.appearance_seed if officer else trip.driver_seed
		var driver: CharacterRig = $Pedestrians.eject_driver(exit, car, seed_value, trip.driver_look, officer)
		var victims := [driver.get_node("Combat")]
		if cruiser_driver and cruiser_driver.passenger:
			var passenger := cruiser_driver.release_officer(true)
			var other_exit := car.exit_position(player, _player_bounds, -curb_side)
			if not other_exit.is_finite():
				other_exit = _clear_ejection_point()
			$Pedestrians.eject_driver(other_exit, car, passenger.appearance_seed, {}, passenger)
			victims.append(passenger.get_node("Combat"))
		crime_committed.emit(2, victims)
		if not trip.driver_look.is_empty():
			car.driver_view.set_resident({})
		if car.enclosed_doors:
			door_open.play()
		_set_hint("下车")
		vehicle_hint.show()
	else:
		_leave_vehicle(exit)
		car.show_driver(true)
		player.eject_from_vehicle(car)
		vehicle_hint.hide()
	_board_lock = 0.5


func _clear_ejection_point() -> Vector2:
	# A queue can close both doors during the struggle. Check the boarding side,
	# then expand around the vehicle to find an unoccupied landing.
	var pose := player.global_transform
	pose.origin = _entry_point
	if not player.test_move(pose, Vector2.ZERO, null, 0.1, true):
		return pose.origin
	var angle := (_entry_point - car.global_position).angle()
	for radius in range(24, 145, 12):
		for side in 16:
			var direction := Vector2.from_angle(angle + side * TAU / 16)
			pose.origin = car.global_position + direction * radius
			if _player_bounds.has_point(pose.origin) and not player.test_move(pose, Vector2.ZERO, null, 0.1, true):
				return pose.origin
	return _entry_point
