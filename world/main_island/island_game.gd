extends "res://street_props/street_props_test.gd"


const FootingMask := preload("res://world/main_island/footing_mask.gd")
const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const StoreDoor := preload("res://buildings/doors/store_door.gd")
const GunCounter := preload("res://buildings/ridge_arms/workbench/counter.gd")
const ShopWeapons := preload("res://buildings/shop_fittings/shop_weapons.gd")
const FoodCounter := preload("res://buildings/food_counter/food_counter.gd")
const BakeryInterior := preload("res://buildings/cuban_bakery/interior/la_miga.gd")
const JewelryInterior := preload("res://buildings/jewelry/jewelry_interior.gd")
const StolenGoods := preload("res://buildings/jewelry/stolen_goods.gd")
const CONTACT_DOOR := "res://buildings/side_b_records/entrance/SideBDoor.tscn"

const ShopInterior := preload("res://buildings/corner_mart/interior/sunmart_interior.gd")
const DoorFade := preload("res://ui/DoorFade.tscn")
const VehicleKey := preload("res://ui/vehicle_key.gd")
const Minimap := preload("res://ui/minimap/minimap.gd")
const STARTING_PROGRESS := 0.30
const PROGRESS_PER_TAP := 0.16
const LOSS_PER_SECOND := 0.18
const CHOCOBO_HARD_STEPS := preload("res://vehicles/chocobo/footsteps/hard_steps.tres")
const CHOCOBO_SOFT_STEPS := preload("res://vehicles/chocobo/footsteps/soft_steps.tres")

const HARD_HOOF := preload("res://vehicles/red_hare/hoofbeats/paving.tres")
const SOFT_HOOF := preload("res://vehicles/red_hare/hoofbeats/earth.tres")

@export var grass_footing: FootingMask
@export var sand_footing: FootingMask
@export var soft_footing: FootingMask
@export_range(0.0, 1.0, 0.01) var parking_vacancy_ratio := 0.33
@onready var sand_footsteps: AudioStreamPlayer = get_node_or_null("SandFootsteps")
@onready var grass_footsteps: AudioStreamPlayer = get_node_or_null("GrassFootsteps")

@onready var _vehicle_key: VehicleKey = get_node_or_null("HUD/VehicleKey")
@onready var minimap: Minimap = $HUD/Minimap
@onready var vehicle_plate := $HUD/VehicleNameplate
@onready var vehicle_gauges := $HUD/Vitals/VehicleGauges
@onready var station_service := $HUD/Vitals/StationService
@onready var customs_shop := $HUD/Vitals/CustomsShop
@onready var paint_shop := $HUD/Vitals/PaintShop
@onready var _phone_time: Label = get_node_or_null("HUD/Vitals/PhoneTime")
var vehicle_registry := preload("res://vehicles/vehicle_registry.gd").new()
var _street_bodies: Array[CollisionObject2D] = []
var _shop_door: StoreDoor
var _death_pending := false
var stolen_goods := StolenGoods.new()
var _shop_tills: Dictionary[Vector2, FoodCounter.CounterRobbery.Till] = {}
var _shop: ShopInterior
var _door_fade: CanvasLayer
var _street_hud_visibility := {}
var _street_hud_layer := 1
var _held_item: WorldItem
var _struggle: Traffic.Trip
var _progress := 0.0
var _board_lock := 0.0
var _entry_point := Vector2.ZERO


func _enter_tree() -> void:
	var benchmark := "--mobile-benchmark" in OS.get_cmdline_user_args()
	if benchmark:
		seed(4103)
		$Traffic._rng.seed = 4103
		$Pedestrians.population_seed = 4103
		add_child(preload("res://world/main_island/mobile_benchmark.gd").new())
	_spawn_parked_vehicles(benchmark)
	if has_node("SceneryChunks"):
		$SceneryChunks.prepare(self)
	var lighting := preload("res://world/main_island/terrain_lighting.gd").new()
	lighting.name = "TerrainLighting"
	lighting.prepare($City)
	add_child(lighting)
	move_child(lighting, $City.get_index())


