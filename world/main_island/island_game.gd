extends "res://street_props/street_props_test.gd"


signal shop_closure_changed(place: Vector2, closed: bool)

const DayClock := preload("res://street_props/nightlife/street_evening.gd")
const PaintBay := preload("res://buildings/auto_repair/paint_bay.gd")
const FootingMask := preload("res://world/main_island/footing_mask.gd")
const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const StoreDoor := preload("res://buildings/doors/store_door.gd")
const GarageDoor := preload("res://buildings/single_garage/garage_door.gd")
const GunCounter := preload("res://buildings/ridge_arms/workbench/counter.gd")
const ShopWeapons := preload("res://buildings/shop_fittings/shop_weapons.gd")
const RetailCounter := preload("res://buildings/shop_fittings/retail_counter.gd")
const FoodCounter := preload("res://buildings/food_counter/food_counter.gd")
const BakeryInterior := preload("res://buildings/cuban_bakery/interior/la_miga.gd")
const BankInterior := preload("res://buildings/city_bank/interior/bank_interior.gd")
const JewelryInterior := preload("res://buildings/jewelry/jewelry_interior.gd")
const StolenGoods := preload("res://buildings/jewelry/stolen_goods.gd")
const Mateo := preload("res://vehicles/mateo_job.gd")
const Elias := preload("res://buildings/bait_charter_shack/rewind/elias_job.gd")
const Ines := preload("res://buildings/side_b_records/ines_job.gd")
const WhatUp := preload("res://ui/phone/whatup.gd")
const ContactLocation := preload("res://buildings/jewelry/contact_location.gd")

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
@onready var chocobo_footsteps: AudioStreamPlayer2D = get_node_or_null("ChocoboFootsteps")
@onready var hoofbeats: AudioStreamPlayer2D = get_node_or_null("Hoofbeats")

@onready var _vehicle_key: VehicleKey = get_node_or_null("HUD/VehicleKey")
@onready var minimap: Minimap = $HUD/Minimap
@onready var vehicle_plate := $HUD/VehicleNameplate
@onready var vehicle_gauges := $HUD/Vitals/VehicleGauges
@onready var station_service := $HUD/Vitals/StationService
@onready var customs_shop := $HUD/Vitals/CustomsShop
@onready var paint_shop := $HUD/Vitals/PaintShop
@onready var _phone_time: Label = get_node_or_null("HUD/Vitals/PhoneTime")
var vehicle_registry := preload("res://vehicles/vehicle_registry.gd").new()
const PICKUP_RADIUS := 100.0 * 16.0 # 100 metres in island coordinates.
const ORDER_WAIT_SECONDS := 120.0
var _order_clock := Timer.new()
var takeaway := preload("res://world/main_island/takeaway.gd").new()
var taxi := preload("res://world/main_island/taxi_ride.gd").new()
var test_vehicle_protection := false
var _street_bodies: Array[CollisionObject2D] = []
@onready var _clock := $StreetEvening as DayClock
var _bank_clock_origin := 0.0
var shop_reopening_days: Dictionary[Vector2, float] = {}
var _shop_door: StoreDoor
var _death_pending := false
var stolen_goods := StolenGoods.new()
var _shop_tills: Dictionary[Vector2, FoodCounter.CounterRobbery.Till] = {}
var bank_delivery := preload("res://vehicles/cash_truck/bank_delivery.gd").new()
var street_bank_guards: Dictionary[Vector2, Dictionary] = {}
var _bank_visits: Dictionary[Vector2, BankInterior.Security.Visit] = {}
var _shop: ShopInterior
var _pending_interior: PackedScene
var _door_fade: CanvasLayer
var _street_hud_visibility := {}
var _street_hud_layer := 1
var _held_item: WorldItem
var _can_board_nearby := false
var _struggle: Traffic.Trip
var _progress := 0.0
var _board_lock := 0.0
@onready var _whatup: WhatUp = $PlayerPhone.apps.whatup
var _scan_departure := Vector2.INF
var _curb_departure := Vector2.INF
var _elias_bank := -1
var _elias_place := -1
var _ines_place := -1
var _ines_shop := -1
var _ines_jeweler := -1
var _ines_till: RefCounted
var _contact_place := -1
var _leaving_hospital := false
var _lobby_door: StoreDoor
var _entry_point := Vector2.ZERO


func _enter_tree() -> void:
	add_to_group(&"shop_hours")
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
		if bay.has_meta(&"parking_heading") and not bay.has_meta(&"fixed_model") and bay.name != &"StarterCar":
			optional_bays.append(bay)
	optional_bays.shuffle()
	for i in roundi(optional_bays.size() * parking_vacancy_ratio):
		optional_bays[i].free()
	for bay in objects.get_children():
		if bay is VehicleChassis and bay.name != &"StarterCar":
			bay.set_meta(&"curb_parked", true)
		if not bay.has_meta(&"parking_heading"):
			continue
		if OS.has_feature("web") and bay.name != &"StarterCar":
			var bay_rng := RandomNumberGenerator.new()
			bay_rng.seed = rng.randi()
			bay.add_to_group(&"pending_parking_bays")
			var sensor := VisibleOnScreenNotifier2D.new()
			# Load ahead of the camera, including the approach at driving speed.
			sensor.rect = Rect2(-400, -400, 800, 800)
			sensor.screen_entered.connect(_fill_parking_bay.bind(bay, bay_rng), CONNECT_DEFERRED | CONNECT_ONE_SHOT)
			bay.add_child(sensor)
		else:
			_fill_parking_bay(bay, rng)


