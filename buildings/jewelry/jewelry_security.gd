extends "res://buildings/shop_fittings/shop_weapons.gd"

const Firearm := preload("res://characters/police/officer_firearm.gd")

var firearms: Dictionary[Combat, Firearm] = {}
var live_cameras: Array[Sprite2D] = []
var guards: Array[Combat] = []
var record: Dictionary


func setup(room, visit: Dictionary) -> void:
	shop = room
	game = shop.get_parent() if shop.get_parent().has_method("start_shop_robbery") else null
	visitor = shop.visitor
	record = visit
	var broken: Dictionary = record.get_or_add("broken_cameras", {})
	var absent: Dictionary = record.get_or_add("absent_guards", {})
	for node in shop.get_node("Room").get_children():
		if node.scene_file_path == CameraScene.resource_path:
			if broken.has(node.name):
				show_camera_damage(node, false)
			else:
				live_cameras.append(node)
		elif node.is_in_group(&"security_guards"):
			if absent.has(node.name):
				node.queue_free()
				continue
			var guard: Combat = node.get_node("Combat")
			guards.append(guard)
			var firearm := Firearm.new()
			firearm.issue(node, shop.security_stars())
			firearms[guard] = firearm
			shop._add_indoor_shadow(node)
			if shop.robbed:
				guard.start_police_duty(visitor)
	shop.outfit.strike.connect(_strike)


func begin_incident() -> void:
	if shop.robbed:
		return
	shop.robbed = true
	shop.bubbles.end_shop_service()
	record.away = 0.0
	for guard in guards:
		if not guard.fallen():
			guard.start_police_duty(visitor)
	if game:
		record.report_sequence = game.get_node("Wanted").report_major_robbery(game._shop_door.global_position, live_cameras.is_empty())


func _break_camera(camera: Sprite2D) -> void:
	if not live_cameras.has(camera):
		return
	begin_incident()
	live_cameras.erase(camera)
	record.broken_cameras[camera.name] = true
	show_camera_damage(camera, true)
	if live_cameras.is_empty() and game:
		game.get_node("Wanted").delay_major_robbery(record.report_sequence)


func advance(delta: float) -> void:
	shop.outfit.advance(delta)
	advance_weapons(delta)
	var stars: int = shop.security_stars() if shop.robbed else 0
	for guard in guards:
		if shop.robbed and not guard.fallen():
			if guard.behavior != Combat.Behavior.POLICE_DUTY:
				record.absent_guards.erase(guard.rig.name)
				guard.start_police_duty(visitor)
			_advance_armed_guard(guard, delta, stars)
		shop._place_shadow(guard.rig, guard.rig.get_node("IndoorShadow"))


func _advance_armed_guard(guard: Combat, delta: float, stars: int) -> void:
	var actor := guard.rig as Firearm.Officer
	var firearm := firearms[guard]
	if firearm.ammo_stars != stars:
		firearm.issue(actor, stars)
	if not guard.ready_to_engage() or shop.vitals.health <= 0:
		firearm.lower_weapon(actor)
		return
	var chest := actor.to_global(actor.aim_center)
	var target := visitor.body.to_global(visitor.aim_center)
	var gun := firearm.loadout.gun
	var reach: float = game.firearm_range(gun, target, target.direction_to(chest), visitor) if game else shop.room_size.length()
	reach *= Firearm.Weapons.RANGE_FACTOR
	var distance := chest.distance_to(target)
	var hold_range := reach + (Firearm.Weapons.HOLSTER_MARGIN if actor.weapon and actor.weapon.visible else 0.0)
	var can_aim := distance <= hold_range and Combat.sight_clear(actor, visitor, visitor.collision_mask)
	if not can_aim or distance > 96.0:
		guard.patrol_step(visitor.position, 78.0, delta, false, visitor, true, false)
	else:
		actor.advance_walk(0)
	if can_aim:
		firearm.aim_and_fire(actor, delta, target, reach, _guard_shot)
	else:
		firearm.lower_weapon(actor)


func _guard_shot(firearm: Firearm, actor: Firearm.Officer, chest: Vector2, muzzle: Vector2,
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
	actor.fire_weapon()
	for trail in trails:
		if not trail.is_zero_approx():
			var tracer := Streak.new()
			tracer.position = muzzle
			tracer.rotation = trail.angle()
			tracer.length_px = trail.length()
			shop.get_node("Room").add_child(tracer)
	if damage > 0:
		shop._officer_hit(damage, gun)


func _bystander_in_line(shooter: CharacterRig, start: Vector2, ray: Vector2, limit: float) -> bool:
	for body in shop.get_node("Room").get_children():
		if body is CharacterRig and body != shooter and body != visitor and body.is_visible_in_tree():
			if is_finite(Contact.rig_contact(body, start, ray, limit)):
				return true
	return false


func _resolve_shot(muzzle: Vector2, direction: Vector2, damage: int, spread: float) -> void:
	begin_incident()
	trace_shot(muzzle, direction, damage, spread, live_cameras, guards + [officer], _break_camera, _hit)


func _hit(npc: Combat, damage: int, gun: Texture2D = null) -> void:
	begin_incident()
	npc.take_hit(visitor, damage, gun != null, gun)
	if firearms.has(npc):
		(firearms[npc] as Firearm).lower_weapon(npc.rig)
	if npc == officer:
		if not npc.fallen():
			npc.start_police_duty(visitor)
	elif npc.fallen():
		record.absent_guards[npc.rig.name] = true


func _strike(kind: int) -> void:
	var nearest: Combat
	var best := INF
	for npc: Combat in guards + [officer]:
		if not npc or npc.fallen():
			continue
		var distance := Direction.distance_to_target(visitor, npc.rig)
		if distance < best:
			best = distance
			nearest = npc
	if nearest:
		_hit(nearest, Direction.DAMAGE[kind])
