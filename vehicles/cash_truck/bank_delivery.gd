extends Node
## One manifest owns the truck, its destination, the escort and the deposit until the crew returns.
signal mission_target_changed
const Elias := preload("res://buildings/bait_charter_shack/rewind/elias_job.gd")
const TRUCK_PATH := "res://vehicles/cash_truck/CashTruck.tscn"
const DroppedCase := preload("res://vehicles/cash_truck/dropped_case.gd")
const Crew := preload("res://vehicles/cash_truck/delivery_crew.gd")
enum Phase { WAIT, INBOUND, WALK_IN, UNLOCK, ENTER_VAULT, DEPOSIT, EXIT_VAULT, LOCK, WALK_OUT, OUTBOUND, INTERRUPTED }
const Routes := preload("res://vehicles/cash_truck/delivery_routes.gd")
const MIN_SPAWN_DISTANCE := 2000.0
const PLAYER_CLEARANCE := 600.0
const Transport := preload("res://vehicles/cash_truck/cash_truck.gd")
const CASE_CAPACITY := 5000
var case_cash := 0
const REPEAT_DELAY := 90.0
const Funds := preload("res://buildings/city_bank/bank_funds.gd")
var funds := Funds.new()
var stock: Array[int]:
	get: return funds.stock
enum Tip { AVAILABLE, ACTIVE, CLOSED }
var trip_tip := Tip.AVAILABLE
var waiting_for_player := false
var crew_opened_vault := false
var phase := Phase.WAIT
var elapsed := 0.0
var open_fraction := 0.0
var deposited := false
var crew_at_lobby_door := false
var bypass := preload("res://characters/pedestrian_path.gd").new(28,10)
var bypass_time := 0.0
var truck: Transport
var destination := Vector2.INF
var upcoming: Array[Vector2] = []
var branch_cash: Dictionary[Vector2, int]:
	get: return funds.branch_cash
var viewed_door := Vector2.INF
var viewed_bank
var road := PackedVector2Array()
var checkpoint := 0
var road_idle := 0.0
var closest_to_waypoint := INF
var cooldown := 3.0
var members: Array[Crew] = []
var walk_length := 0.0
var vault_length := 0.0
var bank
@onready var game := get_parent()

func _ready() -> void:
	# Shops disable their street parent while the player is inside. Pause menus and fades still pause deliveries.
	process_mode = Node.PROCESS_MODE_PAUSABLE
	set_physics_process(false)

func sync_elias_stage() -> void:
	set_physics_process(game.vehicle_registry.elias_stage >= Elias.Stage.TAIL_UNREAD)
	if (Elias.tailing(game.vehicle_registry.elias_stage) or not game.vehicle_registry.truck_tip_routes.is_empty()) and phase == Phase.WAIT:
		cooldown = 0

func next_tip_route() -> Vector2:
	if phase == Phase.INBOUND and trip_tip == Tip.AVAILABLE and not funds.reopening.has(destination):
		return destination
	var open := Routes.DOORS.filter(func(door): return not funds.reopening.has(door))
	return Vector2.INF if open.is_empty() else open.pick_random()

func dispatch_tip() -> void:
	if phase == Phase.WAIT:
		_spawn()
	elif phase == Phase.INBOUND and trip_tip == Tip.AVAILABLE and destination == game.vehicle_registry.truck_tip_routes.front():
		_mark_tip()

func _mark_tip() -> void:
	trip_tip = Tip.ACTIVE
	waiting_for_player = false
	game.vehicle_registry.mark_truck_tip(truck)

func _end_tip() -> void:
	if trip_tip == Tip.ACTIVE:
		trip_tip = Tip.CLOSED
		game.vehicle_registry.finish_truck_tip()

func collected_truck_cash(vehicle) -> void:
	if is_instance_valid(truck) and vehicle == truck:
		_end_tip()

func collected_vault_cash(room) -> void:
	if bank == room and crew_opened_vault:
		_end_tip()

func mission_target() -> Node2D:
	if Elias.tailing(game.vehicle_registry.elias_stage) and is_instance_valid(truck):
		return truck
	return null

func collecting_mission_vault(room) -> bool:
	return mission_target() != null and bank == room and destination == Routes.CITY and crew_opened_vault

func enter_bank(interior, door: Vector2) -> void:
	viewed_bank = interior if not interior.proof_job else null
	viewed_door = door
	bank = viewed_bank if destination == door else null
	interior.delivery_vault.setup(interior,self,door)