func _fill_parking_bay(bay: Node2D, rng: RandomNumberGenerator) -> void:
	var fixed_path: String = bay.get_meta(&"fixed_model", "")
	var local_path: String = bay.get_meta(&"local_model", "")
	var vehicle: DrivableVehicle
	if bay.name == &"StarterCar":
		vehicle = preload("res://vehicles/beach_cruiser/BeachCruiser.tscn").instantiate()
	elif not fixed_path.is_empty():
		vehicle = (load(fixed_path) as PackedScene).instantiate()
	elif not local_path.is_empty() and rng.randf() < 0.25 * Traffic.Fleet.natural_weight_scale(local_path):
		vehicle = (load(local_path) as PackedScene).instantiate()
	else:
		vehicle = Traffic.Fleet.create_car(rng, true)
	# Keep the bay's stable scene path for the starter car and saved vehicles.
	if bay.name != &"StarterCar":
		vehicle.set_meta(&"curb_parked", true)
	vehicle.name = bay.name
	vehicle.position = bay.position
	vehicle.heading = bay.get_meta(&"parking_heading")
	var objects := bay.get_parent()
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
	station_service.wallet = arsenal.wallet
	customs_shop.wallet = arsenal.wallet
	customs_shop.registry = vehicle_registry
	paint_shop.wallet = arsenal.wallet
	paint_shop.registry = vehicle_registry
	paint_shop.sale_requested.connect(_sell_vehicle)
	_bank_clock_origin = _clock.hour / 24.0
	bank_delivery.funds.restore(saved.get_value("banks", "funds", {}), _bank_clock_origin)
	_clock.elapsed_days = bank_delivery.funds.now - _bank_clock_origin
	_clock.apply_hour(fposmod(bank_delivery.funds.now, 1.0) * 24.0)
	bank_delivery.funds.reopened.connect(_bank_reopened)
	vehicle_registry.bank_snapshot = bank_delivery.funds.snapshot
	arsenal.wallet.advance_game_time(bank_delivery.funds.now)
	vehicle_registry.calendar_day = floori(bank_delivery.funds.now)
	for address: Vector2 in bank_delivery.funds.reopening:
		_set_bank_closed(address, true)
	_clock.time_advanced.connect(_reopen_shops)
	add_child(vehicle_registry)
	add_child(bank_delivery)
	vehicle_registry.locations_changed.connect(minimap.set_personal_vehicles)
	vehicle_registry.intel_locations_changed.connect(minimap.set_intel_vehicles)
	minimap.setup_garages(vehicle_registry)
	$PlayerPhone.apps.bind_wallet(arsenal.wallet)
	$PlayerPhone.apps.estate.registry = vehicle_registry
	$PlayerPhone.apps.scooter.registry = vehicle_registry
	$PlayerPhone.apps.scooter.vehicle_destination_requested.connect(_vehicle_map_requested)
	vehicle_registry.vehicle_returned.connect($HUD/GarageNotice.present)
	$PlayerPhone.apps.estate.map_requested.connect(_garage_map_requested)
	vehicle_registry.restore(saved)
	$HUD/Settings.interaction.bind_registry(vehicle_registry)
	if not saved.has_section_key("contact", "intro_message") and vehicle_registry.registered_vehicles().is_empty() and not vehicle_registry.tracks(car):
		vehicle_registry.register(car)
	stolen_goods.bag = vehicle_registry.ines_bag
	$HUD/JewelryValue.bind(stolen_goods)
	stolen_goods.treasure_tips = vehicle_registry.treasure_tips
	camera.reset_smoothing()
	camera.force_update_scroll()
	if has_node("SceneryChunks"):
		$SceneryChunks.update_view()
	minimap.set_world_bounds(_map_bounds)
	_setup_intro()
	add_child(taxi)
	taxi.setup(self)
	_order_clock.process_mode = Node.PROCESS_MODE_ALWAYS
	_order_clock.ignore_time_scale = true
	_order_clock.timeout.connect(_check_orders)
	add_child(_order_clock)
	takeaway.setup(self)
	if takeaway.pending() or takeaway.awaiting_pickup():
		_order_clock.start()
		_check_orders(false)
	$PlayerPhone.apps.takeaway.map_requested.connect(_courier_map_requested)
	minimap.toggled.connect(_map_toggled)
	$PlayerPhone.closed.connect(_phone_closed)
	if touch:
		touch.setup(minimap, arsenal.carried)
		touch.action_pressed.connect(_touch_action)
		touch.world_tapped.connect(_inspect_vehicle)
		touch.fire_pressed.connect(_touch_fire)
		touch.cancel_throw_requested.connect(_cancel_touch_throw)
		touch.fire_released.connect(_touch_fire_released)
		touch.aim_released.connect(_touch_aim_released)
		touch.activated.connect(_enable_touch_hud)
		if touch.visible:
			_enable_touch_hud()
	var args := OS.get_cmdline_user_args()
	_update_minimap()
	if OS.has_feature("web") and "--mobile-web-budget" in args:
		JavaScriptBridge.eval("window.keyLentoWorldReady?.()")


func _setup_intro() -> void:
	_contact_place = minimap.places.place_names.find(WhatUp.PLACE)
	if _contact_place < 0:
		return
	_ines_place = minimap.places.place_names.find(Ines.PLACE)
	_elias_place = minimap.places.place_names.find(Ines.ELIAS_PLACE)
	for place_name in vehicle_registry.mapped_contacts:
		var index := minimap.places.place_names.find(place_name)
		if index >= 0:
			minimap.reveal_contact(index)
	if _elias_place >= 0:
		_whatup.elias_preview = minimap.place_preview(_elias_place, Vector2(109, 41))
	for i in minimap.places.locations.size():
		var place := minimap.places.locations[i]
		if Vector2(place.x, place.y) == Elias.BANK_PIN and minimap.places.place_names[i] == Elias.BANK_NAME:
			_elias_bank = i
		elif Vector2(place.x, place.y) == Ines.SHOP_PIN and minimap.places.place_names[i] == Ines.SHOP:
			_ines_shop = i
		elif Vector2(place.x, place.y) == Ines.JEWELER_PIN and minimap.places.place_names[i] == Ines.JEWELER:
			_ines_jeweler = i
	if _ines_jeweler >= 0:
		_whatup.ines_jeweler_preview = minimap.place_preview(_ines_jeweler, Vector2(109, 41))
	if _ines_place >= 0 and _ines_shop >= 0:
		_whatup.ines_preview = minimap.place_preview(_ines_place, Vector2(109, 41))
		_whatup.ines_shop_preview = minimap.place_preview(_ines_shop, Vector2(109, 41))
	if _elias_bank >= 0:
		_whatup.bank_preview = minimap.place_preview(_elias_bank, Vector2(109, 41))
		_whatup.elias_bank_requested.connect(minimap.set_place_destination.bind(_elias_bank))
	_whatup.elias_truck_requested.connect(_pin_elias_truck)
	bank_delivery.mission_target_changed.connect(_sync_elias_truck)
	_whatup.elias_thread_read.connect(vehicle_registry.read_elias_message)
	vehicle_registry.elias_changed.connect(_sync_elias)
	_sync_elias()
	_whatup.ines_thread_read.connect(vehicle_registry.read_ines_message.bind(true))
	_whatup.ines_destination_requested.connect(_pin_ines)
	vehicle_registry.ines_changed.connect(_sync_ines)
	_sync_ines()
	_whatup.status = vehicle_registry.intro_message
	$PlayerPhone.scanner.vehicle_scanned.connect(_scan_for_mateo)
	vehicle_registry.mateo_changed.connect(_sync_mateo)
	_sync_mateo()
	_whatup.map_preview = minimap.place_preview(_contact_place, Vector2(109, 41))
	_whatup.thread_read.connect(_read_contact_thread)
	_whatup.job_pin_requested.connect(_pin_job)
	_whatup.new_unread.connect(_set_intro_status.bind(WhatUp.Status.UNREAD))
	_whatup.destination_requested.connect(_pin_chat_contact.bind(_contact_place))
	minimap.legend.destination_changed.connect(_sync_contact_pin)
	if _whatup.status == WhatUp.Status.PENDING:
		_lobby_door = get_node_or_null("Objects/Neighborhoods/Highway/BayviewHospital1/LobbyEntrance")
		if _lobby_door and player.global_position.distance_to(_lobby_door.global_position) < 40:
			_leaving_hospital = true
			player.global_position = _lobby_door.global_position
			player.facing = CharacterRig.Facing.FRONT
			player.hide()
			_lobby_door.toggle()
		else:
			_deliver_intro()
	elif vehicle_registry.ines_stage == Ines.Stage.PENDING:
		vehicle_registry.set_ines_stage(Ines.Stage.INVITED_UNREAD)