func _spawn_parked_vehicles(benchmark := false) -> void:
	var rng := RandomNumberGenerator.new()
	if benchmark:
		rng.seed = 4103
	var objects := $Objects
	var optional_bays: Array[Node] = []
	for bay in objects.get_children():
		if bay.has_meta(&"parking_heading") and bay.name != &"StarterCar":
			optional_bays.append(bay)
	optional_bays.shuffle()
	for i in roundi(optional_bays.size() * parking_vacancy_ratio):
		optional_bays[i].free()
	for bay in objects.get_children():
		if not bay.has_meta(&"parking_heading"):
			continue
		var vehicle: DrivableVehicle
		if bay.name == &"StarterCar":
			vehicle = preload("res://vehicles/beach_cruiser/BeachCruiser.tscn").instantiate()
		elif bay.has_meta(&"local_model") and rng.randf() < 0.25:
			var local_model: PackedScene = bay.get_meta(&"local_model")
			vehicle = local_model.instantiate()
		else:
			vehicle = Traffic.Fleet.create_car(rng, true)
		# Keep the bay's stable scene path for the starter car and map queries.
		vehicle.name = bay.name
		vehicle.position = bay.position
		vehicle.heading = bay.get_meta(&"parking_heading")
		var index := bay.get_index()
		objects.remove_child(bay)
		bay.free()
		objects.add_child(vehicle)
		objects.move_child(vehicle, index)


func _ready() -> void:
	if traffic:
		gunshot_fired.connect(_traffic_gunshot)
	car.global_position = $City/CarStart.global_position
	player.global_position = $City/PlayerStart.global_position
	var saved := vehicle_registry.load_wallet(player.get_node("Wallet"))
	super()
	vitals.changed.connect(_check_player_death)
	stolen_goods.common_value_changed.connect(_show_jewelry_value)
	station_service.wallet = arsenal.wallet
	customs_shop.wallet = arsenal.wallet
	customs_shop.registry = vehicle_registry
	paint_shop.wallet = arsenal.wallet
	paint_shop.registry = vehicle_registry
	paint_shop.sale_requested.connect(_sell_vehicle)
	add_child(vehicle_registry)
	vehicle_registry.locations_changed.connect(minimap.set_personal_vehicles)
	minimap.setup_garages(vehicle_registry)
	$PlayerPhone.apps.estate.registry = vehicle_registry
	$PlayerPhone.apps.scooter.registry = vehicle_registry
	vehicle_registry.vehicle_returned.connect($HUD/GarageNotice.present)
	$PlayerPhone.apps.estate.map_requested.connect(_garage_map_requested)
	vehicle_registry.restore(saved)
	camera.reset_smoothing()
	camera.force_update_scroll()
	if has_node("SceneryChunks"):
		$SceneryChunks.update_view()
	minimap.set_world_bounds(_map_bounds)
	minimap.toggled.connect(_map_toggled)
	$PlayerPhone.closed.connect(_phone_closed)
	if touch:
		touch.setup(minimap, Arsenal.LOADOUT, arsenal.owned)
		touch.action_pressed.connect(_touch_action)
		touch.world_tapped.connect(_inspect_vehicle)
		touch.fire_pressed.connect(_touch_fire)
		touch.aim_started.connect(_touch_aim_started)
		touch.aim_released.connect(_touch_aim_released)
		touch.activated.connect(_enable_touch_hud)
		if touch.visible:
			_enable_touch_hud()
	_update_minimap()


func _check_player_death() -> void:
	if vitals.health <= 0 and not _death_pending:
		_death_pending = true
		_play_death.call_deferred()


func _play_death() -> void:
	while _door_fade or player.ejecting():
		await get_tree().physics_frame
	_stop_bullet_time()
	if _driving:
		_leave_vehicle(player.global_position)
	if _seated:
		_stand_up()
	var death := preload("res://ui/player_death/death.gd").new()
	add_child(death)
	death.covered.connect(_revive_at_hospital, CONNECT_ONE_SHOT)
	death.finished.connect(func(): _death_pending = false, CONNECT_ONE_SHOT)
	death.play(_shop.visitor if _shop else player)


