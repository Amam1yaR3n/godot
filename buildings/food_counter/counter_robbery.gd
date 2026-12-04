extends "res://buildings/shop_fittings/shop_weapons.gd"

const Till := preload("res://buildings/food_counter/till_state.gd")
const TillScene := preload("res://buildings/shop_fittings/counter/CashRegister.tscn")
const OpenTill := preload("res://buildings/shop_fittings/counter/CashRegisterOpen.tscn")
const Notes := preload("res://characters/items/cash/banknotes.png")

var state: Till
var clerk: CharacterRig
var combat: Combat
var camera: Sprite2D
var register: Sprite2D
var _reaction := -1.0
var _raised := false
var _pickup: Tween
var _queued_pickups := 0
var _notes: Sprite2D
var _absent := false
var _manual_unlock := false


func setup(counter, till: Till) -> void:
	shop = counter
	game = shop.get_parent() if shop.get_parent().has_method("start_shop_robbery") else null
	state = till
	visitor = shop.visitor
	clerk = shop.get_node("Room/Clerk")
	var room: Node2D = shop.get_node("Room")
	for sprite: Sprite2D in room.find_children("*", "Sprite2D", true, false):
		match sprite.scene_file_path:
			CameraScene.resource_path: camera = sprite
			TillScene.resource_path: register = sprite
	if not camera:
		camera = CameraScene.instantiate()
		camera.position = Vector2(clampf(clerk.position.x + 45, 30, 370), 35)
		room.add_child(camera)
	if not register:
		register = TillScene.instantiate()
		register.position = Vector2(clerk.position.x - 12, shop.register_area.position.y - 9)
		room.add_child(register)
	if state.camera_broken:
		show_camera_damage(camera, false)
	_absent = state.robbed
	if _absent:
		clerk.hide()
		clerk.collision_layer = 0
		shop.bubbles.end_shop_service()
	else:
		combat = Combat.new()
		clerk.add_child(combat)
	if state.drawer_open:
		open_drawer()
	_notes = Sprite2D.new()
	_notes.texture = Notes
	_notes.hide()
	visitor.grip(CharacterRig.Hand.LEFT).add_child(_notes)
	shop.outfit.strike.connect(_strike)
	visitor.melee_hit.connect(_police_hit)


func _police_hit() -> void:
	_stop_pickup()
	shop.vitals.take_damage(12)
	visitor.flash_on_hit()
	shop.outfit.play(Poses.Action.HIT)


func start() -> void:
	if state.robbed or _absent:
		return
	state.robbed = true
	if game:
		game.start_shop_robbery()
	_reaction = 0
	shop.bubbles.end_shop_service(true)


func break_camera() -> void:
	if not state.camera_broken:
		state.camera_broken = true
		show_camera_damage(camera, true)


func open_drawer() -> void:
	state.drawer_open = true
	var opened: Sprite2D = OpenTill.instantiate()
	register.region_rect = opened.region_rect
	register.offset = opened.offset
	opened.free()


func interaction_label() -> String:
	if not state.robbed:
		return shop.browse_label
	if state.drawer_open:
		return "搜刮" if state.cash > 0 else ""
	if _absent or _manual_unlock:
		return "打开收银机"
	return ""


func interact() -> bool:
	if not state.robbed:
		return false
	if not state.drawer_open:
		if _absent or _manual_unlock:
			open_drawer()
	elif state.cash > 0 and shop.wallet:
		shop.wallet.collect(state.take_cash())
		_queued_pickups += 1
		_start_next_pickup()
	return true


func _start_next_pickup() -> void:
	if _pickup or _queued_pickups == 0 or shop.outfit.current != Poses.Action.IDLE:
		return
	_queued_pickups -= 1
	# The banknote compartment sits in the back right of the open drawer artwork.
	var drawer := register.to_global(register.offset + Vector2(36, 7))
	var local_drawer := visitor.body.to_local(drawer)
	visitor.facing = Direction.facing(local_drawer - visitor.aim_center)
	var hand := CharacterRig.Hand.LEFT
	visitor.rest_hand(hand)
	var palm := visitor.hands[hand]
	var rest := palm.position
	var shoulder := Vector2(rest.x, visitor.aim_center.y)
	var extended := shoulder + (local_drawer - shoulder).limit_length(visitor.reach + 8)
	if visitor.facing == CharacterRig.Facing.BACK:
		extended.x = minf(extended.x, rest.x)
	visitor.pose_hand(hand, rest, 0, false)
	_notes.show()
	_notes.global_position = drawer
	_pickup = visitor.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_pickup.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_pickup.tween_property(palm, "position", extended.round(), 0.12)
	# Slide the cash across the counter to meet the reaching hand.
	_pickup.parallel().tween_method(_draw_notes.bind(drawer), 0.0, 1.0, 0.12)
	_pickup.tween_interval(0.04)
	_pickup.tween_property(palm, "position", rest * Vector2(0.65, 1.0) + Vector2(0, 5), 0.14)
	_pickup.tween_callback(_notes.hide)
	_pickup.tween_property(palm, "position", rest, 0.05)
	_pickup.tween_callback(_finish_pickup)