func _advance_discharge(delta: float) -> void:
	if not is_instance_valid(_lobby_door) or player.global_position.distance_to(_lobby_door.global_position) > 40:
		_deliver_intro()
		return
	if _lobby_door.progress < 0.85:
		return
	player.show()
	var before := player.global_position
	player.global_position = before.move_toward($City/PlayerStart.global_position, walk_speed * delta)
	player.advance_walk(before.distance_to(player.global_position))
	if player.global_position == $City/PlayerStart.global_position:
		player.advance_walk(0)
		_deliver_intro()


func _deliver_intro() -> void:
	_leaving_hospital = false
	player.show()
	if is_instance_valid(_lobby_door) and _lobby_door.opened:
		_lobby_door.toggle()
	_lobby_door = null
	_set_intro_status(WhatUp.Status.UNREAD)
	if vehicle_registry.ines_stage == Ines.Stage.PENDING:
		vehicle_registry.set_ines_stage(Ines.Stage.INVITED_UNREAD)
	_whatup.receive_intro()


func _set_intro_status(status: WhatUp.Status) -> void:
	if status == vehicle_registry.intro_message or vehicle_registry.intro_message == WhatUp.Status.MET:
		return
	_whatup.status = status
	$HUD/PhoneButton/Unread.visible = _whatup.has_unread()
	vehicle_registry.intro_message = status
	vehicle_registry.save()
	_whatup.queue_redraw()
	$PlayerPhone.apps.queue_redraw()


func _pin_ines(place: String) -> void:
	match place:
		Ines.PLACE: _pin_chat_contact(_ines_place)
		Ines.SHOP: minimap.set_place_destination(_ines_shop)
		Ines.JEWELER: minimap.set_place_destination(_ines_jeweler)
		Ines.ELIAS_PLACE: _pin_chat_contact(_elias_place)


func _pin_elias_truck() -> void:
	var target := bank_delivery.mission_target()
	if target:
		minimap.track_vehicle(target)
		_sync_contact_pin()


func _sync_elias_truck() -> void:
	var target := bank_delivery.mission_target()
	if minimap.tracked_vehicle != null and minimap.tracked_vehicle != target:
		minimap.mark_vehicle(Vector2.INF)
	_whatup.truck_preview = minimap.world_preview(target.global_position, Vector2(109, 41)) if target else null
	_sync_contact_pin()


func _sync_elias() -> void:
	bank_delivery.sync_elias_stage()
	_sync_elias_truck()
	_whatup.elias_stage = vehicle_registry.elias_stage
	$HUD/PhoneButton/Unread.visible = _whatup.has_unread()
	_whatup.queue_redraw()
	$PlayerPhone.apps.queue_redraw()


func _sync_ines() -> void:
	_whatup.ines_stage = vehicle_registry.ines_stage
	_whatup.elias_referral_read = vehicle_registry.elias_referral_read
	_whatup.ines_carrying = Ines.jewelry_job(vehicle_registry.ines_stage) and stolen_goods.has_delivery()
	$HUD/PhoneButton/Unread.visible = _whatup.has_unread()
	_whatup.queue_redraw()
	$PlayerPhone.apps.queue_redraw()


func _sync_mateo() -> void:
	_whatup.job_stage = vehicle_registry.mateo_stage
	var target := vehicle_registry.mateo_map_vehicle()
	_whatup.job_taken = is_instance_valid(target) and target.has_meta(&"taken_from_curb")
	_whatup.job_preview = minimap.world_preview(target.global_position, Vector2(109, 41)) if is_instance_valid(target) else null
	$HUD/PhoneButton/Unread.visible = _whatup.has_unread()
	_sync_contact_pin()
	$PlayerPhone.apps.queue_redraw()


func _read_contact_thread() -> void:
	if Mateo.unread(vehicle_registry.mateo_stage):
		vehicle_registry.acknowledge_mateo(false)
	if _whatup.status == WhatUp.Status.UNREAD:
		_set_intro_status(WhatUp.Status.READ)


func _pin_job() -> void:
	var target := vehicle_registry.mateo_map_vehicle()
	if is_instance_valid(target):
		minimap.mark_vehicle(target.global_position)
		_sync_contact_pin()
	else:
		minimap.set_place_destination(_contact_place)


func _pin_paint_shop() -> void:
	var best := INF
	var nearest := -1
	for i in minimap.places.locations.size():
		var place := minimap.places.locations[i]
		var at := Vector2(place.x, place.y)
		if minimap.places.icon_labels[int(place.z)] == "喷漆店" and not shop_reopening_days.has(at):
			var distance := car.global_position.distance_squared_to(at)
			if distance < best:
				best = distance
				nearest = i
	if nearest >= 0:
		minimap.set_place_destination(nearest)


func _pin_chat_contact(index: int) -> void:
	if index >= 0 and vehicle_registry.unlock_contact_pin(minimap.places.place_names[index]):
		minimap.reveal_contact(index)
		minimap.set_place_destination(index)


func _sync_contact_pin() -> void:
	_whatup.truck_pinned = is_instance_valid(minimap.tracked_vehicle) and minimap.tracked_vehicle == bank_delivery.mission_target()
	_whatup.bank_pinned = _elias_bank >= 0 and minimap.legend.destination == _elias_bank
	_whatup.elias_pinned = minimap.legend.destination == _elias_place and _elias_place >= 0
	_whatup.ines_pinned = minimap.legend.destination == _ines_place
	_whatup.ines_jeweler_pinned = minimap.legend.destination == _ines_jeweler
	_whatup.ines_shop_pinned = minimap.legend.destination == _ines_shop
	_whatup.pinned = minimap.legend.destination == _contact_place
	var target := vehicle_registry.mateo_map_vehicle()
	_whatup.job_pinned = is_instance_valid(target) and minimap.vehicle_waypoint.is_equal_approx(target.global_position)
	_whatup.queue_redraw()


func _check_player_death() -> void:
	if vitals.health <= 0 and not _death_pending:
		_death_pending = true
		_play_death.call_deferred()


func _play_death() -> void:
	if minimap.expanded:
		minimap.toggle()
	taxi.cancel()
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
	wallet.apply_death_penalty()
	stolen_goods.clear()
	if Ines.jewelry_job(vehicle_registry.ines_stage):
		_sync_ines()
		vehicle_registry.save()
	$Wanted.pending_crimes.clear()
	$Wanted._clear()
	_rider_died = false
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
	if minimap.expanded:
		return
	if not _leaving_hospital and not _held_item and not _player_fallen() and not taxi.passenger():
		super(delta)
	else:
		_reset_gatling()
	_update_minimap()