func _revive_at_hospital() -> void:
	if _shop:
		_shop.visitor.rotation = 0
		_show_street()
	if _struggle:
		_struggle.contested = false
		_struggle = null
		_vehicle_key.track(null)
	if _held_item:
		_put_down_item(false)
	if _reload:
		_end_reload()
	var wallet = player.get_node("Wallet")
	wallet.spend(roundi(wallet.balance * 0.20))
	stolen_goods.clear()
	$Wanted.pending_crimes.clear()
	$Wanted._clear()
	_rider_down_left = 0
	player.body.rotation = 0
	player.get_node("SunShadow").show()
	player.refresh_artwork()
	player.rotation = 0
	player.velocity = Vector2.ZERO
	player.global_position = Vector2(4533,-1191)
	player.facing = CharacterRig.Facing.FRONT
	player.advance_walk(0.0)
	vitals.restore(vitals.BASE_CAP + vitals.extra_health, vitals.stamina_cap)
	camera.reset_smoothing()
	camera.force_update_scroll()
	if has_node("SceneryChunks"):
		$SceneryChunks.update_view()
	_update_minimap()


func _traffic_gunshot(at: Vector2) -> void:
	traffic.on_gunshot(at, gunshot_radius() if at == player.global_position else NpcCombat.SHOT_RADIUS)


func _process(delta: float) -> void:
	if not _held_item and not _player_fallen():
		super(delta)
	_update_minimap()


func _enable_touch_hud() -> void:
	if _vehicle_key:
		_vehicle_key.texture = preload("res://ui/touch/vehicle_meter.png")
	ammo_label.self_modulate.a = 0
	ammo_label.get_node("Weapon").hide()
	_update_touch_hud()


func _update_touch_hud() -> void:
	if _shop:
		_shop.update_item_controls()
		return
	touch.set_holding_item(_held_item != null)
	var fighting := not (_driving or _seated or _held_item or _player_fallen())
	var context := ""
	if _struggle:
		context = "连点"
	elif not _player_fallen() and actions.current == ActionPoses.Action.IDLE:
		if _driving:
			context = "下车"
			var bay := vehicle_registry.Garages.bay_at(car.global_position)
			if vehicle_registry.deeds.has(bay) and not vehicle_registry.parked.has(bay):
				context = "存车"
		else:
			context = interaction_text
	var operation := ""
	if _driving and not _struggle and car.has_method("operation_label"):
		operation = car.operation_label()
	var can_accelerate := _driving or (not vitals.exhausted and not _player_fallen())
	touch.set_state(fighting, context, operation, _progress if _struggle else -1.0, _equipped, ammo_label.text, can_accelerate)


func _touch_aim_started() -> void:
	if not (_shop or _driving or _seated or _held_item or _player_fallen()) and actions.current == ActionPoses.Action.IDLE:
		_prime_grenade(_aim_target())


func _touch_aim_released() -> void:
	if _shop:
		return
	_stop_bullet_time()
	_release_grenade(_grenade_target)


func _shop_weapons() -> ShopWeapons:
	if _shop is FoodCounter:
		return (_shop as FoodCounter).robbery
	if _shop is JewelryInterior:
		return (_shop as JewelryInterior).security
	return null


func _touch_fire() -> void:
	if _shop:
		var weapons := _shop_weapons()
		if weapons:
			weapons.fire(weapons.aim_point())
		return
	if not (_driving or _seated or _held_item or _player_fallen()) and actions.current == ActionPoses.Action.IDLE:
		_try_fire(_aim_target())


func _touch_action(action: StringName) -> void:
	if _shop:
		return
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
	vehicle_gauges.track(car if _driving and not minimap.expanded else null)
	if _driving:
		minimap.track(car.global_position, Vector2.from_angle(car.heading * TAU / 8))
	else:
		minimap.track(player.global_position, MeleeContact.DIRECTIONS[player.facing])
	if touch:
		if touch.visible:
			_update_touch_hud()
		else:
			touch.set_holding_item(_held_item != null)


func _map_area() -> Rect2:
	var ocean: Polygon2D = $City/Terrain/Ground/Ocean
	var bounds := Rect2(ocean.polygon[0], Vector2.ZERO)
	for corner in ocean.polygon:
		bounds = bounds.expand(corner)
	return ocean.global_transform * bounds


func _on_footing(at: Vector2, footing: FootingMask) -> bool:
	if not footing or not _map_bounds.has_point(at):
		return false
	var uv := (at - _map_bounds.position) / _map_bounds.size
	return footing.get_bitv(Vector2i(uv * Vector2(footing.size)))


