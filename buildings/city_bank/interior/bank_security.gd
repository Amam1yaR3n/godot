extends "res://buildings/shop_fittings/shop_weapons.gd"

const BankGuard := preload("res://characters/security/bank_guard.gd")
const Loot := preload("res://characters/items/loot_pickup.gd")
const CUSTOMER_CASH := Vector2i(500, 1500)

const Handover := preload("res://buildings/shop_fittings/counter_handover.gd")

class Visit:
	var teller_cash := Handover.Stock.new()

	var rack_bundles: Dictionary[StringName, int] = {}
	var safe_cash: Dictionary[StringName, int] = {}
	var sticky_at := Vector2.INF
	var grenades: Array[Dictionary] = []
	var alarm_broken := false
	var camera_broken := false
	var sequence := -1
	var vault_reported := false
	var conditions: Dictionary = {}
	var loot: Array[Dictionary] = []


	func _init() -> void:
		teller_cash.bundle_value = 500
		teller_cash.cash = preload("res://buildings/city_bank/bank_funds.gd").TELLER_BASE

var handover := Handover.new()
var teller: Combat
var surrendering := false
var state: Visit
var camera: Sprite2D
var lamp: Sprite2D
var people: Array[Combat] = []
var guards: Array[BankGuard] = []
var ringing: AudioStreamPlayer
var incident := false
var flash_time := 0.0


func setup(bank, visit: Visit) -> void:
	shop = bank
	visitor = bank.visitor
	game = bank.get_parent() if bank.get_parent().has_method("start_shop_robbery") else null
	state = visit
	teller = shop.bubbles.clerk.get_node("Combat")
	teller.rig.fall_parts_texture = preload("res://characters/bank_clerk/fall_parts.png")
	var desk: Sprite2D
	for counter: Sprite2D in bank.get_node("Room").find_children("Counter*", "Sprite2D", false, false):
		if counter.has_node("Terminal") and (not desk or absf(counter.position.x - teller.rig.position.x) < absf(desk.position.x - teller.rig.position.x)):
			desk = counter
	handover.setup(teller.rig, desk, Vector2(0, desk.get_node("Terminal").position.y + 3), state.teller_cash)
	teller.knocked_down.connect(_stop_handover)
	camera = bank.get_node(bank.camera_path)
	lamp = bank.get_node(bank.alarm_path)
	if bank.side_wall_alarm:
		lamp.reparent(bank.get_node("Room/TellerEastJoint7"), false)
		lamp.position = Vector2(0, -23)
		lamp.offset = Vector2(-22, -12)
		lamp.texture = preload("res://buildings/city_bank/interior/alarm_side.png")
	ringing = lamp.get_node("Sound")
	if state.alarm_broken:
		lamp.frame = 2
	if state.camera_broken:
		show_camera_damage(camera, false)
	for actor in bank.get_node("Room").get_children():
		var person := actor.get_node_or_null("Combat") as Combat
		if not person:
			continue
		people.append(person)
		if actor is BankGuard:
			guards.append(actor)
		if actor != bank.bubbles.clerk:
			actor.get_node("Stroll").set_physics_process(false)
			bank._add_indoor_shadow(actor)
		if state.conditions.has(actor.name):
			var condition: Dictionary = state.conditions[actor.name]
			actor.position = condition.position
			actor.facing = condition.facing
			if actor is BankGuard:
				actor.restore_watch(condition)
			else:
				person.restore_condition(condition)
		elif actor != bank.bubbles.clerk and not actor is BankGuard:
			fund_customer(person)
	for entry in state.loot:
		if entry.has("case_reported"):
			var dropped := DroppedCashCase.new()
			dropped.amount = entry.amount
			dropped.position = entry.position
			dropped.reported = entry.case_reported
			bank.get_node("Room").add_child(dropped)
			continue
		var pickup := Combat.LootPickup.instantiate()
		if entry.ammo >= 0:
			pickup.set_ammo(entry.ammo, entry.amount)
		else:
			pickup.amount = entry.amount
		pickup.position = entry.position
		bank.get_node("Room").add_child(pickup)
	if game and state.sequence >= 0:
		var wanted = game.get_node("Wanted")
		incident = wanted.pending_shop_report(state.sequence) != null or (wanted.level > 0 and bank.owns_report(wanted.shop_report))
	if incident or bank.bubbles.clerk.get_node("Combat").fallen():
		bank.bubbles.end_shop_service()
	if incident and not state.alarm_broken:
		ringing.play()
	shop.outfit.strike.connect(_strike)
	visitor.melee_hit.connect(_visitor_hit)