func _enable_touch_hud() -> void:
	$HUD/MedicineSlots.show_touch_icons()
	grenade_slot.show_touch_icons()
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
	if taxi.passenger():
		touch.set_state(false, "", "", -1, _equipped, ammo_label.text, false, true, interaction_text)
		return
	var fighting := not (_driving or _seated or _held_item or _player_fallen())
	var context := ""
	var vehicle_action := ""
	if _struggle:
		context = "连点"
	elif not _player_fallen() and actions.current == ActionPoses.Action.IDLE:
		if _driving:
			vehicle_action = "下车"
			if not _storage_bay().is_empty():
				context = "存车"
		else:
			context = "起身" if _seated else interaction_text
			if _can_board_nearby and not (_held_item or _seated):
				vehicle_action = "上车"
	var operation := ""
	if _driving and not _struggle and car.has_method("operation_label"):
		operation = car.operation_label()
	var can_accelerate := _driving or (not vitals.exhausted and not _player_fallen())
	var reload_available: bool = fighting and actions.current == ActionPoses.Action.IDLE and (
			(_equipped == REVOLVER and _revolver.strip) if _reload else has_reload_supply())
	touch.set_state(fighting, context, operation, _progress if _struggle else -1.0, _equipped, ammo_label.text, can_accelerate, true, vehicle_action, reload_available,
			fighting and not _struggle and actions.current == ActionPoses.Action.IDLE)


func _cancel_touch_throw() -> void:
	if _shop is BankInterior:
		_shop.safes.put_away_grenade()
	elif not _shop:
		_put_away_grenade()


func _touch_fire_released(canceled: bool) -> void:
	if not _shop and _equipped == Arsenal.GRENADE:
		_release_grenade(_grenade_target, canceled)


func _touch_aim_released() -> void:
	if not _shop:
		_stop_bullet_time()


func _sticky_armed() -> bool:
	if _shop is BankInterior:
		return is_instance_valid((_shop as BankInterior).safes.planted)
	return super()


func _shop_weapons() -> ShopWeapons:
	if _shop is BankInterior:
		return (_shop as BankInterior).robbery
	if _shop is RetailCounter:
		return (_shop as RetailCounter).robbery
	if _shop is JewelryInterior:
		return (_shop as JewelryInterior).security
	return null


func _touch_fire() -> void:
	if _leaving_hospital:
		return
	_reset_gatling()
	if _shop:
		var weapons := _shop_weapons()
		if weapons:
			weapons.fire(weapons.aim_point())
		return
	if not (_driving or _seated or _held_item or _player_fallen()) and actions.current == ActionPoses.Action.IDLE:
		if _equipped == Arsenal.GRENADE:
			_prime_grenade(_aim_target())
		else:
			_try_fire(_aim_target())


func _touch_action(action: StringName) -> void:
	if _shop or _leaving_hospital:
		return
	if action == &"touch_vehicle":
		_touch_board_or_exit()
		_update_touch_hud()
		return
	if action == &"interact_vehicle" and not _struggle:
		if _held_item:
			_use_held_item()
		elif _seated:
			_stand_up()
		elif _driving:
			if _board_lock <= 0:
				_store_in_bay(_storage_bay())
		elif not _player_fallen() and actions.current == ActionPoses.Action.IDLE:
			if not _interact_nearby():
				var nearby := _nearest_vehicle()
				if _vehicle_interaction(nearby) == "抢车" and _board_lock <= 0:
					_board_vehicle(nearby)
				else:
					var seat := _nearest_seat()
					if seat:
						_sit_down(seat)
		_update_touch_hud()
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


func _touch_board_or_exit() -> void:
	if taxi.passenger():
		if taxi.phase == taxi.Phase.ARRIVED:
			taxi.leave()
		return
	if _struggle or _board_lock > 0 or _held_item or _seated or _player_fallen() or actions.current != ActionPoses.Action.IDLE:
		return
	if _driving:
		super._toggle_vehicle()
	elif taxi.can_board():
		taxi.board()
	else:
		var nearby := _nearest_vehicle()
		if nearby and _vehicle_interaction(nearby).is_empty():
			_board_vehicle(nearby)


func _update_minimap() -> void:
	$HUD/WeaponCaseHint.visible = interaction_text == "打开武器箱" and not (minimap.expanded or (touch and touch.visible) or _driving or _seated or _player_fallen() or _struggle)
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
			grenade_slot.visible = not (minimap.expanded or taxi.passenger() or _driving or _seated or _held_item or _player_fallen() or _struggle)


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


func _on_chocobo_footfall(at: Vector2, speed_ratio: float) -> void:
	var steps := CHOCOBO_SOFT_STEPS if _on_footing(at, soft_footing) else CHOCOBO_HARD_STEPS
	chocobo_footsteps.volume_db = lerpf(-31.0, -26.0, speed_ratio)
	_play_mount_step(chocobo_footsteps, steps, at)


func _on_hoof_struck(at: Vector2, pace: float) -> void:
	var steps := SOFT_HOOF if _on_footing(at, soft_footing) else HARD_HOOF
	hoofbeats.pitch_scale = randf_range(0.98, 1.02)
	hoofbeats.volume_db = lerpf(-36.0, -32.0, pace)
	_play_mount_step(hoofbeats, steps, at)


func _play_mount_step(sound: AudioStreamPlayer2D, steps: AudioStream, at: Vector2) -> void:
	if sound.stream != steps:
		sound.stream = steps
	sound.global_position = at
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


func _reachable_shipment_cash() -> Node2D:
	if _driving or _seated or _reload or _aim_held() or _held_item or actions.current != ActionPoses.Action.IDLE:
		return null
	var dropped := DroppedCashCase.nearby(player)
	if dropped:
		return dropped
	for truck: CashTransport in get_tree().get_nodes_in_group(&"cash_transports"):
		if truck.rear_open and truck.cargo_cash > 0 and truck.rear_in_reach(player.global_position):
			return truck
	return null


func _vehicle_interaction(near_car: DrivableVehicle) -> String:
	if not near_car or (taxi.trip and near_car == taxi.trip.car):
		return ""
	if not near_car.stored_garage.is_empty():
		return "取车"
	var trip: Traffic.Trip = traffic.trips.get(near_car)
	return "抢车" if trip and not trip.claimed else ""