func _footstep_player() -> AudioStreamPlayer:
	if _on_footing(player.global_position, sand_footing):
		return sand_footsteps
	if _on_footing(player.global_position, grass_footing):
		return grass_footsteps
	return super()


func _on_hoof_struck(at: Vector2, pace: float) -> void:
	var sound: AudioStreamPlayer2D = $Hoofbeats
	var clip := SOFT_HOOF if _on_footing(at, soft_footing) else HARD_HOOF
	if sound.stream != clip:
		sound.stream = clip
	sound.global_position = at
	sound.pitch_scale = randf_range(0.98, 1.02)
	sound.volume_db = lerpf(-36.0, -32.0, pace)
	sound.play()


func _on_chocobo_footfall(at: Vector2, speed_ratio: float) -> void:
	var steps := CHOCOBO_SOFT_STEPS if _on_footing(at, soft_footing) else CHOCOBO_HARD_STEPS
	var sound: AudioStreamPlayer2D = $ChocoboFootsteps
	if sound.stream != steps:
		sound.stream = steps
	sound.global_position = at
	sound.volume_db = lerpf(-31.0, -26.0, speed_ratio)
	sound.play()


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
			interaction_text = ""
			return
		var door := _store_door()
		if door and not door.interior_scene.is_empty():
			if not door.opened:
				interaction_text = door.action_label()
				return
			_try_cross_threshold(door)
		if _held_item.shows_clock:
			var minutes := floori($StreetEvening.hour * 60)
			interaction_text = "放下"
			if _phone_time:
				_phone_time.text = "%02d:%02d" % [floori(minutes / 60.0), minutes % 60]
				_phone_time.show()
		else:
			interaction_text = _held_item.use_label

		return
	if near_car and not near_car.stored_garage.is_empty():
		interaction_text = "取车"
		return
	var item := _nearest_item()
	if item:
		if _vehicle_key:
			_vehicle_key.track(null)
		interaction_text = "拿起" + item.item_name

		return
	var door := _store_door()
	if door:
		_try_cross_threshold(door)
		_vehicle_key.track(null)
		if door.scene_file_path == CONTACT_DOOR and not stolen_goods.bag.is_empty():
			interaction_text = "摆脱通缉后出售" if $Wanted.level > 0 else "出售赃物 $%d" % stolen_goods.value()
		else:
			interaction_text = door.action_label()

		return
	var trip: Traffic.Trip = traffic.trips.get(near_car) if traffic and near_car else null
	if trip and not trip.claimed:
		interaction_text = "抢车"
	else:
		if _vehicle_key:
			_vehicle_key.track(null)
		super(near_car)


func _try_cross_threshold(door: StoreDoor) -> void:
	if door.opened and door.progress == 1.0 and not door.interior_scene.is_empty():
		var feet := door.to_local(player.global_position)
		var forward := touch.movement.y if touch and touch.move_finger >= 0 else Input.get_axis("move_up", "move_down")
		if absf(feet.x) <= door.threshold_half_width and feet.y <= 10 and forward < -0.25:
			_enter_shop.call_deferred(door)


func _toggle_vehicle() -> bool:
	if _board_lock > 0 or _player_fallen():
		return true
	if _driving:
		var id := vehicle_registry.Garages.bay_at(car.global_position)
		if not id.is_empty() and vehicle_registry.deeds.has(id) and not vehicle_registry.parked.has(id):
			var exit := car.exit_position(player, _player_bounds)
			if not exit.is_finite():
				# Narrow bays may leave neither side door accessible.
				exit = vehicle_registry.Garages.LISTINGS[id].door + Vector2(0, 40)
				var pose := player.global_transform
				pose.origin = exit
				if player.test_move(pose, Vector2.ZERO, null, 0.1, true):
					return true
			if vehicle_registry.store(car, id):
				_leave_vehicle(exit)
			return true
	return super()


func _store_door() -> StoreDoor:
	if _driving or _seated or _reload or _aim_held() or actions.current != ActionPoses.Action.IDLE:
		return null
	return StoreDoor.nearby(player)


func _on_vehicle_destroyed() -> void:
	if _struggle:
		_struggle.contested = false
		_struggle = null
		_vehicle_key.track(null)
	super()


func _fall_from_vehicle() -> void:
	if _struggle:
		_finish_struggle(false)
	else:
		super()


