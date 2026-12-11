extends RefCounted

const Firearm := preload("res://characters/police/officer_firearm.gd")
const CameraScene := preload("res://buildings/shop_fittings/walls/SecurityCamera.tscn")
const CameraSparks := preload("res://buildings/shop_fittings/walls/camera_sparks.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Contact := preload("res://characters/npc_gun_contact.gd")
const Direction := preload("res://characters/melee_range.gd")
const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Streak := preload("res://characters/items/shot_streak.gd")
const Poses := preload("res://characters/polo_man/action_poses.gd")

var shop
var game
var visitor: CharacterRig
var officers: Array[Combat] = []
var _reload_time := 0.0
var _counter_pistols: Dictionary[Combat, Firearm] = {}


func start_debug_gun_counter(npc: Combat) -> void:
	if not Combat.force_gun_counter or npc.fallen():
		return
	if not _counter_pistols.has(npc):
		if not npc.has_meta(&"counter_pistol"):
			npc.set_meta(&"counter_pistol", Firearm.new())
		_counter_pistols[npc] = npc.get_meta(&"counter_pistol")
	npc.start_police_duty(visitor)
	npc._attention = 6.0


func advance_debug_gun_counters(delta: float) -> void:
	for npc in _counter_pistols.keys():
		if not is_instance_valid(npc):
			_counter_pistols.erase(npc)
			continue
		var firearm := _counter_pistols[npc]
		npc._attention -= delta
		if npc.fallen() or npc._attention <= 0.0 or shop.vitals.health <= 0 or npc.rig.get_parent() != visitor.get_parent():
			firearm.lower_weapon(npc.rig)
			npc.end_police_duty()
			_counter_pistols.erase(npc)
		else:
			advance_armed_guard(npc, firearm, delta)


func has_weapon() -> bool:
	return game != null and Arsenal.SHOT_DAMAGE.has(game._equipped)


func aim_point() -> Vector2:
	if shop.touch and (shop.touch.firing or not shop.touch.aim_direction.is_zero_approx()):
		var direction: Vector2 = shop.touch.aim_direction
		if direction.is_zero_approx():
			direction = preload("res://characters/melee_range.gd").DIRECTIONS[visitor.facing]
		return visitor.to_global(visitor.aim_center) + direction * 400.0
	return visitor.get_global_mouse_position()


static func show_camera_damage(sprite: Sprite2D, feedback: bool) -> void:
	sprite.texture = preload("res://buildings/shop_fittings/walls/broken_camera.png")
	sprite.region_enabled = false
	if feedback:
		(sprite.get_node("SparkSound") as AudioStreamPlayer).play()
		var sparks := CameraSparks.new()
		sparks.position = sprite.offset + Vector2(15, 20)
		sprite.add_child(sparks)


func controls_blocked() -> bool:
	return false


func before_attack() -> void:
	pass


func advance_weapons(delta: float, hands_free := true, on_aim := Callable()) -> void:
	if not game:
		return
	game._advance_shot_cooldowns(delta)
	if _reload_time > 0:
		_reload_time = maxf(0, _reload_time - delta)
		if _reload_time == 0:
			game.arsenal.transfer_rounds(game._equipped, game._capacity[game._equipped] - game._rounds[game._equipped])
			game._update_ammo()
	var aiming: bool = hands_free and not shop.held_item and shop.outfit.current == Poses.Action.IDLE and has_weapon() and game._aim_held()
	var automatic_fire: bool = game._advance_trigger(delta, aiming and not controls_blocked())
	if aiming:
		var target := aim_point()
		game.aim_at(target, visitor)
		aim_cursor(true)
		if on_aim.is_valid():
			on_aim.call(target)
		if automatic_fire:
			fire(target)
	else:
		aim_cursor(false)
		if not game.sidearm.visible:
			return
		game.sidearm.hide()
		visitor.rest_hand(CharacterRig.Hand.RIGHT)
		if hands_free:
			visitor.rest_hand(CharacterRig.Hand.LEFT)


func aim_cursor(active: bool) -> void:
	if not game:
		return
	if not active:
		game._reset_gatling()
	var cursor = game.aim_cursor
	if active:
		var target := aim_point()
		var touch_aim: bool = shop.touch and not shop.touch.aim_direction.is_zero_approx()
		if touch_aim:
			var ray: Vector2 = game.shot_direction(target)
			var start := Contact.shot_start(visitor.to_global(visitor.aim_center), game.muzzle.global_position, ray)
			var hit := _first_contact(start, ray, shot_surfaces(), shot_opponents())
			if hit.surface or hit.npc:
				target = start + ray * hit.distance
		cursor.place(visitor, target, touch_aim)
		cursor.scale = Vector2.ONE if shop.touch and shop.touch.aim_finger >= 0 else Vector2(2, 2) / visitor.get_viewport().get_stretch_transform().get_scale()
	if cursor.visible != active:
		cursor.visible = active
		if not active:
			cursor.clear_hit_result()
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if active else Input.MOUSE_MODE_VISIBLE


func fire(target: Vector2) -> void:
	if not has_weapon() or controls_blocked() or shop.held_item or _reload_time > 0 or shop.outfit.current != Poses.Action.IDLE:
		return
	if not game.arsenal.has_round(game._equipped):
		action(&"reload_revolver")
		return
	if game._equipped == Arsenal.GATLING and game._gatling_elapsed < game.GATLING_WARMUP:
		return
	before_attack()
	game._try_fire(target, visitor, _resolve_shot)


func _resolve_shot(_muzzle: Vector2, _direction: Vector2, _damage: int, _spread: float) -> void:
	pass


func surface_contact(sprite: Sprite2D, origin: Vector2, ray: Vector2, limit: float) -> float:
	return Contact.sprite_contact(sprite, origin, ray, limit)


func shot_surfaces() -> Array:
	return []


func shot_opponents() -> Array:
	return []


class FirstContact:
	var distance := 480.0
	var surface: Sprite2D
	var npc: Combat


func _first_contact(origin: Vector2, ray: Vector2, surfaces: Array, opponents: Array) -> FirstContact:
	var hit := FirstContact.new()
	for surface: Sprite2D in surfaces:
		var distance := surface_contact(surface, origin, ray, hit.distance)
		if distance < hit.distance:
			hit.surface = surface
			hit.distance = distance
	for npc: Combat in opponents:
		if not npc or npc.behavior == Combat.Behavior.DEAD:
			continue
		var distance := Contact.rig_contact(npc.rig, origin, ray, hit.distance)
		if distance < hit.distance:
			hit.npc = npc
			hit.surface = null
			hit.distance = distance
	return hit


func trace_shot(muzzle: Vector2, direction: Vector2, damage: int, spread: float,
		on_surface: Callable, on_hit: Callable) -> void:
	var surfaces := shot_surfaces()
	var opponents := shot_opponents()
	var chest := visitor.to_global(visitor.aim_center)
	var angles: Array = game.PELLET_ANGLES if game._equipped == Arsenal.SHOTGUN else [0.0]
	var hits := {}
	var struck_surfaces := {}
	for angle: float in angles:
		var ray := direction.rotated(angle * spread)
		var origin := Contact.shot_start(chest, muzzle, ray)
		var hit := _first_contact(origin, ray, surfaces, opponents)
		if hit.npc:
			hits[hit.npc] = hits.get(hit.npc, 0) + damage
		elif hit.surface:
			struck_surfaces[hit.surface] = true
		var tracer := Streak.new()
		tracer.position = muzzle
		tracer.rotation = ray.angle()
		tracer.length_px = maxf(1, hit.distance - origin.distance_to(muzzle))
		shop.get_node("Room").add_child(tracer)
	for npc: Combat in hits:
		var was_alive := npc.behavior != Combat.Behavior.DEAD
		on_hit.call(npc, hits[npc], game._equipped)
		if was_alive and npc.behavior == Combat.Behavior.DEAD:
			game.aim_cursor.show_hit_result(true)
	for surface: Sprite2D in struck_surfaces:
		on_surface.call(surface)


func can_reload() -> bool:
	return game and not controls_blocked() and not shop.held_item and _reload_time == 0 and game.has_reload_supply()


func action(key: StringName) -> bool:
	if controls_blocked() or shop.held_item or not game:
		return false
	if key == &"melee_attack":
		if shop.outfit.current == Poses.Action.MELEE:
			shop.outfit.queue_punch()
		elif shop.outfit.current == Poses.Action.IDLE:
			before_attack()
			game.sidearm.hide()
			shop.outfit.play(Poses.Action.MELEE)
		return true
	if key == &"reload_revolver":
		if can_reload():
			_reload_time = game.RELOAD_DURATION
		return true
	var gun: Texture2D = game.arsenal.item_for_action(key)
	if gun and Arsenal.SHOT_DAMAGE.has(gun) and game.arsenal.can_equip(gun):
		_reload_time = 0
		game._equip(gun)
		return true
	return false


func handle_weapon_input(event: InputEvent) -> bool:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		if game:
			game._reset_gatling()
		fire(visitor.get_canvas_transform().affine_inverse() * event.position)
		return true
	for key: StringName in Arsenal.EQUIP_ACTIONS:
		if event.is_action_pressed(key) and action(key):
			return true
	for key: StringName in [&"melee_attack", &"reload_revolver"]:
		if event.is_action_pressed(key) and action(key):
			return true
	return false


func advance_armed_guard(guard: Combat, firearm: Firearm, delta: float) -> void:
	var actor := guard.rig
	if not guard.ready_to_engage() or shop.vitals.health <= 0:
		firearm.lower_weapon(actor)
		return
	if Combat.force_melee_counter:
		firearm.lower_weapon(actor)
		guard.patrol_step(visitor.position, 78.0, delta, true, visitor, true, false)
		return
	var chest := actor.to_global(actor.aim_center)
	var target := visitor.body.to_global(visitor.aim_center)
	var gun := firearm.loadout.gun
	var reach: float = game.firearm_range(gun, target, target.direction_to(chest), visitor) if game else shop.room_size.length()
	reach *= Firearm.Weapons.RANGE_FACTOR
	var distance := chest.distance_to(target)
	var hold_range := reach + (Firearm.Weapons.HOLSTER_MARGIN if actor is Firearm.WeaponRig and actor.weapon and actor.weapon.visible else 0.0)
	var can_aim := distance <= hold_range and Combat.sight_clear(actor, visitor, visitor.collision_mask)
	if not can_aim or distance > 96.0:
		guard.patrol_step(visitor.position, 78.0, delta, false, visitor, true, false)
	else:
		actor.advance_walk(0)
	if can_aim:
		firearm.aim_and_fire(actor, delta, target, reach, shop.vitals, guard_shot)
	else:
		firearm.lower_weapon(actor)


func guard_shot(firearm: Firearm, actor: CharacterRig, chest: Vector2, muzzle: Vector2,
		direction: Vector2, reach: float) -> void:
	var gun := firearm.loadout.gun
	var angles: Array = Arsenal.PELLET_ANGLES if gun == Arsenal.SHOTGUN else [0.0]
	var damage := 0
	var trails := PackedVector2Array()
	for angle: float in angles:
		var ray := direction.rotated(angle)
		var lead := maxf(0.0, (muzzle - chest).dot(ray))
		var start := muzzle - ray * lead
		var limit := sqrt(maxf(0.0, reach * reach - chest.distance_squared_to(start)))
		# Counters and walls collide at their floor footprints. Character hits use the drawn sprites.
		var floor_start := start + actor.global_position - chest
		var query := PhysicsRayQueryParameters2D.create(floor_start, floor_start + ray * limit, visitor.collision_mask, [actor.get_rid(), visitor.get_rid()])
		query.hit_from_inside = true
		var wall := actor.get_world_2d().direct_space_state.intersect_ray(query)
		if not wall.is_empty():
			limit = floor_start.distance_to(wall.position)
		var contact := Contact.rig_contact(visitor, start, ray, limit)
		var end := minf(contact, limit)
		if _bystander_in_line(actor, start, ray, end):
			return
		trails.append(ray * maxf(0, end - lead))
		if is_finite(contact):
			damage += firearm.loadout.damage
	if not firearm.loadout.spend_round():
		return
	firearm.fire(actor)
	for trail in trails:
		if not trail.is_zero_approx():
			var tracer := Streak.new()
			tracer.position = muzzle
			tracer.rotation = trail.angle()
			tracer.length_px = trail.length()
			shop.get_node("Room").add_child(tracer)
	if damage > 0:
		shop.vitals.take_damage(firearm.hit_damage(damage), gun)
		visitor.flash_on_hit()


func _bystander_in_line(shooter: CharacterRig, start: Vector2, ray: Vector2, limit: float) -> bool:
	for body in shop.get_node("Room").get_children():
		if body is CharacterRig and body != shooter and body != visitor and body.is_visible_in_tree():
			if is_finite(Contact.rig_contact(body, start, ray, limit)):
				return true
	return false