func leave_bank() -> void:
	for member in members:
		if member.bank_room:
			member.unmount()
	bank = null
	viewed_bank = null
	viewed_door = Vector2.INF

func _set_phase(next: Phase) -> void:
	phase = next
	elapsed = 0.0

func _physics_process(delta: float) -> void:
	if phase == Phase.WAIT:
		cooldown -= delta
		if cooldown <= 0:
			_spawn()
		return
	if phase == Phase.INBOUND and funds.reopening.has(destination):
		_finish(is_instance_valid(truck) and not truck.player_driven and not truck.robbery_reported)
		return
	elapsed += delta
	if phase == Phase.INBOUND or phase == Phase.OUTBOUND:
		if not is_instance_valid(truck) or truck.player_driven or truck.condition.wrecked:
			_finish(false)
			return
		if waiting_for_player:
			if game.player.position.distance_squared_to(truck.position) > 420.0 * 420.0:
				return
			waiting_for_player = false
		_drive(delta)
		return
	if phase == Phase.INTERRUPTED:
		# Leave a short window to reach the case and let a visitor inside walk out.
		if not bank or open_fraction < 1.0 or (elapsed >= 4.5 and not (Routes.VAULTS[destination] as Rect2).grow(20).has_point(bank.visitor.position)):
			_finish(false)
		return
	var distance := elapsed * Crew.WALK_SPEED
	match phase:
		Phase.WALK_IN, Phase.WALK_OUT:
			var returning := phase == Phase.WALK_OUT
			var along := walk_length-distance if returning else distance
			crew_at_lobby_door = false
			for member in members:
				member.approach(along, returning, game, bank)
				var threshold := member.file_order * Crew.SPACING + member.street.get_baked_length()
				if absf(along-threshold) < 49:
					crew_at_lobby_door = true
			if distance >= walk_length:
				if returning:
					if not is_instance_valid(truck) or truck.player_driven or truck.condition.wrecked or truck.position.distance_to(Routes.CURBS[destination]) > 32:
						_finish(false)
					else:
						# Bring any unaccepted cash back on board, including a case already
						# in transit when the bank closed or reached its limit.
						truck.cargo_cash += case_cash
						case_cash = 0
						truck.refresh_hold()
						if _has_another_load():
							_load_case()
						else:
							_depart()
				else:
					if bank and destination != Routes.CITY:
						open_fraction = bank.vault_progress
					_set_phase(Phase.UNLOCK)
		Phase.UNLOCK, Phase.LOCK:
			var locking := phase == Phase.LOCK
			for member in members:
				member.inside(0, locking, bank)
			# Let a visitor finish crossing the threshold before moving the slab.
			var vault: Rect2 = Routes.VAULTS[destination]
			var half_width := 58 if destination == Routes.CITY else 39
			var doorway := Rect2(Routes.DOOR_X[destination]-half_width,vault.end.y-23,half_width*2,39)
			if locking and bank and doorway.has_point(bank.visitor.position):
				return
			if locking and trip_tip == Tip.ACTIVE and not _has_another_load():
				_end_tip()
			open_fraction = move_toward(open_fraction, 0.0 if locking else 1.0, delta / 1.2)
			if bank:
				bank.delivery_vault.refresh()
			if open_fraction == (0.0 if locking else 1.0):
				if not locking:
					crew_opened_vault = true
				_set_phase(Phase.WALK_OUT if locking else Phase.ENTER_VAULT)
		Phase.ENTER_VAULT, Phase.EXIT_VAULT:
			var returning := phase == Phase.EXIT_VAULT
			for member in members:
				member.inside(vault_length-distance if returning else distance, returning, bank)
			if distance >= vault_length:
				_set_phase(Phase.LOCK if returning else Phase.DEPOSIT)
		Phase.DEPOSIT:
			for member in members:
				member.inside(vault_length, false, bank)
			# Opening the case, transferring its contents and closing it are distinct beats.
			if elapsed >= 2.0 and not deposited:
				deposited = true
				case_cash -= funds.deposit(destination, case_cash)
				if bank:
					bank.delivery_vault.refresh()
			var case_art := members[0].case_art
			if bank:
				bank.delivery_vault.transfer(case_art,(elapsed-1.15)/0.85)
			if case_art:
				case_art.frame = (2 if deposited else 1) if elapsed < 3.5 else 0
			if elapsed >= 4.5:
				_set_phase(Phase.EXIT_VAULT)