func _on_rider_thrown(launch: Vector2) -> void:
	if not _struggle:
		super(launch)
		return
	_struggle.contested = false
	_struggle = null
	_vehicle_key.track(null)
	super(launch.rotated(PI / 4.0))
	if _driving:
		# The traffic rider left the saddle during the takeover.
		car.show_driver(true)
		interaction_text = "下车"

		_board_lock = 0.5


func _leave_vehicle(exit: Vector2, park_vehicle := true) -> void:
	$TerrainLighting.driven_vehicle = null
	vehicle_plate.dismiss()
	vehicle_gauges.track(null)
	station_service.track(null)
	customs_shop.track(null)
	paint_shop.track(null)
	super(exit, park_vehicle)
	if vehicle_registry.tracks(car):
		vehicle_registry.save()


func _sell_vehicle(vehicle: VehicleChassis, proceeds: int) -> void:
	if not _driving or car != vehicle or _struggle or not vehicle_registry.release(vehicle):
		return
	# Removing the body also clears the floor under the driver's seat.
	_leave_vehicle(vehicle.global_position)
	traffic.retire_player_vehicle(vehicle)
	vehicle.remove_from_group(&"drivable_vehicles")
	vehicle.queue_free()
	car = null
	arsenal.wallet.collect(proceeds)


func _dress_driver() -> void:
	if not _struggle:
		super()


func _board_vehicle(selected: DrivableVehicle, running_engine := false) -> void:
	if selected.condition.wrecked or not vehicle_registry.take_out(selected):
		return
	$TerrainLighting.driven_vehicle = selected
	var trip: Traffic.Trip = traffic.trips.get(selected) if traffic else null
	if not trip or trip.claimed:
		if trip:
			trip.parked_by_npc = false
		if _vehicle_key:
			_vehicle_key.track(null)
		super(selected, running_engine)
		vehicle_plate.present(selected)
		return
	_entry_point = player.global_position
	_struggle = trip
	_struggle.contested = true
	trip.pull_over = null
	selected.park()
	super(selected, true)
	interaction_text = ""
	_vehicle_key.track(selected)
	_progress = STARTING_PROGRESS
	_vehicle_key.update_struggle(_progress)


func _open_phone() -> void:
	if _shop or get_tree().paused or not minimap.is_visible_in_tree():
		return
	if touch:
		touch._reset()
	_set_aim_cursor(false)
	$HUD.hide()
	var rig := player
	var facing := player.facing
	if _driving:
		if car.mounted_rig:
			rig = car.mounted_rig
		facing = MeleeContact.facing(Vector2.from_angle(car.heading * TAU / 8.0))
	$PlayerPhone.open($StreetEvening.hour, rig, facing, _driving)


func _phone_closed() -> void:
	if _held_item and _held_item.shows_clock:
		_put_down_item(true)
	$HUD.show()


func _garage_map_requested(id: String, destination: bool) -> void:
	$PlayerPhone.closed.connect(minimap.show_garage.bind(id, destination), CONNECT_ONE_SHOT)
	$PlayerPhone._animate(true)


func _map_toggled() -> void:
	vehicle_registry.update_locations()
	$HUD/PhoneButton.visible = not minimap.expanded
	vehicle_plate.dismiss()
	station_service.track(car if _driving and not _struggle and not minimap.expanded else null)
	customs_shop.track(car if _driving and not _struggle and not minimap.expanded else null)
	paint_shop.track(car if _driving and not _struggle and not minimap.expanded else null)
	vehicle_gauges.track(car if _driving and not minimap.expanded else null)


func _inspect_vehicle(point: Vector2) -> bool:
	if _shop or _struggle or get_tree().paused or minimap.get_global_rect().has_point(point):
		return false
	var world_point := get_canvas_transform().affine_inverse() * point
	var selected: VehicleChassis
	for vehicle: VehicleChassis in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		if not vehicle.is_visible_in_tree():
			continue
		if selected and selected.global_position.y > vehicle.global_position.y:
			continue
		if _sprite_contains(vehicle.sprite, world_point) or _sprite_contains(vehicle.get_node_or_null("Trailer/Sprite"), world_point):
			selected = vehicle
	if selected:
		vehicle_plate.present(selected)
	return selected != null


