extends "res://buildings/shop_fittings/shop_weapons.gd"

var firearms: Dictionary[Combat, Firearm] = {}
var live_cameras: Array[Sprite2D] = []
var guards: Array[Combat] = []
var record: Dictionary


func setup(room, visit: Dictionary) -> void:
	shop = room
	game = shop.get_parent() if shop.get_parent().has_method("start_shop_robbery") else null
	visitor = shop.visitor
	record = visit
	shop.outfit.strike.connect(_strike)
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
			firearm.issue(node, shop.GUARD_RANK)
			firearms[guard] = firearm
			shop._add_indoor_shadow(node)
			if shop.robbed:
				guard.start_police_duty(visitor)


func begin_incident() -> void:
	if shop.robbed:
		return
	shop.bubbles.end_shop_service()
	record.away = 0.0
	if not shop.high_value:
		if game:
			game._report_jewelry_robbery(shop, false)
		else:
			shop.robbed = true
		return
	shop.robbed = true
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
	advance_weapons(delta, true, _threat)
	for guard in guards:
		if shop.robbed and not guard.fallen():
			if guard.behavior != Combat.Behavior.POLICE_DUTY:
				record.absent_guards.erase(guard.rig.name)
				guard.start_police_duty(visitor)
			var firearm := firearms[guard]
			advance_armed_guard(guard, firearm, delta)
		shop._place_shadow(guard.rig, guard.rig.get_node("IndoorShadow"))


func _threat(target: Vector2) -> void:
	if shop._cashier.frame == 2 or shop.handover_active:
		return
	var origin := visitor.to_global(visitor.aim_center)
	var ray := origin.direction_to(target)
	var limit := minf(Combat.AIM_RADIUS, origin.distance_to(target) + 1)
	var distance := Contact.rig_contact(shop.bubbles.clerk, origin, ray, limit)
	if is_finite(distance) and distance < _first_contact(origin, ray, shot_surfaces(), shot_opponents()).distance:
		begin_incident()
		shop.start_handover()


func shot_surfaces() -> Array:
	return live_cameras + shop.intact_panes


func shot_opponents() -> Array:
	return guards + officers


func _resolve_shot(muzzle: Vector2, direction: Vector2, damage: int, spread: float) -> void:
	begin_incident()
	trace_shot(muzzle, direction, damage, spread, _hit_surface, _hit)


func surface_contact(sprite: Sprite2D, origin: Vector2, ray: Vector2, limit: float) -> float:
	if sprite.name != &"Glass":
		return super(sprite, origin, ray, limit)
	# Clear parts of a pane stop shots too. Its polygon is the one used to paint the glass.
	var outline: PackedVector2Array = sprite.get_parent().get_meta("pane_outline")
	var start := sprite.to_local(origin) - sprite.offset
	if Geometry2D.is_point_in_polygon(start, outline):
		return 0.0
	var end := sprite.to_local(origin + ray * limit) - sprite.offset
	var closest := INF
	var prev := outline[-1]
	for point in outline:
		var hit = Geometry2D.segment_intersects_segment(start, end, prev, point)
		if hit != null:
			closest = minf(closest, origin.distance_to(sprite.to_global(sprite.offset + hit)))
		prev = point
	return closest


func _hit_surface(sprite: Sprite2D) -> void:
	if sprite.name == &"Glass":
		shop.break_pane(sprite)
	else:
		_break_camera(sprite)


func _hit(npc: Combat, damage: int, gun: Texture2D = null) -> void:
	begin_incident()
	npc.take_hit(visitor, damage, gun != null, gun)
	if firearms.has(npc):
		(firearms[npc] as Firearm).lower_weapon(npc.rig)
	if officers.has(npc):
		if not npc.fallen():
			npc.start_police_duty(visitor)
	elif npc.fallen():
		record.absent_guards[npc.rig.name] = true


func _strike(kind: int) -> void:
	var nearest: Combat
	var best := INF
	for npc: Combat in guards + officers:
		if not npc or npc.fallen():
			continue
		var distance := Direction.distance_to_target(visitor, npc.rig)
		if distance < best:
			best = distance
			nearest = npc
	var hit_pane: Sprite2D
	for pane: Sprite2D in shop.intact_panes:
		var fixture := pane.get_parent() as Sprite2D
		var half_width := float(fixture.get_meta("width")) * 0.5
		var local := fixture.to_local(visitor.global_position)
		var point := local.clamp(Vector2(-half_width,-15), Vector2(half_width,0))
		var distance := Direction.distance_to_point(visitor, fixture.to_global(point))
		if distance < best:
			best = distance
			hit_pane = pane
	if hit_pane:
		shop.break_pane(hit_pane)
	elif nearest:
		_hit(nearest, Direction.DAMAGE[kind])
