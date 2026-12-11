extends RefCounted

const Charge := preload("res://characters/items/explosives/charge.gd")
const Guns := Charge.Guns
const Poses := preload("res://characters/polo_man/action_poses.gd")
const Direction := preload("res://characters/melee_range.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Funds := preload("res://buildings/city_bank/bank_funds.gd")
const CASH_SHARE_DIVISOR := 3

var commit_first_payout: Callable

var bank
var game
var visitor: CharacterRig
var room: Node2D
var footprints: Dictionary[Sprite2D, Rect2] = {}
var held: Charge:
	set(value):
		held = value
		if bank and bank.touch:
			bank.touch.set_grenade_held(value != null)
var planted: Charge
var grenades: Array[Charge] = []


func setup(interior) -> void:
	bank = interior
	game = bank.robbery.game
	visitor = bank.visitor
	room = bank.get_node("Room")
	for safe: Sprite2D in room.find_children("Safe*", "Sprite2D", false, false):
		var shape: CollisionPolygon2D = room.get_node("Solids").get_node(NodePath(safe.name))
		var bounds := Rect2(shape.polygon[0], Vector2.ZERO)
		for point in shape.polygon:
			bounds = bounds.expand(point)
		footprints[safe] = bounds
		if bank.visit.safe_cash.has(safe.name):
			safe.frame = 1 if bank.visit.safe_cash[safe.name] > 0 else 2
	if bank.visit.sticky_at.is_finite():
		planted = _spawn(Guns.STICKY, bank.visit.sticky_at)
	for saved in bank.visit.grenades:
		var charge := _spawn(Guns.GRENADE, saved.motion.ground)
		charge.resume_throw(saved.motion, saved.fuse, saved.angle)
	bank.visit.grenades.clear()
	if bank.touch:
		bank.touch.fire_pressed.connect(prime)
		bank.touch.fire_released.connect(release)


func remember() -> void:
	if held:
		release(true)
	bank.visit.sticky_at = planted.position if planted else Vector2.INF
	bank.visit.grenades.clear()
	for charge in grenades:
		bank.visit.grenades.append({"motion": charge.motion, "fuse": charge.fuse, "angle": charge.picture.rotation})


func cash_in_reach() -> Sprite2D:
	for safe: Sprite2D in footprints:
		if safe.frame != 1:
			continue
		var bounds := footprints[safe]
		var front := Vector2(clampf(visitor.position.x, bounds.position.x, bounds.end.x), bounds.end.y)
		if visitor.position.y >= front.y and visitor.position.distance_squared_to(front) <= 26.0 * 26.0:
			return safe
	return null


func collect(safe: Sprite2D) -> bool:
	if not visitor.inventory or safe.frame != 1:
		return false
	var remaining: int = bank.visit.safe_cash[safe.name]
	var payout: int = bank.cash_per_tap(remaining, CASH_SHARE_DIVISOR)
	var wallet = visitor.inventory.wallet
	if payout <= 0 or payout > wallet.MAX_AMOUNT - wallet.balance:
		return false
	if commit_first_payout.is_valid():
		if not commit_first_payout.call(wallet.balance + payout):
			return false
		commit_first_payout = Callable()
	bank.visit.safe_cash[safe.name] = remaining - payout
	if remaining == payout:
		safe.frame = 2
	wallet.collect(payout)
	return true


func _spawn(kind: Texture2D, at: Vector2) -> Charge:
	var charge := Charge.new()
	room.add_child(charge)
	charge.arm(kind, visitor, at)
	if kind == Guns.GRENADE:
		charge.probe.collision_mask = visitor.collision_mask
		grenades.append(charge)
	charge.exploded.connect(_blast.bind(charge), CONNECT_ONE_SHOT)
	return charge


func _ready_to_use(item: Texture2D) -> bool:
	return (game != null and game._shop == bank and game._equipped == item
			and bank.vitals.health > 0 and not bank.held_item and bank.outfit.current == Poses.Action.IDLE)


func prime() -> void:
	if held or not _ready_to_use(Guns.GRENADE) or not game.arsenal.use_explosive(Guns.GRENADE):
		return
	held = _spawn(Guns.GRENADE, visitor.position)
	bank.robbery.begin_incident()
	aim(bank.robbery.aim_point())


func aim(target: Vector2) -> void:
	if not held:
		return
	visitor.facing = Direction.facing(target - visitor.to_global(visitor.aim_center))
	game.sidearm.show()
	held.pose_aim(target, game.sidearm)
	game.aim_cursor.set_fuse(held.fuse / Charge.FUSE)


func put_away_grenade() -> void:
	if held and held.put_away(game.arsenal):
		grenades.erase(held)
		held = null
		_rest_hands()


func release(dropped := false) -> void:
	if not held:
		return
	held.toss(held.aim_target, dropped)
	held = null
	_rest_hands()


func _rest_hands() -> void:
	game.sidearm.hide()
	game.sidearm.texture = Guns.GRENADE
	visitor.rest_hand(CharacterRig.Hand.RIGHT)
	game.aim_cursor.set_fuse(-1.0)


func use_sticky() -> void:
	if not _ready_to_use(Guns.STICKY):
		return
	if planted:
		planted.detonate()
	elif game.arsenal.use_explosive(Guns.STICKY):
		planted = _spawn(Guns.STICKY, visitor.position)
		bank.robbery.begin_incident()
		game._update_ammo()


func _blast(at: Vector2, kind: Texture2D, charge: Charge) -> void:
	if held == charge:
		held = null
		_rest_hands()
	if planted == charge:
		planted = null
		game._update_ammo()
	grenades.erase(charge)
	bank.robbery.begin_incident()
	var data: Dictionary = Guns.EXPLOSIVE_DATA[kind]
	var radius := float(data.radius)
	var actors: Array = bank.robbery.shot_opponents()
	var excluded: Array[RID] = [visitor.get_rid()]
	for person: Combat in actors:
		excluded.append(person.rig.get_rid())
	for safe: Sprite2D in footprints:
		if safe.frame == 0:
			var bounds := footprints[safe]
			var nearest := at.clamp(bounds.position, bounds.end)
			if _exposure(at, nearest, radius, excluded) > 0.0:
				bank.visit.safe_cash[safe.name] = game.bank_delivery.funds.safe_value(bank.delivery_vault.address)
				safe.frame = 1
	for person: Combat in actors:
		var exposure := _exposure(at, person.rig.position, radius, excluded)
		if exposure > 0:
			bank.robbery._hit(person, maxi(1, roundi(data.damage * exposure)), null, true)
		elif not person.fallen() and person.rig.position.distance_to(at) < Combat.SHOT_RADIUS:
			person.hear_shot(visitor, at)
	var exposure := _exposure(at, visitor.position, radius, excluded)
	if exposure > 0:
		bank.vitals.take_damage(maxi(1, roundi(data.damage * exposure)))
		visitor.flash_on_hit()


func _exposure(at: Vector2, target: Vector2, radius: float, excluded: Array[RID]) -> float:
	var distance := at.distance_to(target)
	if distance >= radius:
		return 0.0
	if distance > 0.75:
		# Stop just short of the target's own solid face.
		var end := target.move_toward(at, 0.5)
		var ray := PhysicsRayQueryParameters2D.create(at, end, visitor.collision_mask, excluded)
		ray.hit_from_inside = true
		if not room.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
			return 0.0
	return 1.0 - distance / radius