func _sprite_contains(sprite: Sprite2D, world_point: Vector2) -> bool:
	if not sprite or not sprite.is_visible_in_tree():
		return false
	var pixel := sprite.to_local(world_point)
	return sprite.get_rect().has_point(pixel) and sprite.is_pixel_opaque(pixel)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_phone"):
		_open_phone()
		get_viewport().set_input_as_handled()
		return
	if _struggle:
		var click := event as InputEventMouseButton
		var clicked_ring := (click and click.pressed and click.button_index == MOUSE_BUTTON_LEFT
				and _vehicle_key.ring_contains(click.position))
		if event.is_action_pressed("interact_vehicle") or clicked_ring:
			_progress = minf(1, _progress + PROGRESS_PER_TAP)
			_vehicle_key.update_struggle(_progress, true)
			if _progress >= 1:
				_finish_struggle(true)
			get_viewport().set_input_as_handled()
		return
	if _held_item:
		if event.is_action_pressed("discard_item"):
			_put_down_item(false)
			get_viewport().set_input_as_handled()
		elif event.is_action_pressed("interact_vehicle"):
			var door := _store_door()
			if not _held_item.consuming and door and not door.opened and not door.interior_scene.is_empty():
				door.toggle()
			elif _held_item.shows_clock:
				_put_down_item(true)
			else:
				_held_item.consuming = true
			get_viewport().set_input_as_handled()
		return
	if _player_fallen():
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if not (event.button_mask & MOUSE_BUTTON_MASK_RIGHT) and _equipped != Arsenal.STICKY and _inspect_vehicle(event.position):
			get_viewport().set_input_as_handled()
			return
	if event.is_action_pressed("interact_vehicle"):
		if not _driving and not _seated and actions.current == ActionPoses.Action.IDLE:
			var nearby := _nearest_vehicle()
			if nearby and not nearby.stored_garage.is_empty():
				_board_vehicle(nearby)
				get_viewport().set_input_as_handled()
				return
		var item := _nearest_item()
		if item:
			_held_item = item
			item.take_in_hand(player)
			_update_interaction_hint(null)
			get_viewport().set_input_as_handled()
			return
		var door := _store_door()
		if door:
			if door.scene_file_path == CONTACT_DOOR and not stolen_goods.bag.is_empty():
				if $Wanted.level == 0:
					var contact := preload("res://buildings/jewelry/contact.gd").new()
					contact.ledger = stolen_goods
					contact.wallet = player.get_node("Wallet")
					contact.wanted = $Wanted
					add_child(contact)
			else:
				door.toggle()
			_update_interaction_hint(null)
			get_viewport().set_input_as_handled()
			return
	super(event)


func _physics_process(delta: float) -> void:
	_board_lock = maxf(0, _board_lock - delta)
	if _struggle:
		vitals.advance(delta, false)
		player.global_position = car.global_position
		engine_audio.update_mix(0, delta)
		_progress = maxf(0, _progress - LOSS_PER_SECOND * delta)
		_vehicle_key.update_struggle(_progress)
		if _progress <= 0:
			_finish_struggle(false)
		return
	super(delta)
	station_service.track(car if _driving else null, delta)
	customs_shop.track(car if _driving else null, delta)
	paint_shop.track(car if _driving else null, delta)
	if _held_item and actions.current == ActionPoses.Action.IDLE and _held_item.advance_hold(player, delta):
		_put_down_item(true)


func _enter_shop(door: StoreDoor) -> void:
	if _shop or _door_fade or _held_charge or get_tree().paused or not is_instance_valid(door) or not door.opened:
		return
	_fade_through_door(_show_shop.bind(door))


func _fade_through_door(switch_location: Callable) -> void:
	_door_fade = DoorFade.instantiate()
	add_child(_door_fade)
	get_tree().paused = true
	var black: ColorRect = _door_fade.get_node("Black")
	var fade := _door_fade.create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	fade.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	fade.tween_property(black, "color:a", 1.0, 0.20)
	fade.tween_interval(0.05)
	fade.tween_callback(switch_location)
	fade.tween_interval(0.05)
	fade.tween_property(black, "color:a", 0.0, 0.28)
	await fade.finished
	_door_fade.queue_free()
	_door_fade = null
	get_tree().paused = false


func _exit_tree() -> void:
	if _door_fade:
		get_tree().paused = false
	super()