func _spawn() -> void:
	cooldown = 4.0
	if game.vehicle_registry.elias_stage < Elias.Stage.TAIL_UNREAD or phase != Phase.WAIT:
		return
	var mission := Elias.tailing(game.vehicle_registry.elias_stage)
	var paid: bool = not mission and not game.vehicle_registry.truck_tip_routes.is_empty()
	if not mission and not paid and upcoming.is_empty():
		upcoming.assign(Routes.DOORS)
		upcoming.shuffle()
	var door := Routes.CITY
	if paid:
		door = game.vehicle_registry.truck_tip_routes.front()
		if funds.reopening.has(door):
			door = next_tip_route()
			if not door.is_finite():
				return
			game.vehicle_registry.truck_tip_routes[0] = door
			game.vehicle_registry.save()
	elif not mission:
		door = upcoming.back()
	if funds.reopening.has(door):
		if not mission:
			upcoming.pop_back()
		return
	var path := Routes.inbound(door)
	# Sample actual road segments, so every accepted position has a connected approach.
	var starts: Array[Vector2] = []
	var indices: Array[int] = []
	for i in range(1,path.size()):
		var direction := path[i-1].direction_to(path[i])
		for distance in range(0, floori(path[i-1].distance_to(path[i])), 120):
			var point := path[i-1] + direction * distance
			if point.distance_to(door) >= MIN_SPAWN_DISTANCE and point.distance_to(game.player.position) >= PLAYER_CLEARANCE:
				starts.append(point)
				indices.append(i)
	if starts.is_empty():
		return
	var selected := randi_range(0, starts.size()-1)
	var origin := starts[selected]
	var next := indices[selected]
	var forward := origin.direction_to(path[next])
	truck = (load(TRUCK_PATH) as PackedScene).instantiate()
	truck.heading = posmod(roundi(forward.angle() / (PI/4)), 8)
	truck.position = origin
	truck.disable_mode = CollisionObject2D.DISABLE_MODE_KEEP_ACTIVE
	game.get_node("Objects").add_child(truck)
	if truck.test_move(truck.global_transform,forward*16,null,1,true):
		truck.queue_free()
		truck = null
		return
	var driver := Crew.Guard.instantiate() as Crew.GuardRig
	driver.fixed_equipment_rank = Crew.ESCORT_RANK
	driver.prepare_appearance()
	truck.driver_view.seat_officer(driver)
	truck.show_driver(true)
	truck.cargo_cash = Transport.SHIPMENT
	truck.rear_breached.connect(_on_rear_breached)
	destination = door
	waiting_for_player = mission
	trip_tip = Tip.AVAILABLE
	crew_opened_vault = false
	if not mission and not paid:
		upcoming.pop_back()
	bank = viewed_bank if viewed_door == destination else null
	deposited = false
	road = path.slice(next)
	checkpoint = 0
	closest_to_waypoint = INF
	road_idle = 0
	_set_phase(Phase.INBOUND)
	if paid:
		var state: Dictionary = game.vehicle_registry.truck_tip_checkpoint
		if state.get("door", Vector2.INF) == door:
			_resume_tip(state)
		_mark_tip()
	elif mission:
		mission_target_changed.emit()

func tip_checkpoint() -> Dictionary:
	return {"door": destination, "position": truck.position, "heading": truck.heading,
		"road": road, "checkpoint": checkpoint, "phase": phase, "elapsed": elapsed,
		"cargo": truck.cargo_cash, "case": case_cash, "deposited": deposited,
		"vault": open_fraction, "opened": crew_opened_vault, "health": truck.condition.health,
		"breached": truck.rear_open, "reported": truck.robbery_reported}

func _resume_tip(state: Dictionary) -> void:
	truck.position = state.position
	truck.heading = state.heading
	truck.condition.restore(state.health)
	truck.cargo_cash = state.cargo
	truck.rear_open = state.breached
	truck.robbery_reported = state.reported
	truck.refresh_hold()
	road = state.road
	checkpoint = state.checkpoint
	case_cash = state.case
	deposited = state.deposited
	open_fraction = state.vault
	crew_opened_vault = state.opened
	_set_phase(state.phase)
	elapsed = state.elapsed
	if phase != Phase.INBOUND:
		_unseat_crew()

func _unseat_crew() -> void:
	truck.show_driver(false)
	for i in 4:
		var member := Crew.new(i,truck.position,destination)
		if i == 0:
			member.actor = truck.driver_view.release_officer()
			member.actor.combat.knocked_down.connect(_carrier_down, CONNECT_ONE_SHOT)
		members.append(member)
		walk_length = maxf(walk_length,member.approach_length())
		vault_length = maxf(vault_length,member.vault.get_baked_length())