func _update_interaction_hint(near_car: DrivableVehicle) -> void:
	var vehicle_interaction := _vehicle_interaction(near_car)
	var taxi_ready := taxi.can_board()
	var ordinary_vehicle := near_car != null and not (taxi.trip and near_car == taxi.trip.car)
	_can_board_nearby = not _held_item and (taxi_ready or (ordinary_vehicle and vehicle_interaction.is_empty()))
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
	if _at_weapon_case():
		_vehicle_key.track(null)
		interaction_text = "打开武器箱"
		return
	if _reachable_shipment_cash():
		_vehicle_key.track(null)
		interaction_text = "拿一捆现金"
		return
	if vehicle_interaction == "取车":
		interaction_text = vehicle_interaction
		return
	var item := _nearest_item()
	if item:
		if _vehicle_key:
			_vehicle_key.track(null)
		interaction_text = "拿起" + item.item_name

		return
	var service := _street_bank_point()
	if service:
		_vehicle_key.track(null)
		interaction_text = "与柜员交谈" if service.is_in_group(&"bank_teller_windows") else "使用 ATM"
		return

	var door := _store_door()
	if door:
		_try_cross_threshold(door)
		_vehicle_key.track(null)
		interaction_text = door.action_label()

		return
	if vehicle_interaction == "抢车":
		interaction_text = vehicle_interaction
		return
	if _vehicle_key:
		_vehicle_key.track(taxi.trip.car if taxi_ready else null)
	interaction_text = "坐下" if _nearest_seat() else ""


func _try_cross_threshold(door: StoreDoor) -> void:
	if door.opened and door.progress == 1.0 and not door.interior_scene.is_empty():
		var feet := door.to_local(player.global_position)
		var forward := touch.movement.y if touch and touch.move_finger >= 0 else Input.get_axis("move_up", "move_down")
		if absf(feet.x) <= door.threshold_half_width and feet.y <= 10 and forward < -0.25:
			_enter_shop.call_deferred(door)


func _storage_bay() -> String:
	var id := vehicle_registry.Garages.bay_at(car.global_position)
	return id if vehicle_registry.deeds.has(id) and not vehicle_registry.parked.has(id) else ""


func _store_in_bay(id: String) -> bool:
	if id.is_empty():
		return false
	var exit := car.exit_position(player, _player_bounds)
	if not exit.is_finite():
		# Narrow bays may leave neither side door accessible.
		exit = vehicle_registry.Garages.properties[id].door + Vector2(0, 40)
		var pose := player.global_transform
		pose.origin = exit
		if player.test_move(pose, Vector2.ZERO, null, 0.1, true):
			return true
	if vehicle_registry.store(car, id):
		_leave_vehicle(exit)
	return true


func _toggle_vehicle() -> bool:
	if _board_lock > 0 or _player_fallen():
		return true
	if _driving and _store_in_bay(_storage_bay()):
		return true
	return super()


func _street_bank_point() -> Marker2D:
	if _driving or _seated or _reload or _aim_held() or actions.current != ActionPoses.Action.IDLE:
		return null
	for point: Marker2D in get_tree().get_nodes_in_group(&"bank_service_points"):
		var offset := player.global_position - point.global_position
		if absf(offset.x) <= 14 and absf(offset.y) <= 14:
			if point.is_in_group(&"bank_teller_windows"):
				var entrance := point.get_node_or_null("../CoveEntrance") as StoreDoor
				if entrance and entrance.closed_for_recovery:
					continue
			return point
	return null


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
	_scan_departure = Vector2.INF
	_curb_departure = Vector2.INF
	if car.has_signal(&"footfall") and car.is_connected(&"footfall", _on_chocobo_footfall):
		car.disconnect(&"footfall", _on_chocobo_footfall)
	if car.has_signal(&"hoof_struck") and car.is_connected(&"hoof_struck", _on_hoof_struck):
		car.disconnect(&"hoof_struck", _on_hoof_struck)
	car.condition.test_protection = false
	$TerrainLighting.driven_vehicle = null
	vehicle_plate.dismiss()
	vehicle_gauges.track(null)
	station_service.track(null)
	customs_shop.track(null)
	paint_shop.track(null)
	super(exit, park_vehicle)
	interaction_text = ""
	_can_board_nearby = false
	_hint_scan_in = 0.0
	if vehicle_registry.tracks(car) or car == vehicle_registry.tracker_delivery:
		vehicle_registry.save()


func _sell_vehicle(vehicle: VehicleChassis, proceeds: int, bay: PaintBay) -> void:
	if not _driving or car != vehicle or _struggle or not bay or not bay.contains_vehicle(vehicle):
		return
	if not vehicle_registry.sell(vehicle, proceeds):
		return
	_leave_vehicle(bay.street_exit())
	traffic.retire_player_vehicle(vehicle)
	vehicle.remove_from_group(&"drivable_vehicles")
	vehicle.queue_free()
	car = null
	_close_shop(bay.global_position)


func _scan_for_mateo(vehicle: VehicleChassis) -> void:
	vehicle_registry.record_scan(vehicle)
	if _driving and not _struggle and car == vehicle:
		_prepare_scanned_drive()


func _prepare_scanned_drive() -> void:
	if Mateo.tracker_job(vehicle_registry.mateo_stage) and car.has_meta(&"mateo_scanned") and car != vehicle_registry.tracker_delivery:
		_scan_departure = car.global_position


func _dress_driver() -> void:
	if not _struggle:
		super()
		_prepare_scanned_drive()


func _board_vehicle(selected: DrivableVehicle, running_engine := false) -> void:
	if _leaving_hospital:
		_deliver_intro()
	if taxi.trip and selected == taxi.trip.car:
		if taxi.can_board():
			taxi.board()
		return
	if selected.condition.wrecked or not vehicle_registry.take_out(selected):
		return
	if chocobo_footsteps and selected.has_signal(&"footfall"):
		selected.connect(&"footfall", _on_chocobo_footfall)
	if hoofbeats and selected.has_signal(&"hoof_struck"):
		selected.connect(&"hoof_struck", _on_hoof_struck)
	selected.condition.test_protection = test_vehicle_protection
	$TerrainLighting.driven_vehicle = selected
	var trip: Traffic.Trip = traffic.trips.get(selected) if traffic else null
	_scan_departure = Vector2.INF
	_curb_departure = Vector2.INF
	if not trip or trip.claimed:
		if trip and trip.parked_by_npc:
			selected.set_meta(&"curb_parked", true)
			trip.parked_by_npc = false
		var parked := selected.has_meta(&"curb_parked") or selected.has_meta(&"placement_order") or selected.has_meta(&"contact_intel")
		if parked and not selected.has_meta(&"taken_from_curb") and not vehicle_registry.owns(selected):
			_curb_departure = selected.get_meta(&"curb_origin", selected.global_position)
			selected.set_meta(&"curb_origin", _curb_departure)
		if _vehicle_key:
			_vehicle_key.track(null)
		super(selected, running_engine)
		if selected == bank_delivery.truck and _driving:
			bank_delivery.truck.report_robbery()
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


func _settings_opened() -> void:
	if touch:
		touch._reset()
	_stop_bullet_time()
	_set_aim_cursor(false)


func start_order_wait() -> float:
	_order_clock.start()
	return Time.get_unix_time_from_system() + ORDER_WAIT_SECONDS