func _show_shop(door: StoreDoor) -> void:
	var interior := load(door.interior_scene) as PackedScene
	if not interior:
		return
	_shop = interior.instantiate() as ShopInterior
	_shop_door = door
	if _shop is JewelryInterior:
		var jeweler := _shop as JewelryInterior
		var record := stolen_goods.visit(door.global_position, jeweler.restock_seconds)
		jeweler.stock = record.stock
		jeweler.visit_record = record
		if jeweler.high_value:
			var sequence := int(record.get("report_sequence", -1))
			jeweler.robbed = sequence >= 0 and ($Wanted.pending_shop_report(sequence) != null or
					($Wanted.level > 0 and $Wanted.shop_report == door.global_position))
		elif not jeweler.stock.is_empty() and $Wanted.level > 0:
			jeweler.robbed = true
			jeweler.pressure = record.pressure
		jeweler.collected.connect(_collect_jewelry)
	if _shop is FoodCounter:
		var counter := _shop as FoodCounter
		counter.till = _shop_tills.get(door.global_position)
		(_shop as FoodCounter).wallet = player.get_node("Wallet")
	if _shop is GunCounter:
		(_shop as GunCounter).arsenal = arsenal
		(_shop as GunCounter).equip_requested.connect(_equip_at_counter)
	_shop.touch = touch
	_shop.vitals = vitals
	_shop.walk_speed = walk_speed
	_shop.run_multiplier = run_speed_multiplier
	_shop.exited.connect(_leave_shop, CONNECT_ONE_SHOT)
	# Keep the street, its occupants and the player's inventory in place during the visit.
	_street_hud_layer = $HUD.layer
	$HUD.layer = _shop.layer + 1
	for item in $HUD.get_children():
		if item is CanvasItem and item != touch and item.name not in [&"Cash", &"JewelryValue", &"Vitals", &"DiscardHint", &"WantedStars"]:
			_street_hud_visibility[item] = item.visible
			item.hide()
	minimap.set_process_unhandled_key_input(false)
	if _shop is FoodCounter or (_shop is JewelryInterior and (_shop as JewelryInterior).high_value):
		if _reload:
			_end_reload()
		_set_aim_cursor(false)
	if _shop is FoodCounter:
		_keep_shop_street_collisions(door)
	process_mode = Node.PROCESS_MODE_DISABLED
	hide()
	add_child(_shop)
	_shop.visitor.inventory = arsenal
	_shop.visitor.set_collision_layer_value(30, true) # Indoor loot pickup layer.
	if _shop is FoodCounter:
		_shop_tills[door.global_position] = (_shop as FoodCounter).till
	if _shop_weapons():
		sidearm.reparent(_shop.visitor.grip(CharacterRig.Hand.RIGHT), false)
		sidearm.hide()
	if not (_shop is FoodCounter and (_shop as FoodCounter).till.robbed):
		$Pedestrians.show_customer(door, _shop)
	if _held_item:
		_held_item.transfer_hand(player, _shop.visitor)
		_shop.held_item = _held_item
		_held_item = null
		if _phone_time:
			_phone_time.hide()
	if touch:
		_update_touch_hud()


func _show_jewelry_value(amount: int) -> void:
	$HUD/JewelryValue/Amount.text = "$%d" % amount
	$HUD/JewelryValue.visible = amount > 0


func _collect_jewelry(label: String, value: int, icon: String, is_cash: bool, premium: bool) -> void:
	if is_cash:
		player.get_node("Wallet").collect(value)
	else:
		stolen_goods.put(label, value, icon)
	var jeweler := _shop as JewelryInterior
	jeweler.visit_record.away = 0.0
	if jeweler.high_value:
		return
	var wanted = $Wanted
	var level := maxi(2, int(wanted.level))
	if premium:
		level = maxi(level, mini(jeweler.risk_ceiling, level + 1))
	wanted._accept_report(level, _shop_door.global_position)
	if not jeweler.robbed or wanted.shop_report != _shop_door.global_position:
		wanted.shop_offense = "抢劫"
		$HUD/WantedStars.announce_offense(wanted.shop_offense)
	wanted.shop_report = _shop_door.global_position
	jeweler.robbed = true


func _equip_at_counter(item: Texture2D) -> void:
	_equip(item)
	ammo_label.hide()


func _leave_shop() -> void:
	_fade_through_door(_show_street)