func remember() -> void:
	shop.safes.remember()
	for person in people:
		if person.rig != shop.customer:
			state.conditions[person.rig.name] = person.rig.save_watch() if person.rig is BankGuard else person.save_condition()
	state.loot.clear()
	for node in shop.get_node("Room").get_children():
		if node is DroppedCashCase and node.amount > 0:
			state.loot.append({"position": node.position, "amount": node.amount, "case_reported": node.reported})
		elif node is Loot and node.amount > 0:
			state.loot.append({"position":node.position, "amount":node.amount, "ammo":node.ammo_kind})


func fund_customer(person: Combat) -> void:
	if not person.guaranteed_cash and not person._loot_dropped:
		person.carried_cash = randi_range(CUSTOMER_CASH.x, CUSTOMER_CASH.y)
		person.guaranteed_cash = true


func _visitor_hit() -> void:
	shop.vitals.take_damage(Combat.melee_damage())
	visitor.flash_on_hit()


func begin_incident(vault_cash := false, camera_hit := false) -> void:
	if incident and (not vault_cash or state.vault_reported):
		return
	var previous := state.sequence if incident else -1
	if not incident:
		incident = true
		if game:
			game.close_bank(game._shop_door.bank_address)
		state.vault_reported = false
		shop.bubbles.end_shop_service(true)
		if not state.alarm_broken:
			ringing.play()
			lamp.frame = 1
	if vault_cash:
		state.vault_reported = true
	if game:
		var wanted = game.get_node("Wanted")
		var at: Vector2 = game._shop_door.global_position
		if vault_cash:
			state.sequence = wanted.report_vault_robbery(previous, at, shop.robbery_stars)
		elif state.alarm_broken and (not shop.proof_job or state.camera_broken or camera_hit):
			state.sequence = wanted.report_major_robbery(at, state.camera_broken, shop.robbery_stars)
		else:
			state.sequence = wanted.report_bank_alarm(at, shop.robbery_stars)


func disable_lamp() -> void:
	state.alarm_broken = true
	lamp.frame = 2
	ringing.stop()


func lamp_in_reach() -> bool:
	var mount := lamp.global_position + (Vector2(-10, 14) if shop.side_wall_alarm else Vector2(0, 39))
	return not state.alarm_broken and visitor.position.distance_squared_to(mount) <= 24.0 * 24.0


func advance(delta: float) -> void:
	if not _counter_pistols.is_empty():
		advance_debug_gun_counters(delta)
	shop.outfit.advance(delta)
	if game and game._equipped == Arsenal.GRENADE and shop.safes.held:
		if shop.held_item or shop.outfit.current != Poses.Action.IDLE:
			shop.safes.release(true)
		else:
			shop.safes.aim(aim_point())
			aim_cursor(true)
	else:
		advance_weapons(delta, true, _threat)
	if incident:
		for guard in guards:
			if guard.combat.fallen():
				if guard.weapon and guard.weapon.visible:
					guard.holster_weapon()
				continue
			if guard.combat.behavior != Combat.Behavior.POLICE_DUTY:
				guard.combat.start_police_duty(visitor)
			advance_armed_guard(guard.combat, guard.firearm, delta)
			shop._place_shadow(guard, guard.get_node("IndoorShadow"))
	if incident and not state.alarm_broken:
		flash_time = fmod(flash_time + delta, 0.8)
		lamp.frame = int(flash_time < 0.4)


func _threat(target: Vector2) -> void:
	if incident and (surrendering or teller.fallen() or state.teller_cash.reserve == 0):
		return
	var origin := visitor.to_global(visitor.aim_center)
	var ray := origin.direction_to(target)
	if ray.is_zero_approx():
		return
	var limit := minf(Combat.AIM_RADIUS, origin.distance_to(target) + 1.0)
	var hit := _first_contact(origin, ray, shot_surfaces(), shot_opponents())
	if hit.npc and not hit.npc.fallen() and hit.distance <= limit:
		var already_reported := incident
		begin_incident()
		if hit.npc == teller:
			_start_handover()
		elif not already_reported and not officers.has(hit.npc):
			hit.npc.notice_weapon(visitor, true)