func _check_orders(check_distance := true) -> void:
	var now := Time.get_unix_time_from_system()
	var ride_notice := ""
	if taxi.board_by > 0 and now >= taxi.board_by:
		ride_notice = "打车订单已取消：超时未上车"
	elif check_distance and taxi.left_pickup_area():
		ride_notice = "打车订单已取消：已远离上车点"
	if not ride_notice.is_empty():
		taxi.cancel()
		taxi.refresh_app()

	var delivery_notice := ""
	if takeaway.awaiting_pickup() and now >= float(takeaway.wallet.delivery.pickup_by):
		delivery_notice = "外卖订单已取消：超时未取完"
	elif check_distance and takeaway.left_pickup_area():
		delivery_notice = "外卖订单已取消：已远离取货点"
	if not delivery_notice.is_empty():
		if takeaway.cancel_order():
			var app = $PlayerPhone.apps.takeaway
			if app.is_visible_in_tree():
				if app.page == app.Page.ORDER:
					app.open()
				else:
					app._refresh()
				app.note = delivery_notice
		else:
			delivery_notice = ""
	if taxi.phase not in [taxi.Phase.APPROACH, taxi.Phase.WAIT] and takeaway.order_status().is_empty():
		_order_clock.stop()
	if not ride_notice.is_empty() and not delivery_notice.is_empty():
		$HUD/GarageNotice.present_text("打车和外卖订单均已取消")
	elif not ride_notice.is_empty() or not delivery_notice.is_empty():
		$HUD/GarageNotice.present_text(ride_notice + delivery_notice)


func _open_phone() -> void:
	if _leaving_hospital:
		return
	if taxi.passenger() or _shop or get_tree().paused or not minimap.is_visible_in_tree():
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
	_sync_elias_truck()
	_sync_mateo()
	taxi.refresh_app()
	$PlayerPhone.open($StreetEvening.hour, rig, facing, _driving)


func _phone_closed() -> void:
	if _held_item and _held_item.shows_clock:
		_put_down_item(true)
	$HUD.show()


func _vehicle_map_requested(vehicle: VehicleChassis) -> void:
	if not vehicle.stored_garage.is_empty():
		_garage_map_requested(vehicle.stored_garage, true)
	else:
		$PlayerPhone.closed.connect(minimap.mark_vehicle.bind(vehicle.global_position), CONNECT_ONE_SHOT)
		$PlayerPhone._animate(true)


func _garage_map_requested(id: String, destination: bool) -> void:
	$PlayerPhone.closed.connect(minimap.show_garage.bind(id, destination), CONNECT_ONE_SHOT)
	$PlayerPhone._animate(true)


func _courier_map_requested() -> void:
	$PlayerPhone.closed.connect(minimap.show_courier, CONNECT_ONE_SHOT)
	$PlayerPhone._animate(true)


func _map_toggled() -> void:
	$HUD/WeaponCaseHint.hide()
	if minimap.expanded:
		_reset_gatling()
		_stop_bullet_time()
		_set_aim_cursor(false)
		minimap.bank_labels.clear()
		var funds := bank_delivery.funds
		for address: Vector2 in funds.Routes.DOORS:
			var label := "暂停营业"
			if not funds.reopening.has(address):
				var band := funds.estimate(address)
				label = "$%.1f–%.1f万" % [band.x / 10000.0, band.y / 10000.0]
			minimap.bank_labels[address] = label
	vehicle_registry.update_locations()
	$HUD/PhoneButton.visible = not minimap.expanded
	$HUD/MedicineSlots.visible = not minimap.expanded
	grenade_slot.visible = not minimap.expanded and not (_driving or _seated or _held_item or _player_fallen() or _struggle or taxi.passenger())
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
	var rect := sprite.get_rect()
	if not rect.has_point(pixel):
		return false
	# The compact wheel atlas shares one silhouette for all horizontal phases.
	if sprite.region_enabled and sprite.region_rect.size.x > sprite.texture.get_width():
		var at := Vector2i((pixel - rect.position).floor())
		at.y += sprite.frame_coords.y * int(rect.size.y)
		return sprite.texture.is_pixel_opaque(at.x, at.y)
	return sprite.is_pixel_opaque(pixel)


func _unhandled_input(event: InputEvent) -> void:
	if minimap.expanded or _leaving_hospital:
		return
	if taxi.passenger():
		if taxi.phase == taxi.Phase.ARRIVED and event.is_action_pressed("interact_vehicle"):
			taxi.leave()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("interact_vehicle") and not (_held_item or _seated or _driving or _player_fallen()) and actions.current == ActionPoses.Action.IDLE and taxi.can_board():
		taxi.board()
		get_viewport().set_input_as_handled()
		return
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
			_use_held_item()
			get_viewport().set_input_as_handled()
		return
	if _player_fallen():
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if not (event.button_mask & MOUSE_BUTTON_MASK_RIGHT) and _equipped != Arsenal.STICKY and _inspect_vehicle(event.position):
			get_viewport().set_input_as_handled()
			return
	if event.is_action_pressed("interact_vehicle") and _interact_nearby():
		get_viewport().set_input_as_handled()
		return
	super(event)


func _use_held_item() -> void:
	var door := _store_door()
	if not _held_item.consuming and door and not door.opened and not door.interior_scene.is_empty():
		if not _contact_entry_blocked(door):
			door.toggle()
	elif _held_item.shows_clock:
		_put_down_item(true)
	else:
		_held_item.consuming = true


func _at_weapon_case() -> bool:
	if _driving or _seated or _held_item or _reload or _aim_held() or _held_charge or actions.current != ActionPoses.Action.IDLE:
		return false
	for box: Sprite2D in get_tree().get_nodes_in_group(&"weapon_cases"):
		if box.get_canvas() != player.get_canvas() or not box.is_visible_in_tree():
			continue
		if Rect2(-34, 0, 68, 52).has_point(box.to_local(player.global_position)):
			var garage := box.owner
			if garage and not vehicle_registry.can_enter(garage.name):
				continue
			var parked_car: DrivableVehicle = vehicle_registry.parked.get(String(garage.name)) if garage else null
			if parked_car and parked_car.can_board(player.global_position) and parked_car.door_distance(player.global_position) <= 12.0:
				continue
			var door := garage.get_node_or_null("RollerDoor") as GarageDoor if garage else null
			if not door or door.interior.has_point(door.to_local(player.global_position)):
				return true
	return false


