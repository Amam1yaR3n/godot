extends Node

signal locations_changed(positions: PackedVector2Array, unregistered: PackedVector2Array)
signal intel_locations_changed(trucks: PackedVector2Array, luxury: PackedVector2Array)
signal elias_changed
signal ines_changed
signal mateo_changed
signal garages_changed
signal vehicle_returned(vehicle: VehicleChassis, garage: String)

const Elias := preload("res://buildings/bait_charter_shack/rewind/elias_job.gd")
const Ines := preload("res://buildings/side_b_records/ines_job.gd")
const Mateo := preload("res://vehicles/mateo_job.gd")
const Names := preload("res://vehicles/vehicle_names.gd")
const WhatUp := preload("res://ui/phone/whatup.gd")
const Garages := preload("res://vehicles/garage_catalog.gd")
const CashTransport := preload("res://vehicles/cash_truck/cash_truck.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const BodyPaint := preload("res://vehicles/body_paint.gd")
const CloudSave := preload("res://web/cloud_save.gd")
const FIRST_GARAGE_PRICE := 15_000
const GARAGE_PRICE_STEP := 25_000
const DELIVERY_FEE := 50
const SCOOTER_PREMIUM_PRICE := 50000
const DAILY_SERVICES := 3
const SPECIAL_REGISTRATION_PRICE := 1_000_000
enum Specialty { JEWELRY, CASH_TRUCK, LUXURY_CAR }
const PENDING_INTEL := "先办完手上的情报。"
const Routes := preload("res://vehicles/cash_truck/delivery_routes.gd")
const INTEL_PRICE := 10_000
const INTEL_MODELS := [
	"res://vehicles/ducati_superleggera_v4/DucatiSuperleggeraV4.tscn",
	"res://vehicles/kawasaki_ninja_h2_carbon/KawasakiNinjaH2Carbon.tscn",
	"res://vehicles/mv_agusta_superveloce_1000/MVAgustaSuperveloce1000.tscn",
	"res://vehicles/bmw_r18_transcontinental/BMWR18Transcontinental.tscn",
	"res://vehicles/lamborghini_countach/LamborghiniCountach.tscn",
	"res://vehicles/ferrari_f40/FerrariF40.tscn",
	"res://vehicles/pagani_zonda_cinque/PaganiZondaCinque.tscn",
	"res://vehicles/mercedes_g63_6x6/MercedesG636x6.tscn",
	"res://vehicles/mclaren_speedtail/McLarenSpeedtail.tscn",
	"res://vehicles/cadillac_eldorado_biarritz/CadillacEldoradoBiarritz.tscn",
	"res://vehicles/lamborghini_huracan_sterrato/LamborghiniHuracanSterrato.tscn",
	"res://vehicles/bugatti_chiron/BugattiChiron.tscn",
	"res://vehicles/aston_martin_valkyrie/AstonMartinValkyrie.tscn",
	"res://vehicles/ford_gt_gen2/FordGTGen2.tscn",
	"res://vehicles/maserati_mc12/MaseratiMC12.tscn",
	"res://vehicles/lamborghini_sian_fkp37/LamborghiniSianFKP37.tscn",
	"res://vehicles/porsche_918_spyder/Porsche918Spyder.tscn",
	"res://vehicles/yangwang_u9/YangwangU9.tscn",
	"res://vehicles/mitsuoka_orochi/MitsuokaOrochi.tscn",
	"res://vehicles/bentley_bacalar/BentleyBacalar.tscn",
	"res://vehicles/bmw_30_csl_1973/Bmw30Csl1973.tscn",
	"res://vehicles/porsche_911_dakar/Porsche911Dakar.tscn",
]
const GROUP := &"personal_vehicles"

const REWARD_BMW := "res://vehicles/bmw_30_csl_1973/Bmw30Csl1973.tscn"
const SKIP_INTERACTION_VERIFICATION := "debug/interaction_rewards/skip_verification"
const CHECK_IN_CASH := 10_000
var rewards := {}
var _saved_rewards := {}
var wallet: Wallet
var deeds: Array[String] = []
var parked: Dictionary[String, VehicleChassis] = {}
var elias_stage := Elias.Stage.FIRST_MEETING
var _saved_elias_stage := Elias.Stage.FIRST_MEETING
var elias_referral_read := false
var _saved_elias_referral_read := false
var ines_bag := {}
var _saved_ines_bag := {}
var ines_stage := Ines.Stage.PENDING
var _saved_ines_stage := Ines.Stage.PENDING
var mateo_stage := Mateo.Stage.FIRST_MEETING
var _saved_mateo_stage := Mateo.Stage.FIRST_MEETING
var _free_luxury_tip_claimed := false
var _saved_free_luxury_tip_claimed := false
var mateo_target: VehicleChassis
var tracker_delivery: VehicleChassis
var intro_message := WhatUp.Status.PENDING
var mapped_contacts := PackedStringArray()
var _saved_mapped_contacts := PackedStringArray()
var _saved_intro_message := WhatUp.Status.PENDING
var truck_tip_routes: Array[Vector2] = []
var _saved_truck_tip_routes: Array[Vector2] = []
var truck_tip_checkpoint := {}
var _saved_truck_tip_checkpoint := {}
var tipped_truck: CashTransport
var treasure_tips := {}
var _saved_treasure_tips := {}
var _saved_deeds: Array[String] = []
var _saved_delivery := {}
var _saved_medicines := PackedStringArray(["", ""])
var _saved_balance := 0
var _saved_bank := 0
var _saved_membership := {}
var calendar_day := 0
# x is the day of the last redemption (-1 means no membership), y is the number used.
var _scooter_pass := Vector2i(-1, 0)
var _saved_scooter_pass := Vector2i(-1, 0)

var bank_snapshot: Callable
var _saved_bank_funds := {}
var save_path := "user://personal_vehicles.cfg"
# Each live instance retains the path to its original fixed parking placement, if any.
var _vehicles: Dictionary[VehicleChassis, String] = {}
var _locations := PackedVector2Array()
var _unregistered_locations := PackedVector2Array()
var _intel_trucks := PackedVector2Array()
var _intel_luxury := PackedVector2Array()
var _saved: Array = []
var _sample_in := 0.0
var _save_in := 5.0


static func check_in_day(unix_time: float) -> int:
	return floori((unix_time + 8 * 3600) / 86400.0)


func claim_reward_bmw() -> String:
	if rewards.has("bmw"):
		return "宝马已领取"
	var game := get_parent()
	var vehicle := (load(REWARD_BMW) as PackedScene).instantiate() as VehicleChassis
	var near: Vector2 = game.car.global_position if game._driving else game.player.global_position
	var spot: Dictionary = game.traffic.delivery_spot(vehicle, near, _clear_vehicle_footprints())
	if spot.is_empty():
		vehicle.free()
		return "附近没有空位，请到路边再领"
	vehicle.position = game.get_node("Objects").to_local(spot.position)
	vehicle.heading = spot.heading
	vehicle.set_meta(&"reward_bmw", true)
	var changes := {}
	var previous := _outside_registered(vehicle)
	if previous:
		changes[previous] = _bay_move(Garages.CSL)
	game.get_node("Objects").add_child(vehicle, true)
	_attach(vehicle, "", true)
	rewards["bmw"] = true
	deeds.append(Garages.CSL)
	if not _commit(changes, 0):
		deeds.erase(Garages.CSL)
		rewards.erase("bmw")
		_detach(vehicle)
		vehicle.free()
		return "保存失败，请重试"
	return "宝马已送到附近，CSL 车库已解锁"


func claim_reward_gatling() -> String:
	if rewards.has("gatling_ammo"):
		return "加特林已领取"
	var arsenal = get_parent().arsenal
	rewards["gatling_ammo"] = arsenal.GATLING_CAPACITY
	if not save():
		rewards.erase("gatling_ammo")
		return "保存失败，请重试"
	arsenal.collect_gatling()
	return "加特林已加入武器栏" if arsenal.can_equip(arsenal.GATLING) else "加特林已存入武器箱"


static func skip_interaction_verification() -> bool:
	return ProjectSettings.get_setting(SKIP_INTERACTION_VERIFICATION, false)


func check_in_unlocked() -> bool:
	return rewards.has("check_in_day") and not rewards.get("test_check_in", false)


func claim_check_in(follow_verified: bool) -> String:
	var today := check_in_day(Time.get_unix_time_from_system())
	if today <= int(rewards.get("check_in_day", -1)):
		return "今日已签到"
	var unlocked := follow_verified or check_in_unlocked()
	if not unlocked and not skip_interaction_verification():
		return "请先关注作者"
	if wallet.balance > Wallet.MAX_AMOUNT - CHECK_IN_CASH:
		return "钱包余额已达上限"
	var previous := rewards.duplicate()
	rewards["check_in_day"] = today
	if unlocked:
		rewards.erase("test_check_in")
	else:
		rewards["test_check_in"] = true
	if not save(wallet.balance + CHECK_IN_CASH):
		rewards = previous
		return "保存失败，请重试"
	wallet.collect(CHECK_IN_CASH)
	return "签到成功，现金 +$10,000"


func luxury_intel_available() -> bool:
	return mateo_stage >= Mateo.Stage.SOLD_UNREAD


func has_pending_intel(specialty: Specialty) -> bool:
	if specialty == Specialty.JEWELRY:
		return not treasure_tips.is_empty()
	if specialty == Specialty.CASH_TRUCK:
		return not truck_tip_routes.is_empty()
	for vehicle in _vehicles:
		if vehicle.has_meta(&"contact_intel") and not vehicle.condition.wrecked:
			return true
	return false


func intel_price(cash_truck: bool) -> int:
	return INTEL_PRICE if cash_truck or _free_luxury_tip_claimed else 0


func buy_intel(cash_truck: bool) -> String:
	if cash_truck and elias_stage < Elias.Stage.INTEL_UNREAD:
		return "先做完海崖巷那单。" if elias_stage < Elias.Stage.DONE_UNREAD else "跟车那单做完，再来谈情报。"
	if not cash_truck and not luxury_intel_available():
		return "先把第二单的车交了。"
	if has_pending_intel(Specialty.CASH_TRUCK if cash_truck else Specialty.LUXURY_CAR):
		return PENDING_INTEL
	var price := intel_price(cash_truck)
	if not wallet.can_pay(price):
		return "情报费不足。"
	if cash_truck:
		return _buy_truck_tip(price)
	var model: PackedScene = load(INTEL_MODELS.pick_random())
	var vehicle := model.instantiate() as VehicleChassis
	var game := get_parent()
	var clear := _clear_vehicle_footprints()
	var districts: Array = Garages.LISTINGS.values()
	districts.shuffle()
	var spot := {}
	for district: Dictionary in districts:
		spot = game.traffic.delivery_spot(vehicle, district.door, clear)
		if not spot.is_empty():
			break
	if spot.is_empty():
		vehicle.free()
		return "暂时没有可靠的车辆位置。"
	vehicle.position = game.get_node("Objects").to_local(spot.position)
	vehicle.heading = spot.heading
	vehicle.set_meta(&"contact_intel", true)
	game.get_node("Objects").add_child(vehicle, true)
	_attach(vehicle, "", false)
	if price == 0:
		_free_luxury_tip_claimed = true
	if not pay_intel_fee(price):
		if price == 0:
			_free_luxury_tip_claimed = false
		_detach(vehicle)
		vehicle.free()
		return "情报未购入，存档失败。"
	update_locations()
	return "%s的位置已经标在地图上。" % Names.model_name(vehicle)


func _clear_vehicle_footprints() -> Callable:
	# Street physics sleeps during a conversation. Include parked bodies and earlier purchases.
	var occupied: Array[Rect2] = []
	for bay: Node2D in get_tree().get_nodes_in_group(&"pending_parking_bays"):
		occupied.append(Rect2(bay.global_position - Vector2(80, 80), Vector2(160, 160)))
	for other: VehicleChassis in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		if not other.is_queued_for_deletion():
			var footprint: CollisionPolygon2D = other.get_node("Footprint")
			var bounds := Rect2(footprint.global_position, Vector2.ZERO)
			for corner in footprint.polygon:
				bounds = bounds.expand(footprint.to_global(corner))
			occupied.append(bounds.grow(5))
	return func(bounds: Rect2) -> bool:
		for other in occupied:
			if other.intersects(bounds):
				return false
		return true


func _buy_truck_tip(price: int) -> String:
	var service = get_parent().bank_delivery
	var door: Vector2 = service.next_tip_route()
	if not door.is_finite():
		return "这会儿没有运钞车的消息。"
	truck_tip_routes.append(door)
	if not pay_intel_fee(price):
		truck_tip_routes.pop_back()
		return "情报未购入，存档失败。"
	service.dispatch_tip()
	return "运钞车标在地图上了，卸完货这条消息就过期。" if tipped_truck else "下一班车发车时给你标位置，卸完货就过期。"


func mark_truck_tip(vehicle: CashTransport) -> void:
	tipped_truck = vehicle
	set_process(true)
	update_locations()


func finish_truck_tip() -> void:
	if truck_tip_routes.is_empty():
		return
	tipped_truck = null
	truck_tip_checkpoint = {}
	truck_tip_routes.pop_front()
	save()
	update_locations()


func next_garage_price() -> int:
	return wallet.purchase_price(_garage_base_price())


func purchased_garages() -> int:
	return deeds.size() - int(deeds.has(Garages.CSL))


func _garage_base_price() -> int:
	var owned := purchased_garages()
	# Each purchase adds one more $25,000 step to the next increase.
	@warning_ignore("integer_division")
	return FIRST_GARAGE_PRICE + GARAGE_PRICE_STEP * owned * (owned + 1) / 2


func buy_garage(id: String) -> bool:
	if not Garages.LISTINGS.has(id) or deeds.has(id):
		return false
	var price := _garage_base_price()
	if not wallet.can_afford(price):
		return false
	deeds.append(id)
	# Commit the deed and resulting balance together before notifying the HUD.
	if not commit_purchase(price):
		deeds.erase(id)
		return false
	garages_changed.emit()
	return true


func can_enter(id: String) -> bool:
	if not Garages.properties.has(id):
		return true
	if not deeds.has(id):
		return false
	var game := get_parent()
	if not game._driving:
		return true
	return not parked.has(id) or parked[id] == game.car


func store(vehicle: VehicleChassis, id: String) -> bool:
	if vehicle.condition.wrecked or not deeds.has(id) or parked.has(id) or not vehicle.stored_garage.is_empty():
		return false
	if Garages.bay_at(vehicle.global_position) != id:
		return false
	var newly_tracked := not tracks(vehicle)
	if newly_tracked:
		_attach(vehicle, _origin_for(vehicle), false)
	parked[id] = vehicle
	vehicle.stored_garage = id
	if not save():
		parked.erase(id)
		vehicle.stored_garage = ""
		if newly_tracked:
			_detach(vehicle)
		return false
	if newly_tracked:
		get_parent().traffic.retire_player_vehicle(vehicle)
	update_locations()
	garages_changed.emit()
	return true


func take_out(vehicle: VehicleChassis) -> bool:
	var id := vehicle.stored_garage
	if id.is_empty():
		return true
	var other := _outside_registered(vehicle) if owns(vehicle) else null
	var changes := {}
	changes[vehicle] = {"property": ""}
	if other:
		# The car being collected must clear the bay before its replacement arrives.
		var road: Dictionary = get_parent().traffic.delivery_spot(vehicle, get_parent().player.global_position)
		if road.is_empty():
			return false
		changes[vehicle].merge(road)
		changes[other] = _bay_move(id)
	return _commit(changes, 0)


func registered_vehicles() -> Array[VehicleChassis]:
	var result: Array[VehicleChassis] = []
	for vehicle in _vehicles:
		if owns(vehicle):
			result.append(vehicle)
	return result


func capacity() -> int:
	return deeds.size() + 1


func _outside_registered(except: VehicleChassis) -> VehicleChassis:
	for vehicle in _vehicles:
		if vehicle != except and owns(vehicle) and vehicle.stored_garage.is_empty():
			return vehicle
	return null


func _empty_garage() -> String:
	for id in deeds:
		if not parked.has(id):
			return id
	return ""


func trade_block(vehicle: VehicleChassis) -> String:
	var tier := Names.tier(vehicle)
	if tier == Names.Tier.LUXURY and mateo_stage < Mateo.Stage.SOLD_UNREAD:
		return "高级追踪器未解锁"
	if mateo_stage < Mateo.Stage.CLEARED and tier != Names.Tier.ORDINARY:
		return "普通追踪器未解锁" if tier == Names.Tier.ADVANCED else "仅接收普通车辆"
	return ""


func registration_block(vehicle: VehicleChassis) -> String:
	var blocked := trade_block(vehicle)
	if not blocked.is_empty():
		return blocked
	if registered_vehicles().size() >= capacity():
		return "登记名额已满"
	if vehicle.stored_garage.is_empty() and _outside_registered(vehicle) and _empty_garage().is_empty():
		return "请先腾出车位"
	return ""


func _bay_move(id: String) -> Dictionary:
	var entry: Dictionary = Garages.properties[id]
	var bay: Rect2 = entry.bay
	return {"property": id, "position": entry.door + bay.get_center(), "heading": 6}


func rename_vehicle(vehicle: VehicleChassis, nickname: String) -> bool:
	if not owns(vehicle):
		return false
	nickname = nickname.strip_edges().left(18)
	if not save(-1, {vehicle: {"nickname": nickname}}):
		return false
	vehicle.set_meta(&"scooter_nickname", nickname)
	return true


func scooter_member() -> bool:
	return _scooter_pass.x >= 0


func free_services() -> int:
	if not scooter_member():
		return 0
	return DAILY_SERVICES - _scooter_pass.y if _scooter_pass.x == calendar_day else DAILY_SERVICES


func buy_scooter_premium() -> String:
	if scooter_member():
		return "已开通会员"
	if not wallet.can_afford(SCOOTER_PREMIUM_PRICE):
		return "余额不足"
	_scooter_pass = Vector2i(calendar_day, 0)
	if not commit_purchase(SCOOTER_PREMIUM_PRICE):
		_scooter_pass = _saved_scooter_pass
		return "保存失败"
	return ""


func delivery_price(vehicle: VehicleChassis) -> int:
	return wallet.purchase_price(_delivery_base_price(vehicle))


func _delivery_base_price(vehicle: VehicleChassis) -> int:
	if free_services() > 0:
		return 0
	return DELIVERY_FEE + vehicle.condition.repair_price(true)


func deliver(vehicle: VehicleChassis, quote: int) -> String:
	if not is_instance_valid(vehicle) or not owns(vehicle):
		return "车辆未登记"
	var base_price := _delivery_base_price(vehicle)
	if quote != wallet.purchase_price(base_price):
		return "费用已更新"
	if not wallet.can_pay(quote):
		return "余额不足"
	var game := get_parent()
	var road: Dictionary = game.traffic.delivery_spot(vehicle, game.player.global_position)
	if road.is_empty():
		return "附近道路无空位"
	var changes := {}
	var other := _outside_registered(vehicle)
	if other:
		var id := vehicle.stored_garage if not vehicle.stored_garage.is_empty() else _empty_garage()
		if id.is_empty():
			return "请先腾出车位"
		changes[other] = _bay_move(id)
	road["property"] = ""
	road["health"] = vehicle.condition.max_health
	changes[vehicle] = road
	var previous := _scooter_pass
	if quote == 0:
		_scooter_pass = Vector2i(calendar_day, DAILY_SERVICES - free_services() + 1)
	if not _commit(changes, base_price):
		_scooter_pass = previous
		return "保存失败"
	return ""


# Persist both sides of a swap, the repair and the final balance before moving either body.
func _commit(changes: Dictionary, fee: int) -> bool:
	if not commit_purchase(fee, changes):
		return false
	var game := get_parent()
	var dismount: bool = game._driving and changes.has(game.car) and changes[game.car].has("position")
	var exit_point: Vector2 = game.player.global_position
	if dismount:
		var side: Vector2 = game.car.exit_position(game.player, game._player_bounds)
		if side.is_finite():
			exit_point = side
	for vehicle: VehicleChassis in changes:
		if not vehicle.stored_garage.is_empty():
			parked.erase(vehicle.stored_garage)
	for vehicle: VehicleChassis in changes:
		var move: Dictionary = changes[vehicle]
		vehicle.stored_garage = move.get("property", vehicle.stored_garage)
		if not vehicle.stored_garage.is_empty():
			parked[vehicle.stored_garage] = vehicle
		if move.has("position"):
			game.get_node("RoadClearance").cancel_tow_of(vehicle)
			vehicle.park()
			vehicle.global_position = move.position
			vehicle.heading = move.heading
			vehicle.reset_physics_interpolation()
		if move.has("health"):
			vehicle.condition.repair_for_delivery()
	if dismount:
		game._leave_vehicle(exit_point)
	update_locations()
	garages_changed.emit()
	for vehicle: VehicleChassis in changes:
		if changes[vehicle].has("position") and not vehicle.stored_garage.is_empty():
			vehicle_returned.emit(vehicle, vehicle.stored_garage)
	return true


func tracks(vehicle: VehicleChassis) -> bool:
	return _vehicles.has(vehicle)


func owns(vehicle: VehicleChassis) -> bool:
	return tracks(vehicle) and vehicle.is_in_group(GROUP)


func _origin_for(vehicle: VehicleChassis) -> String:
	var game := get_parent()
	return "" if game.traffic.trips.has(vehicle) else str(game.get_path_to(vehicle))


static func eligible(vehicle: VehicleChassis) -> bool:
	return not vehicle.condition.wrecked


static func registration_price(vehicle: VehicleChassis) -> int:
	return SPECIAL_REGISTRATION_PRICE if vehicle.condition.invulnerable else vehicle.condition.insured_value


func register(vehicle: VehicleChassis, fee := 0) -> bool:
	if owns(vehicle) or not eligible(vehicle) or not registration_block(vehicle).is_empty():
		return false
	if vehicle.condition.invulnerable:
		fee = registration_price(vehicle)
	var changes := {}
	var other := _outside_registered(vehicle)
	if other and vehicle.stored_garage.is_empty():
		changes[other] = _bay_move(_empty_garage())
	var already_tracked := tracks(vehicle)
	var tipped := vehicle.has_meta(&"contact_intel")
	if tipped:
		vehicle.remove_meta(&"contact_intel")
	if already_tracked:
		vehicle.add_to_group(GROUP)
	else:
		_attach(vehicle, _origin_for(vehicle), true)
	if not _commit(changes, fee):
		if tipped:
			vehicle.set_meta(&"contact_intel", true)
		if already_tracked:
			vehicle.remove_from_group(GROUP)
		else:
			_detach(vehicle)
		return false
	get_parent().traffic.retire_player_vehicle(vehicle)
	return true


func release(vehicle: VehicleChassis) -> bool:
	if not vehicle.stored_garage.is_empty():
		return false
	if not tracks(vehicle):
		return true
	var registered := owns(vehicle)
	var origin := _vehicles[vehicle]
	_detach(vehicle)
	if not save():
		_attach(vehicle, origin, registered)
		return false
	update_locations()
	return true


func unlock_contact_pin(place: String) -> bool:
	if mapped_contacts.has(place):
		return true
	mapped_contacts.append(place)
	if save():
		return true
	mapped_contacts.remove_at(mapped_contacts.size() - 1)
	return false


func set_elias_stage(next: Elias.Stage, balance := -1) -> bool:
	if next <= elias_stage:
		return false
	var previous := elias_stage
	elias_stage = next
	if not save(balance):
		elias_stage = previous
		return false
	elias_changed.emit()
	return true


func read_elias_message() -> void:
	if Elias.unread(elias_stage):
		set_elias_stage((elias_stage + 1) as Elias.Stage)


func set_ines_stage(next: Ines.Stage, balance := -1) -> bool:
	if next <= ines_stage:
		return false
	var previous := ines_stage
	ines_stage = next
	if not save(balance):
		ines_stage = previous
		return false
	ines_changed.emit()
	return true


func read_ines_message(in_chat := false) -> void:
	var previous_stage := ines_stage
	var previous_read := elias_referral_read
	if in_chat and ines_stage >= Ines.Stage.INTEL_UNREAD:
		elias_referral_read = true
	if Ines.unread(ines_stage):
		ines_stage = (ines_stage + 1) as Ines.Stage
	if ines_stage == previous_stage and elias_referral_read == previous_read:
		return
	if not save():
		ines_stage = previous_stage
		elias_referral_read = previous_read
		return
	ines_changed.emit()


func accept_mateo_job() -> bool:
	if mateo_stage >= Mateo.Stage.RETURN_UNREAD or is_instance_valid(mateo_target):
		return false
	var game := get_parent()
	var bay := game.get_node(Mateo.PARKING) as Marker2D
	var vehicle := (load(Mateo.MODEL) as PackedScene).instantiate() as VehicleChassis
	vehicle.position = bay.position
	vehicle.heading = 0
	vehicle.set_meta(&"curb_parked", true)
	bay.get_parent().add_child(vehicle, true)
	BodyPaint.apply(vehicle, 3)
	mateo_target = vehicle
	_attach(vehicle, "", false)
	var previous := mateo_stage
	mateo_stage = Mateo.Stage.PICKUP_UNREAD
	if not save():
		mateo_stage = previous
		mateo_target = null
		_detach(vehicle)
		vehicle.free()
		return false
	update_locations()
	mateo_changed.emit()
	return true


func acknowledge_mateo(return_visit: bool) -> bool:
	var previous := mateo_stage
	if mateo_stage == Mateo.Stage.PICKUP_UNREAD and not return_visit:
		mateo_stage = Mateo.Stage.PICKUP
	elif mateo_stage in [Mateo.Stage.RETURN_UNREAD, Mateo.Stage.RETURN_READ]:
		mateo_stage = Mateo.Stage.TRACKER_UNREAD if return_visit else Mateo.Stage.RETURN_READ
	elif mateo_stage == Mateo.Stage.TRACKER_UNREAD and not return_visit:
		mateo_stage = Mateo.Stage.TRACKER
	elif mateo_stage == Mateo.Stage.SOLD_UNREAD and not return_visit:
		mateo_stage = Mateo.Stage.SOLD
	else:
		return false
	if not save():
		mateo_stage = previous
		return false
	mateo_changed.emit()
	return true


func record_scan(vehicle: VehicleChassis) -> void:
	if Mateo.tracker_job(mateo_stage) and Names.tier(vehicle) == Names.Tier.ADVANCED and eligible(vehicle):
		vehicle.set_meta(&"mateo_scanned", true)


func record_tracker_drive(vehicle: VehicleChassis) -> void:
	if not Mateo.tracker_job(mateo_stage) or not vehicle.has_meta(&"mateo_scanned"):
		return
	tracker_delivery = vehicle
	vehicle.set_meta(&"mateo_driven", true)
	set_process(true)
	save()


func mateo_map_vehicle() -> VehicleChassis:
	if Mateo.tracker_job(mateo_stage) and is_instance_valid(tracker_delivery) and eligible(tracker_delivery):
		return tracker_delivery
	return mateo_target


func sell(vehicle: VehicleChassis, proceeds: int) -> bool:
	if not eligible(vehicle) or vehicle.condition.invulnerable or not trade_block(vehicle).is_empty():
		return false
	if not vehicle.stored_garage.is_empty() or proceeds != vehicle.sale_price() or wallet.balance > Wallet.MAX_AMOUNT - proceeds:
		return false
	var tracked := tracks(vehicle)
	var registered := owns(vehicle)
	var origin := _vehicles.get(vehicle, "") as String
	var previous := mateo_stage
	var delivered := vehicle == mateo_target and Mateo.awaiting_car(mateo_stage)
	if delivered and not vehicle.has_meta(&"taken_from_curb"):
		return false
	if tracked:
		_detach(vehicle)
	if delivered:
		mateo_target = null
		mateo_stage = Mateo.Stage.RETURN_UNREAD
	elif Mateo.tracker_job(mateo_stage) and vehicle.has_meta(&"mateo_driven") and Names.tier(vehicle) == Names.Tier.ADVANCED:
		mateo_stage = Mateo.Stage.SOLD_UNREAD
	if not save(wallet.balance + proceeds):
		if tracked:
			_attach(vehicle, origin, registered)
		if delivered:
			mateo_target = vehicle
		mateo_stage = previous
		return false
	wallet.collect(proceeds)
	update_locations()
	if mateo_stage != previous:
		tracker_delivery = null
		mateo_changed.emit()
	return true


func _attach(vehicle: VehicleChassis, origin: String, registered: bool) -> void:
	_vehicles[vehicle] = origin
	vehicle.add_to_group(&"retained_vehicles")
	if registered:
		vehicle.add_to_group(GROUP)
	vehicle.condition.destroyed.connect(_wrecked.bind(vehicle))
	set_process(true)


func _detach(vehicle: VehicleChassis) -> void:
	_vehicles.erase(vehicle)
	vehicle.remove_from_group(&"retained_vehicles")
	if vehicle.is_in_group(GROUP):
		vehicle.remove_from_group(GROUP)
	vehicle.condition.destroyed.disconnect(_wrecked.bind(vehicle))
	set_process(not _vehicles.is_empty() or is_instance_valid(tracker_delivery) or not truck_tip_routes.is_empty())


func _wrecked(vehicle: VehicleChassis) -> void:
	if vehicle == mateo_target:
		mateo_target = null
		mateo_changed.emit()
	if not owns(vehicle):
		_detach(vehicle)
	save()
	update_locations()


func load_wallet(target: Wallet) -> ConfigFile:
	var file := ConfigFile.new()
	file.load(save_path)
	_saved_bank_funds = file.get_value("banks", "funds", {})
	_scooter_pass = file.get_value("scooter", "membership", Vector2i(-1, 0))
	_saved_scooter_pass = _scooter_pass
	wallet = target
	wallet.delivery = file.get_value("player", "delivery", {})
	_saved_delivery = wallet.delivery.duplicate(true)
	wallet.restore_medicines(file.get_value("player", "medicines", []))
	_saved_medicines = wallet.medicines.duplicate()
	_saved_balance = file.get_value("estate", "balance", wallet.balance)
	wallet.balance = _saved_balance
	_saved_bank = file.get_value("estate", "bank_balance", 0)
	wallet.bank_balance = _saved_bank
	_saved_membership = file.get_value("buckme", "membership", {})
	wallet.restore_membership(_saved_membership, _saved_bank_funds.get("time", 0.0))
	wallet.persist_transfer = _save_transfer
	return file


func restore(file: ConfigFile) -> void:
	rewards = file.get_value("interaction", "rewards", {})
	_saved_rewards = rewards.duplicate()
	if rewards.has("gatling_ammo"):
		var arsenal = get_parent().arsenal
		arsenal.collect_gatling(rewards.gatling_ammo)
	set_process(false)
	wallet.balance_changed.connect(_balance_changed)
	wallet.bank_changed.connect(_bank_changed)
	add_to_group(&"garage_registry")
	mapped_contacts = file.get_value("contact", "mapped_contacts", PackedStringArray())
	_saved_mapped_contacts = mapped_contacts.duplicate()
	ines_stage = file.get_value("contact", "ines_job", Ines.Stage.PENDING)
	_saved_ines_stage = ines_stage
	elias_stage = file.get_value("contact", "elias_job", Elias.Stage.FIRST_MEETING)
	_saved_elias_stage = elias_stage
	elias_referral_read = file.get_value("contact", "elias_referral_read", false)
	_saved_elias_referral_read = elias_referral_read
	ines_bag = file.get_value("contact", "ines_bag", {})
	_saved_ines_bag = ines_bag.duplicate(true)
	if ines_stage == Ines.Stage.DONE and not file.has_section_key("contact", "ines_bag"):
		ines_stage = Ines.Stage.DONE_UNREAD
	mateo_stage = file.get_value("contact", "mateo_job", Mateo.Stage.FIRST_MEETING)
	_saved_mateo_stage = mateo_stage
	_free_luxury_tip_claimed = file.get_value("contact", "free_luxury_tip_claimed", false)
	_saved_free_luxury_tip_claimed = _free_luxury_tip_claimed
	if mateo_stage == Mateo.Stage.CLEARED:
		mateo_stage = Mateo.Stage.TRACKER_UNREAD
	intro_message = file.get_value("contact", "intro_message", WhatUp.Status.PENDING)
	_saved_intro_message = intro_message
	truck_tip_checkpoint = file.get_value("contact", "truck_tip_checkpoint", {})
	_saved_truck_tip_checkpoint = truck_tip_checkpoint
	truck_tip_routes.assign(file.get_value("contact", "truck_tip_routes", []))
	_saved_truck_tip_routes = truck_tip_routes.duplicate()
	treasure_tips = file.get_value("contact", "treasures", {})
	_saved_treasure_tips = treasure_tips.duplicate()
	deeds.assign(file.get_value("estate", "deeds", []))
	_saved_deeds = deeds.duplicate()
	var game := get_parent()
	var migrated := false
	var active: VehicleChassis
	if rewards.has("bmw") != deeds.has(Garages.CSL):
		if rewards.has("bmw"):
			deeds.append(Garages.CSL)
		else:
			deeds.erase(Garages.CSL)
		migrated = true
	for record: Dictionary in file.get_value("garage", "vehicles", []):
		var path: String = record.scene
		if not ResourceLoader.exists(path, "PackedScene"):
			continue
		var old_tip: bool = record.get("contact_intel", false)
		if old_tip and path == "res://vehicles/cash_truck/CashTruck.tscn":
			migrated = true
			old_tip = false
			# Older contacts issued parked trucks. Carry unused purchases into dispatch order.
			if not record.get("registered", false) and str(record.get("property", "")).is_empty() and not record.get("rear_open", false) and not record.get("taken_from_curb", false) and record.health > 0:
				truck_tip_routes.append(Routes.CITY)
				continue
		var origin: String = record.origin
		var vehicle: VehicleChassis
		var bay_name := &""
		if not origin.is_empty():
			var source: Node = game.get_node_or_null(NodePath(origin))
			if source and source.is_in_group(&"pending_parking_bays"):
				# The save already identifies the car that occupied this bay.
				bay_name = source.name
				source.free()
			else:
				vehicle = source as VehicleChassis
			if vehicle and (vehicle.scene_file_path != path or (record.paint < 0 and vehicle.has_meta(&"paint_color"))):
				# Random parking bays roll a fresh model on every launch.
				vehicle.free()
				vehicle = null
		if not vehicle:
			vehicle = (load(path) as PackedScene).instantiate() as VehicleChassis
			if bay_name != &"":
				vehicle.name = bay_name
				vehicle.set_meta(&"curb_parked", true)
			game.get_node("Objects").add_child(vehicle)
		vehicle.global_position = record.position
		vehicle.heading = record.heading
		vehicle.fuel_fraction = record.fuel
		vehicle.set_meta(&"scooter_nickname", record.get("nickname", ""))
		var levels: Variant = record.get("upgrade_levels")
		if levels is Vector4i:
			vehicle.upgrade_levels = levels
		elif levels is Vector3i:
			vehicle.upgrade_levels = Vector4i(levels.x, levels.y, levels.z, 0)
		else:
			# Older saves used one installed bit per part.
			var parts := int(record.get("performance_parts", 0))
			vehicle.upgrade_levels = Vector4i(parts & 1, (parts >> 1) & 1, (parts >> 2) & 1, 0)
		vehicle.condition.restore(record.health)
		if vehicle is CashTransport:
			vehicle.cargo_cash = record.get("cargo_cash", 0)
			vehicle.rear_open = record.get("rear_open", false)
			vehicle.robbery_reported = record.get("robbery_reported", false)
			vehicle.refresh_hold()
		if record.paint >= 0 and record.paint < BodyPaint.COLORS.size():
			BodyPaint.apply(vehicle, record.paint)
		if record.get("mateo_target", false) and Mateo.awaiting_car(mateo_stage) and not vehicle.condition.wrecked:
			mateo_target = vehicle
			vehicle.set_meta(&"curb_parked", true)
		if record.get("reward_bmw", false):
			vehicle.set_meta(&"reward_bmw", true)
		if record.get("taken_from_curb", false):
			vehicle.set_meta(&"taken_from_curb", true)
		if old_tip and not record.get("registered", true) and not vehicle.condition.wrecked:
			vehicle.set_meta(&"contact_intel", true)
		if Mateo.tracker_job(mateo_stage) and record.get("mateo_scanned", false):
			vehicle.set_meta(&"mateo_scanned", true)
			if record.get("mateo_driven", false):
				vehicle.set_meta(&"mateo_driven", true)
				if record.get("last_delivery", false):
					tracker_delivery = vehicle
			if record.get("delivery_only", false):
				tracker_delivery = vehicle
				vehicle.set_meta(&"delivery_origin", origin)
				set_process(true)
				continue
		_attach(vehicle, origin, record.get("registered", true))
		var id: String = record.get("property", "")
		if Garages.properties.has(id) and deeds.has(id) and not parked.has(id):
			# A short relocation may still leave the old position inside the new bay,
			# but put the wheels through a guide or across the shutter.
			if record.get("garage_door") != Garages.properties[id].door or Garages.bay_at(vehicle.global_position) != id:
				var move := _bay_move(id)
				vehicle.global_position = move.position
				vehicle.heading = move.heading
				migrated = true
			vehicle.stored_garage = id
			parked[id] = vehicle
		else:
			# A pre-property save can contain a car behind a now locked shutter.
			var bay := Garages.bay_at(vehicle.global_position)
			if not bay.is_empty() and not deeds.has(bay):
				vehicle.global_position = Garages.properties[bay].door + Vector2(0, 65)
			# Older BMW claims left the previous personal vehicle outside as well.
			if vehicle.has_meta(&"reward_bmw") and owns(vehicle):
				active = vehicle
	# Older saves could have several active registrations and no garage deeds.
	# Preserve every vehicle and its finish, even when a registration exceeds capacity.
	var registration_refund := 0
	for vehicle in registered_vehicles():
		if not vehicle.stored_garage.is_empty() or vehicle == active:
			continue
		if not active:
			active = vehicle
			continue
		migrated = true
		var garage := _empty_garage()
		if garage.is_empty():
			vehicle.remove_from_group(GROUP)
			registration_refund += registration_price(vehicle)
		else:
			var move := _bay_move(garage)
			vehicle.global_position = move.position
			vehicle.heading = move.heading
			vehicle.stored_garage = garage
			parked[garage] = vehicle
	if migrated:
		wallet.collect(registration_refund)
		save()
	else:
		_saved = _records()
	garages_changed.emit()
	update_locations()


func _records(changes := {}) -> Array:
	var records := []
	var vehicles := _vehicles.keys()
	# Keep the carried delivery across reloads without registering it or retaining passing traffic.
	if Mateo.tracker_job(mateo_stage) and is_instance_valid(tracker_delivery) and eligible(tracker_delivery) and not tracks(tracker_delivery):
		vehicles.append(tracker_delivery)
	for vehicle: VehicleChassis in vehicles:
		var record := {
			"scene": vehicle.scene_file_path, "origin": _vehicles.get(vehicle, ""),
			"nickname": vehicle.get_meta(&"scooter_nickname", ""),
			"position": vehicle.global_position, "heading": vehicle.heading,
			"fuel": vehicle.fuel_fraction, "health": vehicle.condition.health,
			"upgrade_levels": vehicle.upgrade_levels,
			"property": vehicle.stored_garage, "registered": owns(vehicle),
			"paint": vehicle.get_meta(&"paint_color", -1),
		}
		if Mateo.tracker_job(mateo_stage) and vehicle.has_meta(&"mateo_scanned"):
			record["mateo_scanned"] = true
			record["mateo_driven"] = vehicle.has_meta(&"mateo_driven")
			if vehicle == tracker_delivery:
				record["last_delivery"] = true
			if not tracks(vehicle):
				record["delivery_only"] = true
				record["origin"] = vehicle.get_meta(&"delivery_origin", _origin_for(vehicle))
		if vehicle.has_meta(&"reward_bmw"):
			record["reward_bmw"] = true
		if vehicle == mateo_target:
			record["mateo_target"] = true
		if vehicle.has_meta(&"taken_from_curb"):
			record["taken_from_curb"] = true
		if vehicle.has_meta(&"contact_intel"):
			record["contact_intel"] = true
		if vehicle is CashTransport:
			record["cargo_cash"] = vehicle.cargo_cash
			record["rear_open"] = vehicle.rear_open
			record["robbery_reported"] = vehicle.robbery_reported
		if changes.has(vehicle):
			record.merge(changes[vehicle], true)
		if Garages.properties.has(record.property):
			record["garage_door"] = Garages.properties[record.property].door
		records.append(record)
	return records


func _balance_changed(balance: int) -> void:
	# Batch small cash pickups with normal autosaves. Purchases commit immediately.
	if balance < _saved_balance:
		save()
	elif balance != _saved_balance:
		set_process(true)


func _bank_changed(amount: int) -> void:
	if amount != _saved_bank and not save():
		set_process(true)


func _save_transfer(cash: int, bank: int, changes := {}) -> bool:
	return save(cash, changes, bank)


func pay_intel_fee(price: int) -> bool:
	return save() if price == 0 else wallet.spend(price, _save_transfer, Wallet.Charge.FEE)


func commit_purchase(price: int, changes := {}) -> bool:
	if price == 0:
		return save(-1, changes)
	return wallet.spend(price, _save_transfer.bind(changes))


func save(balance := -1, changes := {}, bank := -1, checkpoint_clock := false, cloud := true) -> bool:
	if not is_instance_valid(wallet):
		return true
	if balance < 0:
		balance = wallet.balance
	if bank < 0:
		bank = wallet.bank_balance
	var membership := wallet.membership_snapshot()
	var records := _records(changes)
	var funds: Dictionary = bank_snapshot.call() if bank_snapshot.is_valid() else _saved_bank_funds
	var time: float = funds.get("time", 0.0)
	# Only writing the clock on hourly checkpoints avoids a disk write on every drive autosave.
	if not checkpoint_clock and absf(time - float(_saved_bank_funds.get("time", 0.0))) < 1.0 / 24.0 and funds.has("time"):
		funds["time"] = _saved_bank_funds.get("time", 0.0)
	var cargo := ines_bag if Ines.jewelry_job(ines_stage) else {}
	if is_instance_valid(tipped_truck):
		truck_tip_checkpoint = get_parent().bank_delivery.tip_checkpoint()
	if rewards.has("gatling_ammo"):
		var arsenal = get_parent().arsenal
		if arsenal.owned.has(arsenal.GATLING):
			rewards.gatling_ammo = arsenal.loaded[arsenal.GATLING]
	if wallet.delivery == _saved_delivery and rewards == _saved_rewards and mapped_contacts == _saved_mapped_contacts and wallet.medicines == _saved_medicines and truck_tip_checkpoint == _saved_truck_tip_checkpoint and truck_tip_routes == _saved_truck_tip_routes and elias_stage == _saved_elias_stage and elias_referral_read == _saved_elias_referral_read and cargo == _saved_ines_bag and ines_stage == _saved_ines_stage and _free_luxury_tip_claimed == _saved_free_luxury_tip_claimed and membership == _saved_membership and mateo_stage == _saved_mateo_stage and intro_message == _saved_intro_message and _scooter_pass == _saved_scooter_pass and funds == _saved_bank_funds and treasure_tips == _saved_treasure_tips and records == _saved and deeds == _saved_deeds and balance == _saved_balance and bank == _saved_bank:
		return true
	if funds.has("time"):
		funds["time"] = time
	var file := ConfigFile.new()
	file.set_value("interaction", "rewards", rewards)
	file.set_value("player", "delivery", wallet.delivery)
	file.set_value("player", "medicines", wallet.medicines)
	file.set_value("banks", "funds", funds)
	file.set_value("buckme", "membership", membership)
	file.set_value("scooter", "membership", _scooter_pass)
	file.set_value("contact", "ines_job", ines_stage)
	file.set_value("contact", "ines_bag", cargo)
	file.set_value("contact", "elias_job", elias_stage)
	file.set_value("contact", "elias_referral_read", elias_referral_read)
	file.set_value("contact", "mateo_job", mateo_stage)
	file.set_value("contact", "free_luxury_tip_claimed", _free_luxury_tip_claimed)
	file.set_value("contact", "intro_message", intro_message)
	file.set_value("contact", "mapped_contacts", mapped_contacts)
	file.set_value("contact", "treasures", treasure_tips)
	file.set_value("contact", "truck_tip_routes", truck_tip_routes)
	file.set_value("contact", "truck_tip_checkpoint", truck_tip_checkpoint)
	file.set_value("garage", "vehicles", records)
	file.set_value("estate", "deeds", deeds)
	file.set_value("estate", "balance", balance)
	file.set_value("estate", "bank_balance", bank)
	var temporary := save_path + ".tmp"
	var error := file.save(temporary)
	if error == OK:
		error = DirAccess.rename_absolute(temporary, save_path)
	if error != OK:
		push_error("Could not save registered vehicles (%s)" % error_string(error))
		return false
	_saved_rewards = rewards.duplicate()
	_saved_delivery = wallet.delivery.duplicate(true)
	_saved_medicines = wallet.medicines.duplicate()
	_saved_bank_funds = funds
	_saved_membership = membership
	_saved_ines_stage = ines_stage
	_saved_ines_bag = cargo.duplicate(true)
	_saved_elias_stage = elias_stage
	_saved_elias_referral_read = elias_referral_read
	_saved_mateo_stage = mateo_stage
	_saved_free_luxury_tip_claimed = _free_luxury_tip_claimed
	_saved_intro_message = intro_message
	_saved_mapped_contacts = mapped_contacts.duplicate()
	_saved_scooter_pass = _scooter_pass
	_saved = records
	_saved_treasure_tips = treasure_tips.duplicate()
	_saved_truck_tip_routes = truck_tip_routes.duplicate()
	_saved_truck_tip_checkpoint = truck_tip_checkpoint
	_saved_deeds = deeds.duplicate()
	_saved_balance = balance
	_saved_bank = bank
	if cloud:
		CloudSave.push_file(save_path)
	return true


func _process(delta: float) -> void:
	_sample_in -= delta
	if _sample_in <= 0:
		_sample_in = 0.15
		update_locations()
	_save_in -= delta
	if _save_in <= 0:
		_save_in = 5.0
		if save(-1, {}, -1, false, false) and _vehicles.is_empty() and not is_instance_valid(tracker_delivery) and truck_tip_routes.is_empty():
			set_process(false)


func update_locations() -> void:
	var positions := PackedVector2Array()
	var unregistered := PackedVector2Array()
	var trucks := PackedVector2Array()
	var luxury := PackedVector2Array()
	if is_instance_valid(tipped_truck):
		trucks.append(tipped_truck.global_position)
	for vehicle in _vehicles:
		if vehicle.has_meta(&"contact_intel") and not vehicle.condition.wrecked:
			luxury.append(vehicle.global_position)
			continue
		if not vehicle.stored_garage.is_empty():
			continue
		if owns(vehicle):
			positions.append(vehicle.global_position)
		else:
			unregistered.append(vehicle.global_position)
	if trucks != _intel_trucks or luxury != _intel_luxury:
		_intel_trucks = trucks
		_intel_luxury = luxury
		intel_locations_changed.emit(trucks, luxury)
	if positions != _locations or unregistered != _unregistered_locations:
		_locations = positions
		_unregistered_locations = unregistered
		locations_changed.emit(positions, unregistered)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		save(-1, {}, -1, true)
		CloudSave.push_file(save_path)


func _exit_tree() -> void:
	save(-1, {}, -1, true)
	CloudSave.push_file(save_path)