func _start_handover() -> void:
	if _counter_pistols.has(teller) or (Combat.force_melee_counter and teller.behavior == Combat.Behavior.COUNTER):
		return
	if teller.fallen() or state.teller_cash.reserve == 0:
		return
	if teller.rig.position.distance_to(handover.desk.position) > 58:
		return
	surrendering = true
	teller._stop_action()
	teller.set_physics_process(false)
	handover.start()


func _stop_handover() -> void:
	surrendering = false
	handover.stop()


func shot_surfaces() -> Array:
	var surfaces := [] if state.alarm_broken else [lamp]
	if not state.camera_broken:
		surfaces.append(camera)
	return surfaces


func shot_opponents() -> Array:
	var targets: Array = []
	for person in people:
		if person.rig.visible:
			targets.append(person)
	targets.append_array(officers)
	return targets


func _resolve_shot(muzzle: Vector2, ray: Vector2, damage: int, spread: float) -> void:
	var struck: Array[Sprite2D] = []
	trace_shot(muzzle, ray, damage, spread, struck.append, _hit)
	# Resolve the whole volley before disabling the beacon. A simultaneous crime still trips it.
	if struck.is_empty() or camera in struck:
		begin_incident(false, camera in struck)
	if camera in struck:
		state.camera_broken = true
		show_camera_damage(camera, true)
		if game:
			game.get_node("Wanted").delay_major_robbery(state.sequence)
	if lamp in struck:
		disable_lamp()
	if incident:
		for person in people:
			if person == teller and surrendering:
				continue
			if person.rig.visible and not person.fallen():
				person.hear_shot(visitor, muzzle)


func _hit(person: Combat, damage: int, gun: Texture2D = null, blast := false) -> void:
	begin_incident()
	var was_dead := person.behavior == Combat.Behavior.DEAD
	if person == teller:
		_stop_handover()
	person.take_hit(visitor, damage, blast or gun != null, gun)
	if not officers.has(person) and not person.rig is BankGuard:
		start_debug_gun_counter(person)
	if person == teller and not person.fallen():
		_start_handover()
	if officers.has(person) and not person.fallen():
		person.start_police_duty(visitor)
	if game and not was_dead and person.behavior == Combat.Behavior.DEAD:
		game.get_node("Wanted").upgrade_shop_murder(state.sequence, game._shop_door.global_position, person)


func _strike(kind: int) -> void:
	var closest: Combat
	var best := INF
	for person: Combat in people + officers:
		if not person or person.fallen() or not person.rig.visible:
			continue
		var distance := Direction.distance_to_target(visitor, person.rig)
		if distance < best:
			closest = person
			best = distance
	if closest:
		_hit(closest, Direction.DAMAGE[kind])
	elif lamp_in_reach():
		disable_lamp()

func has_weapon() -> bool:
	return super() or (game != null and game._equipped == Arsenal.STICKY and game.arsenal.charges[Arsenal.STICKY] > 0)


func fire(target: Vector2) -> void:
	if game and game._equipped == Arsenal.STICKY:
		shop.safes.use_sticky()
	else:
		super(target)


func action(key: StringName) -> bool:
	if game and not shop.held_item:
		var item: Texture2D = game.arsenal.item_for_action(key)
		if item:
			if item != game._equipped and game.arsenal.can_equip(item) and shop.safes.held:
				shop.safes.release(true)
			if Arsenal.EXPLOSIVES.has(item):
				_reload_time = 0
				game._equip(item)
				return true
	return super(key)


func handle_weapon_input(event: InputEvent) -> bool:
	var click := event as InputEventMouseButton
	if game and click:
		if game._equipped == Arsenal.GRENADE and click.button_index == MOUSE_BUTTON_RIGHT:
			if click.pressed:
				shop.safes.prime()
			elif shop.safes.held:
				shop.safes.aim(visitor.get_canvas_transform().affine_inverse() * click.position)
				shop.safes.release()
			return true
		if game._equipped == Arsenal.STICKY and click.button_index == MOUSE_BUTTON_LEFT and click.pressed:
			shop.safes.use_sticky()
			return true
	return super(event)