func _interact_nearby() -> bool:
	if _at_weapon_case():
		$HUD/WeaponCaseHint.hide()
		GunCounter.CaseMenu.new().open(self, arsenal, touch)
		return true
	var shipment := _reachable_shipment_cash()
	if shipment:
		if shipment is DroppedCashCase and not shipment.reported:
			shipment.reported = true
			$Wanted.report_cash_truck_robbery(shipment.global_position, [])
		var before := arsenal.wallet.balance
		arsenal.wallet.collect(shipment.take_cash_batch())
		if arsenal.wallet.balance > before:
			bank_delivery.collected_truck_cash(shipment)
		_update_interaction_hint(null)
		return true
	if not _driving and not _seated and actions.current == ActionPoses.Action.IDLE:
		var nearby := _nearest_vehicle()
		if nearby and not nearby.stored_garage.is_empty():
			_board_vehicle(nearby)
			return true
	var item := _nearest_item()
	if item:
		if takeaway.ground_items.has(item):
			takeaway.pick_up(item)
		else:
			_held_item = item
			item.take_in_hand(player)
		_update_interaction_hint(null)
		return true
	var service := _street_bank_point()
	if service:
		BankInterior.Banking.new().open(self, arsenal.wallet, service.is_in_group(&"bank_teller_windows"), touch)
		return true

	var door := _store_door()
	if door:
		if door.opened or not _contact_entry_blocked(door):
			door.toggle()
		_update_interaction_hint(null)
		return true
	return false


func _physics_process(delta: float) -> void:
	if _leaving_hospital:
		_advance_discharge(delta)
		return
	taxi.advance(delta)
	takeaway.advance(delta)
	if minimap.expanded:
		return
	if taxi.passenger():
		vitals.advance(delta, false)
		return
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
	if _curb_departure.is_finite() and _driving and car.global_position.distance_squared_to(_curb_departure) >= 16:
		_curb_departure = Vector2.INF
		if not vehicle_registry.owns(car):
			car.set_meta(&"taken_from_curb", true)
			$Wanted.report_vehicle_theft(car.global_position)
			if vehicle_registry.tracks(car):
				vehicle_registry.save()
			if car == vehicle_registry.mateo_target:
				_pin_paint_shop()
	if _scan_departure.is_finite() and _driving and car.global_position.distance_squared_to(_scan_departure) >= 16:
		_scan_departure = Vector2.INF
		vehicle_registry.record_tracker_drive(car)
		_pin_paint_shop()
	station_service.track(car if _driving else null, delta)
	customs_shop.track(car if _driving else null, delta)
	paint_shop.track(car if _driving else null, delta)
	if _held_item and actions.current == ActionPoses.Action.IDLE and _held_item.advance_hold(player, delta):
		_put_down_item(true)


func _contact_entry_blocked(door: StoreDoor) -> bool:
	if door.is_in_group(&"contact_entrances") and $Wanted.level > 0:
		$HUD/GarageNotice.present_text("先摆脱警星，再来接头。", 74)
		return true
	return false


func _enter_shop(door: StoreDoor) -> void:
	if _shop or _door_fade or _held_charge or get_tree().paused or not is_instance_valid(door) or not door.opened:
		return
	if _contact_entry_blocked(door):
		return
	_fade_through_door(_show_shop.bind(door), _load_interior.bind(door))


func _load_interior(door: StoreDoor) -> void:
	if is_instance_valid(door) and not door.closed_for_recovery:
		_pending_interior = load(door.interior_scene) as PackedScene


func _fade_through_door(switch_location: Callable, prepare := Callable()) -> void:
	_door_fade = DoorFade.instantiate()
	add_child(_door_fade)
	get_tree().paused = true
	var black: ColorRect = _door_fade.get_node("Black")
	var fade := _door_fade.create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	fade.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	fade.tween_property(black, "color:a", 1.0, 0.20)
	if prepare.is_valid():
		fade.tween_callback(prepare)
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


func _collect_ines_cash() -> void:
	if (_shop as RetailCounter).till == _ines_till and Ines.active(vehicle_registry.ines_stage):
		if vehicle_registry.set_ines_stage(Ines.Stage.DONE_UNREAD):
			_ines_till = null


func _show_shop(door: StoreDoor) -> void:
	var interior := _pending_interior
	# Retain only the most recent PackedScene on slow Web clients. A repeat
	# visit reuses its textures but still starts with a fresh instance.
	if not Traffic.AppearanceBudget.limited:
		_pending_interior = null
	if not is_instance_valid(door) or door.closed_for_recovery:
		return
	if not interior or interior.resource_path != door.interior_scene:
		interior = load(door.interior_scene) as PackedScene
	if not interior:
		return
	_shop = interior.instantiate() as ShopInterior
	_shop_door = door
	if _shop is ContactLocation:
		var location := _shop as ContactLocation
		if location.specialty == ContactLocation.ContactSheet.Specialty.LUXURY_CAR:
			location.conversation_started.connect(_set_intro_status.bind(WhatUp.Status.MET), CONNECT_ONE_SHOT)
		elif location.specialty == ContactLocation.ContactSheet.Specialty.JEWELRY and vehicle_registry.ines_stage in [Ines.Stage.INVITED_UNREAD, Ines.Stage.DONE_UNREAD, Ines.Stage.INTEL_UNREAD]:
			location.conversation_started.connect(vehicle_registry.read_ines_message, CONNECT_ONE_SHOT)
		location.registry = vehicle_registry
		location.ledger = stolen_goods
		location.wallet = player.get_node("Wallet")
		location.wanted = $Wanted
		sidearm.hide()
	if _shop is BankInterior:
		(_shop as BankInterior).entrance_name = door.name
		var branch := door.bank_address
		if branch == Elias.BANK_PIN and Elias.active(vehicle_registry.elias_stage):
			var bank := _shop as BankInterior
			bank.proof_job = true
			bank.safes.commit_first_payout = func(balance: int) -> bool:
				return vehicle_registry.set_elias_stage(Elias.Stage.DONE_UNREAD, balance)
		if not _bank_visits.has(branch):
			_bank_visits[branch] = BankInterior.Security.Visit.new()
		(_shop as BankInterior).visit = _bank_visits[branch]
	if _shop is JewelryInterior:
		var jeweler := _shop as JewelryInterior
		if Ines.jewelry_job(vehicle_registry.ines_stage):
			jeweler.display_collected.connect(vehicle_registry.save)
			if door.global_position == Ines.JEWELER_PIN:
				jeweler.station_guard(Vector2(277, 162))
		var record := stolen_goods.visit(door.global_position, jeweler.restock_seconds)
		stolen_goods.place_tipped_treasure(door.interior_scene.get_file().get_basename(), record)
		jeweler.stock = record.stock
		jeweler.visit_record = record
		if jeweler.high_value:
			var sequence := int(record.get("report_sequence", -1))
			jeweler.robbed = sequence >= 0 and ($Wanted.pending_shop_report(sequence) != null or
					($Wanted.level > 0 and $Wanted.shop_report == door.global_position))
		elif (not jeweler.stock.is_empty() or record.has("broken_panes")) and $Wanted.level > 0:
			jeweler.robbed = true
			jeweler.pressure = record.pressure
		jeweler.collected.connect(_collect_jewelry)
	if _shop is RetailCounter:
		var counter := _shop as RetailCounter
		counter.till = _shop_tills.get(door.global_position)
		counter.wallet = player.get_node("Wallet")
		if door.global_position == Ines.SHOP_PIN and Ines.active(vehicle_registry.ines_stage):
			counter.robbery.cash_collected.connect(_collect_ines_cash)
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
	$HUD/GarageNotice.hide()
	$HUD.layer = _shop.layer + 1
	for item in $HUD.get_children():
		if item is CanvasItem and item != touch and item.name not in [&"Cash", &"JewelryValue", &"Vitals", &"MedicineSlots", &"DiscardHint", &"WantedStars"]:
			_street_hud_visibility[item] = item.visible
			item.hide()
	minimap.set_process_unhandled_key_input(false)
	if _shop is RetailCounter or _shop is JewelryInterior or _shop is BankInterior or _shop is ContactLocation:
		if _reload:
			_end_reload()
		_set_aim_cursor(false)
	if _shop is RetailCounter or _shop is BankInterior or _shop is JewelryInterior:
		_keep_shop_street_collisions(door)
	process_mode = Node.PROCESS_MODE_DISABLED
	hide()
	add_child(_shop)
	_shop.visitor.inventory = arsenal
	if _shop is BankInterior and _equipped == Arsenal.STICKY:
		_update_ammo(false)
	_shop.visitor.set_collision_layer_value(30, true) # Indoor loot pickup layer.
	if _shop is RetailCounter:
		_shop_tills[door.global_position] = (_shop as RetailCounter).till
	if _shop_weapons():
		sidearm.reparent(_shop.visitor.grip(CharacterRig.Hand.RIGHT), false)
		sidearm.hide()
	if not (_shop is RetailCounter and (_shop as RetailCounter).till.robbed):
		$Pedestrians.show_customer(door, _shop)
	if _held_item:
		_held_item.transfer_hand(player, _shop.visitor)
		_shop.held_item = _held_item
		_held_item = null
		if _phone_time:
			_phone_time.hide()
	if touch:
		_update_touch_hud()


