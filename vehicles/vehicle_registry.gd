extends Node

signal locations_changed(positions: PackedVector2Array, unregistered: PackedVector2Array)
signal garages_changed
signal vehicle_returned(vehicle: VehicleChassis, garage: String)

const Garages := preload("res://vehicles/garage_catalog.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const BodyPaint := preload("res://vehicles/body_paint.gd")
const DELIVERY_FEE := 50
const GROUP := &"personal_vehicles"

var wallet: Wallet
var deeds: Array[String] = []
var parked: Dictionary[String, VehicleChassis] = {}
var _saved_deeds: Array[String] = []
var _saved_balance := 0

var save_path := "user://personal_vehicles.cfg"
# Each live instance retains the path to its original fixed parking placement, if any.
var _vehicles: Dictionary[VehicleChassis, String] = {}
var _locations := PackedVector2Array()
var _unregistered_locations := PackedVector2Array()
var _saved: Array = []
var _sample_in := 0.0
var _save_in := 5.0


func buy_garage(id: String) -> bool:
	if not Garages.LISTINGS.has(id) or deeds.has(id):
		return false
	var price: int = Garages.LISTINGS[id].price
	if wallet.balance < price:
		return false
	deeds.append(id)
	# Commit the deed and resulting balance together before notifying the HUD.
	if not save(wallet.balance - price):
		deeds.erase(id)
		return false
	wallet.spend(price)
	garages_changed.emit()
	return true


func can_enter(id: String) -> bool:
	if not Garages.LISTINGS.has(id):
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


func registration_block(vehicle: VehicleChassis) -> String:
	if registered_vehicles().size() >= capacity():
		return "登记名额已满"
	if vehicle.stored_garage.is_empty() and _outside_registered(vehicle) and _empty_garage().is_empty():
		return "请先腾出车位"
	return ""


func _bay_move(id: String) -> Dictionary:
	var entry: Dictionary = Garages.LISTINGS[id]
	var bay: Rect2 = entry.bay
	return {"property": id, "position": entry.door + bay.get_center(), "heading": 6}


func delivery_price(vehicle: VehicleChassis) -> int:
	return DELIVERY_FEE + vehicle.condition.repair_price(true)


func deliver(vehicle: VehicleChassis, quote: int) -> String:
	if not is_instance_valid(vehicle) or not owns(vehicle):
		return "车辆未登记"
	if quote != delivery_price(vehicle):
		return "费用已更新"
	if wallet.balance < quote:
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
	return "" if _commit(changes, quote) else "保存失败"


# Persist both sides of a swap, the repair and the final balance before moving either body.
func _commit(changes: Dictionary, fee: int) -> bool:
	if fee > wallet.balance or not save(wallet.balance - fee, changes):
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
	if fee > 0:
		wallet.spend(fee)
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
	return not vehicle.condition.invulnerable and not vehicle.condition.wrecked


func register(vehicle: VehicleChassis, fee := 0) -> bool:
	if owns(vehicle) or not eligible(vehicle) or not registration_block(vehicle).is_empty():
		return false
	var changes := {}
	var other := _outside_registered(vehicle)
	if other and vehicle.stored_garage.is_empty():
		changes[other] = _bay_move(_empty_garage())
	var already_tracked := tracks(vehicle)
	if already_tracked:
		vehicle.add_to_group(GROUP)
	else:
		_attach(vehicle, _origin_for(vehicle), true)
	if not _commit(changes, fee):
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
	set_process(not _vehicles.is_empty())


func _wrecked(vehicle: VehicleChassis) -> void:
	if not owns(vehicle):
		_detach(vehicle)
	save()
	update_locations()


func load_wallet(target: Wallet) -> ConfigFile:
	var file := ConfigFile.new()
	file.load(save_path)
	wallet = target
	_saved_balance = file.get_value("estate", "balance", wallet.balance)
	wallet.balance = _saved_balance
	return file


func restore(file: ConfigFile) -> void:
	set_process(false)
	wallet.balance_changed.connect(_balance_changed)
	add_to_group(&"garage_registry")
	deeds.assign(file.get_value("estate", "deeds", []))
	_saved_deeds = deeds.duplicate()
	var game := get_parent()
	for record: Dictionary in file.get_value("garage", "vehicles", []):
		var path: String = record.scene
		if not ResourceLoader.exists(path, "PackedScene"):
			continue
		var origin: String = record.origin
		var vehicle: VehicleChassis
		if not origin.is_empty():
			vehicle = game.get_node_or_null(NodePath(origin)) as VehicleChassis
			if vehicle and (vehicle.scene_file_path != path or (record.paint < 0 and vehicle.has_meta(&"paint_color"))):
				# Random parking bays roll a fresh model on every launch.
				vehicle.free()
				vehicle = null
		if not vehicle:
			vehicle = (load(path) as PackedScene).instantiate() as VehicleChassis
			game.get_node("Objects").add_child(vehicle)
		vehicle.global_position = record.position
		vehicle.heading = record.heading
		vehicle.fuel_fraction = record.fuel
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
		if record.paint >= 0 and record.paint < BodyPaint.COLORS.size():
			BodyPaint.apply(vehicle, record.paint)
		_attach(vehicle, origin, record.get("registered", true))
		var id: String = record.get("property", "")
		if deeds.has(id) and not parked.has(id):
			vehicle.stored_garage = id
			parked[id] = vehicle
		else:
			# A pre-property save can contain a car behind a now locked shutter.
			var bay := Garages.bay_at(vehicle.global_position)
			if not bay.is_empty() and not deeds.has(bay):
				vehicle.global_position = Garages.LISTINGS[bay].door + Vector2(0, 65)
	# Older saves could have several active registrations and no garage deeds.
	# Preserve every vehicle and its finish, even when a registration exceeds capacity.
	var active: VehicleChassis
	var migrated := false
	var registration_refund := 0
	for vehicle in registered_vehicles():
		if not vehicle.stored_garage.is_empty():
			continue
		if not active:
			active = vehicle
			continue
		migrated = true
		var garage := _empty_garage()
		if garage.is_empty():
			vehicle.remove_from_group(GROUP)
			registration_refund += vehicle.condition.insured_value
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
	for vehicle in _vehicles:
		var record := {
			"scene": vehicle.scene_file_path, "origin": _vehicles[vehicle],
			"position": vehicle.global_position, "heading": vehicle.heading,
			"fuel": vehicle.fuel_fraction, "health": vehicle.condition.health,
			"upgrade_levels": vehicle.upgrade_levels,
			"property": vehicle.stored_garage, "registered": owns(vehicle),
			"paint": vehicle.get_meta(&"paint_color", -1),
		}
		if changes.has(vehicle):
			record.merge(changes[vehicle], true)
		records.append(record)
	return records


func _balance_changed(balance: int) -> void:
	# Batch small cash pickups with normal autosaves. Purchases commit immediately.
	if balance < _saved_balance:
		save()
	elif balance != _saved_balance:
		set_process(true)


func save(balance := -1, changes := {}) -> bool:
	if not is_instance_valid(wallet):
		return true
	if balance < 0:
		balance = wallet.balance
	var records := _records(changes)
	if records == _saved and deeds == _saved_deeds and balance == _saved_balance:
		return true
	var file := ConfigFile.new()
	file.set_value("garage", "vehicles", records)
	file.set_value("estate", "deeds", deeds)
	file.set_value("estate", "balance", balance)
	var temporary := save_path + ".tmp"
	var error := file.save(temporary)
	if error == OK:
		error = DirAccess.rename_absolute(temporary, save_path)
	if error != OK:
		push_error("Could not save registered vehicles (%s)" % error_string(error))
		return false
	_saved = records
	_saved_deeds = deeds.duplicate()
	_saved_balance = balance
	return true


func _process(delta: float) -> void:
	_sample_in -= delta
	if _sample_in <= 0:
		_sample_in = 0.15
		update_locations()
	_save_in -= delta
	if _save_in <= 0:
		_save_in = 5.0
		if save() and _vehicles.is_empty():
			set_process(false)


func update_locations() -> void:
	var positions := PackedVector2Array()
	var unregistered := PackedVector2Array()
	for vehicle in _vehicles:
		if not vehicle.stored_garage.is_empty():
			continue
		if owns(vehicle):
			positions.append(vehicle.global_position)
		else:
			unregistered.append(vehicle.global_position)
	if positions != _locations or unregistered != _unregistered_locations:
		_locations = positions
		_unregistered_locations = unregistered
		locations_changed.emit(positions, unregistered)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		save()


func _exit_tree() -> void:
	save()