func _draw_notes(progress: float, drawer: Vector2) -> void:
	var grip := visitor.grip(CharacterRig.Hand.LEFT)
	_notes.position = grip.to_local(drawer).lerp(Vector2(-5, -3), progress)


func _finish_pickup() -> void:
	_pickup = null
	visitor.rest_hand(CharacterRig.Hand.LEFT)
	_start_next_pickup()


func _stop_pickup() -> void:
	_queued_pickups = 0
	if _pickup:
		_pickup.kill()
		_pickup = null
		_notes.hide()
		visitor.rest_hand(CharacterRig.Hand.LEFT)


func _hit(npc: Combat, amount: int, gun: Texture2D = null) -> void:
	if npc == combat:
		start()
	var was_dead := npc.behavior == Combat.Behavior.DEAD
	npc.take_hit(visitor, amount, gun != null, gun)
	if game and not was_dead and npc.behavior == Combat.Behavior.DEAD:
		if npc == combat:
			game.get_node("Wanted").upgrade_shop_murder(state.report_sequence, game._shop_door.global_position, npc)
		else:
			game.crime_committed.emit(3, [npc], "杀害警员")
	if npc == combat:
		if combat.fallen():
			shop.bubbles.end_shop_service()
			_manual_unlock = true
			_reaction = -1
		else:
			# The clerk stays at the counter. The shop directs the reaction pose.
			combat.set_physics_process(false)
			_raised = false
			_reaction = 0.0
	elif npc == officer and not officer.fallen():
		officer.start_police_duty(visitor)


func _strike(kind: int) -> void:
	var nearest: Combat
	var best := INF
	for target: Combat in [combat, officer]:
		if not target or target.fallen():
			continue
		var distance := Direction.distance_to_target(visitor, target.rig)
		# A cashier can stand behind a waist-high counter outside ordinary punch reach.
		if target == combat and shop._at_register() and visitor.global_position.distance_to(clerk.global_position) < 65:
			var forward: Vector2 = Direction.DIRECTIONS[visitor.facing]
			if forward.dot(visitor.global_position.direction_to(clerk.global_position)) > 0.65:
				distance = minf(distance, visitor.global_position.distance_to(clerk.global_position))
		if distance < best:
			nearest = target
			best = distance
	if nearest:
		_hit(nearest, Direction.DAMAGE[kind])


func _surrender(delta: float) -> void:
	if _reaction < 0:
		return
	_reaction += delta
	if _reaction >= 0.42 and not _raised:
		_raised = true
		combat._stop_action()
		clerk.facing = Direction.facing(visitor.global_position - clerk.global_position)
		clerk.pose_hand(CharacterRig.Hand.LEFT, Vector2(-28, -57), 0, false)
		clerk.pose_hand(CharacterRig.Hand.RIGHT, Vector2(28, -57), 0, false)
	if _reaction >= 1.25:
		clerk.aim_hand_at(CharacterRig.Hand.RIGHT, register.global_position)
	if _reaction >= 1.5:
		open_drawer()
		clerk.pose_hand(CharacterRig.Hand.RIGHT, Vector2(28, -57), 0, false)
		_reaction = -1


func advance(delta: float) -> void:
	_surrender(delta)
	shop.outfit.advance(delta)
	if _pickup or _queued_pickups:
		if shop._in_register_interaction_range():
			_start_next_pickup()
		else:
			_stop_pickup()
	advance_weapons(delta, not _pickup, _check_threat)


func _check_threat(target: Vector2) -> void:
	var start_at := visitor.to_global(visitor.aim_center)
	var ray := start_at.direction_to(target)
	if combat and not state.robbed and not ray.is_zero_approx() and is_finite(Contact.rig_contact(clerk, start_at, ray, Combat.AIM_RADIUS)):
		start()


func before_attack() -> void:
	_stop_pickup()


func controls_blocked() -> bool:
	return shop.menu.visible


func _resolve_shot(muzzle: Vector2, direction: Vector2, damage: int, spread: float) -> void:
	var cameras := [] if state.camera_broken else [camera]
	trace_shot(muzzle, direction, damage, spread, cameras, [combat, officer], func(_camera): break_camera(), _hit)