func _collect_jewelry(label: String, value: int, icon: String, is_cash: bool, premium: bool) -> void:
	if is_cash:
		player.get_node("Wallet").collect(value)
	else:
		var on_job := Ines.jewelry_job(vehicle_registry.ines_stage)
		var for_ines := on_job and _shop_door.global_position == Ines.JEWELER_PIN
		stolen_goods.put(label, value, icon, for_ines)
		if for_ines and not _whatup.ines_carrying:
			_sync_ines()
		var shop_id := _shop.scene_file_path.get_file().get_basename()
		var tipped: bool = stolen_goods.treasure_tips.get(shop_id, "") == icon
		if tipped:
			stolen_goods.treasure_tips.erase(shop_id)
		if tipped and not on_job:
			vehicle_registry.save()
	var jeweler := _shop as JewelryInterior
	jeweler.visit_record.away = 0.0
	if not jeweler.high_value:
		_report_jewelry_robbery(jeweler, premium)


func _report_jewelry_robbery(jeweler: JewelryInterior, premium: bool) -> void:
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
	_fade_through_door(_show_street, _wake_street)


func _wake_street() -> void:
	# The fade still owns the scene-tree pause while street physics reattaches.
	process_mode = Node.PROCESS_MODE_INHERIT


func _show_street() -> void:
	var weapons := _shop_weapons()
	if weapons:
		_reset_gatling()
		weapons.aim_cursor(false)
		sidearm.reparent(player.grip(CharacterRig.Hand.RIGHT), false)
		sidearm.hide()
	if _shop is JewelryInterior:
		stolen_goods.shops[_shop_door.global_position].pressure = (_shop as JewelryInterior).pressure
	if _shop is RetailCounter:
		var counter := _shop as RetailCounter
		if counter.till.robbed:
			_close_shop(_shop_door.global_position)
		elif not counter.till.camera_broken:
			_shop_tills.erase(_shop_door.global_position)
	if _shop is BankInterior:
		bank_delivery.leave_bank()
		(_shop as BankInterior).robbery.remember()
	var exit_door := _shop_door
	if _shop is BankInterior and not _death_pending:
		exit_door = _shop_door.get_parent().get_node(NodePath((_shop as BankInterior).exit_name)) as StoreDoor
		if exit_door != _shop_door:
			player.global_position = exit_door.to_global(exit_door.approach)
			if not exit_door.opened:
				exit_door.toggle()
	if weapons:
		$Wanted.leave_shop_search(_shop, exit_door)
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
	if _equipped == Arsenal.STICKY:
		_update_ammo(false)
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
		car.set_meta(&"taken_from_curb", true)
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
	var counter := _shop as RetailCounter
	if _shop_door.global_position == Ines.SHOP_PIN and Ines.active(vehicle_registry.ines_stage):
		_ines_till = counter.till
	counter.till.report_sequence = $Wanted.report_shop_robbery(_shop_door.global_position, counter.till.camera_broken)


func _close_shop(place: Vector2) -> void:
	if shop_reopening_days.has(place):
		return
	shop_reopening_days[place] = _clock.elapsed_days + 1.0
	minimap.set_shop_closed(place, true)
	shop_closure_changed.emit(place, true)


func close_bank(address: Vector2) -> void:
	if bank_delivery.funds.reopening.has(address):
		return
	bank_delivery.funds.close(address)
	_set_bank_closed(address, true)
	vehicle_registry.save()


func _set_bank_closed(address: Vector2, closed: bool) -> void:
	minimap.set_shop_closed(address, closed)
	shop_closure_changed.emit(address, closed)


func _bank_reopened(address: Vector2) -> void:
	_bank_visits.erase(address)
	_set_bank_closed(address, false)


func _reopen_shops() -> void:
	bank_delivery.funds.advance(_bank_clock_origin + _clock.elapsed_days)
	arsenal.wallet.advance_game_time(bank_delivery.funds.now)
	vehicle_registry.calendar_day = floori(bank_delivery.funds.now)
	if shop_reopening_days.is_empty():
		return
	for place: Vector2 in shop_reopening_days.keys():
		if _clock.elapsed_days < shop_reopening_days[place]:
			continue
		shop_reopening_days.erase(place)
		_shop_tills.erase(place)
		minimap.set_shop_closed(place, false)
		shop_closure_changed.emit(place, false)


func advance_shop_recovery(delta: float) -> void:
	stolen_goods.advance(delta, _shop_door.global_position if _shop_door else Vector2.INF)
	if _shop_tills.is_empty():
		return
	var restored: Array[Vector2] = []
	for place: Vector2 in _shop_tills:
		if _shop_door and place == _shop_door.global_position:
			continue
		var till := _shop_tills[place]
		if till.robbed:
			continue
		till.away_seconds += delta
		if till.away_seconds >= till.REFILL_SECONDS:
			restored.append(place)
	for place in restored:
		_shop_tills.erase(place)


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