func _show_street() -> void:
	var weapons := _shop_weapons()
	if weapons:
		weapons.aim_cursor(false)
		sidearm.reparent(player.grip(CharacterRig.Hand.RIGHT), false)
		sidearm.hide()
	if _shop is JewelryInterior:
		stolen_goods.shops[_shop_door.global_position].pressure = (_shop as JewelryInterior).pressure
		$Wanted.leave_shop_search(_shop, _shop_door)
	if _shop is FoodCounter:
		var counter := _shop as FoodCounter
		$Wanted.leave_shop_search(counter, _shop_door)
		if counter.till.robbed:
			minimap.set_shop_closed(_shop_door.global_position, true)
		elif not counter.till.camera_broken:
			_shop_tills.erase(_shop_door.global_position)
	_shop_door = null
	$Pedestrians.leave_interior(_shop)
	_held_item = _shop.held_item
	if _held_item:
		if _shop.is_ancestor_of(_held_item):
			_held_item.reparent($Objects, false)
		_held_item.transfer_hand(_shop.visitor, player)
		_shop.held_item = null
	_shop.hide()
	_shop.queue_free()
	_shop = null
	show()
	process_mode = Node.PROCESS_MODE_INHERIT
	for body in _street_bodies:
		if is_instance_valid(body):
			body.disable_mode = CollisionObject2D.DISABLE_MODE_REMOVE
	_street_bodies.clear()
	$HUD.layer = _street_hud_layer
	for item: CanvasItem in _street_hud_visibility:
		item.visible = _street_hud_visibility[item]
	_street_hud_visibility.clear()
	minimap.set_process_unhandled_key_input(true)
	player.facing = CharacterRig.Facing.FRONT
	player.advance_walk(0.0)
	_update_interaction_hint(null)
	_update_minimap()


func _put_down_item(completed: bool) -> void:
	_held_item.finish_use(player, completed, vitals)
	_held_item = null
	if _phone_time:
		_phone_time.hide()
	interaction_text = ""
	if touch:
		touch.set_holding_item(false)


func play_player_hit(damage := 12.0, gun: Texture2D = null) -> void:
	if _held_item and _held_item.drops_when_hit:
		_put_down_item(false)
	super(damage, gun)


func _finish_struggle(won: bool) -> void:
	_vehicle_key.finish_struggle(won)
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
		crime_committed.emit(2, victims, "抢劫车辆")
		vehicle_plate.present(car)
		if not trip.driver_look.is_empty():
			car.set_driver_look({})
		_dress_driver()
		if car.enclosed_doors:
			door_open.play()
		interaction_text = "下车"

	else:
		_leave_vehicle(exit)
		car.show_driver(true)
		player.eject_from_vehicle(car)
		interaction_text = ""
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


func start_shop_robbery() -> void:
	var counter := _shop as FoodCounter
	counter.till.report_sequence = $Wanted.report_shop_robbery(_shop_door.global_position, counter.till.camera_broken)


func advance_shop_recovery(delta: float) -> void:
	stolen_goods.advance(delta, _shop_door.global_position if _shop_door else Vector2.INF)
	if _shop_tills.is_empty():
		return
	var restored: Array[Vector2] = []
	for place: Vector2 in _shop_tills:
		if _shop_door and place == _shop_door.global_position:
			continue
		var till := _shop_tills[place]
		till.away_seconds += delta
		if till.away_seconds >= till.REFILL_SECONDS:
			restored.append(place)
	for place in restored:
		_shop_tills.erase(place)
		minimap.set_shop_closed(place, false)


# A disabled CollisionObject normally leaves the physics space. Retain local
# collision shapes for the responders without ticking the street population.
func _keep_shop_street_collisions(door: StoreDoor) -> void:
	var shape := CircleShape2D.new()
	shape.radius = 1400.0
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = shape
	query.transform.origin = door.global_position
	query.collision_mask = 1 | 2
	for hit in player.get_world_2d().direct_space_state.intersect_shape(query, 1024):
		var body := hit.collider as CollisionObject2D
		if body and body.disable_mode == CollisionObject2D.DISABLE_MODE_REMOVE:
			body.disable_mode = CollisionObject2D.DISABLE_MODE_KEEP_ACTIVE
			_street_bodies.append(body)