func _drive(delta: float) -> void:
	var target := road[checkpoint]
	var offset := target - truck.position
	var last := checkpoint == road.size()-1
	if offset.length() < (6.0 if last else 25.0):
		if not last:
			checkpoint += 1
			closest_to_waypoint = INF
			road_idle = 0
			return
		truck.park()
		if phase == Phase.INBOUND:
			_unseat_crew()
			_load_case()
		else:
			# Keep a followed vehicle in the world until the player leaves the area.
			if game.player.position.distance_to(truck.position) > 700:
				_finish(true)
			elif not game.vehicle_registry.truck_tip_routes.is_empty():
				_finish(false)
		return
	var speed := minf(92.0, sqrt(2.0*truck.braking*maxf(1,offset.length()-2))) if last else 100.0
	var steering := offset.normalized()
	if road_idle > 1.2:
		bypass_time = 2.0
	if bypass_time > 0:
		bypass_time -= delta
		steering = bypass.next_step(truck,target,delta,null).normalized()
	truck.drive(steering*speed/truck.drive_speed,game._map_bounds,delta,true)
	var remaining := truck.position.distance_to(target)
	if remaining < closest_to_waypoint - 2.0:
		closest_to_waypoint = remaining
		road_idle = 0.0
	else:
		road_idle += delta
	if road_idle > 25.0 and game.player.position.distance_to(truck.position) > 800:
		_finish(true)

func _has_another_load() -> bool:
	return (is_instance_valid(truck) and not truck.player_driven and not truck.condition.wrecked
		and truck.position.distance_to(Routes.CURBS[destination]) <= 32
		and truck.cargo_cash > 0 and funds.deposit_capacity(destination) > 0)

func _load_case() -> void:
	case_cash = truck.unload_case(mini(CASE_CAPACITY, funds.deposit_capacity(destination)))
	deposited = false
	_set_phase(Phase.WALK_IN)

func _carrier_down() -> void:
	var carrier := members[0]
	if case_cash > 0:
		var dropped := DroppedCase.new()
		dropped.amount = case_cash
		dropped.reported = is_instance_valid(truck) and truck.robbery_reported
		case_cash = 0
		dropped.position = carrier.actor.position
		dropped.z_index = 0 if carrier.bank_room else 2
		carrier.actor.get_parent().add_child(dropped)
		if carrier.case_art:
			carrier.case_art.hide()
	_set_phase(Phase.INTERRUPTED)

func _depart() -> void:
	_end_tip()
	var carrier := members[0]
	carrier.unmount()
	if carrier.actor:
		carrier.actor.combat.knocked_down.disconnect(_carrier_down)
		if carrier.case_art:
			carrier.case_art.free()
		truck.driver_view.seat_officer(carrier.actor)
		carrier.actor = null
	for member in members:
		member.dispose()
	members.clear()
	truck.show_driver(true)
	road = Routes.outbound(destination)
	checkpoint = 0
	closest_to_waypoint = INF
	road_idle = 0
	_set_phase(Phase.OUTBOUND)

func _on_rear_breached() -> void:
	if phase == Phase.INBOUND:
		_finish(false)

func _finish(remove_truck: bool) -> void:
	_end_tip()
	for member in members:
		member.dispose()
	members.clear()
	if is_instance_valid(truck):
		truck.rear_breached.disconnect(_on_rear_breached)
		if remove_truck:
			truck.queue_free()
		else:
			if truck.driver_view.officer:
				truck.driver_view.release_officer().free()
			truck.show_driver(truck.player_driven)
			if not truck.player_driven:
				truck.park()
	truck = null
	case_cash = 0
	open_fraction = 0
	crew_at_lobby_door = false
	bypass_time = 0
	if bank:
		bank.delivery_vault.transfer(null,0)
		bank.delivery_vault.refresh()
	bank = null
	destination = Vector2.INF
	walk_length = 0
	vault_length = 0
	var retry := Elias.tailing(game.vehicle_registry.elias_stage)
	cooldown = 2.0 if retry or not game.vehicle_registry.truck_tip_routes.is_empty() else REPEAT_DELAY
	_set_phase(Phase.WAIT)
	if retry:
		mission_target_changed.emit()

func _exit_tree() -> void:
	if trip_tip == Tip.ACTIVE and is_instance_valid(truck):
		game.vehicle_registry.save()
		game.vehicle_registry.tipped_truck = null
	for member in members:
		member.dispose()
	members.clear()
