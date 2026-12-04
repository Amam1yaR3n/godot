extends RefCounted

const CameraScene := preload("res://buildings/shop_fittings/walls/SecurityCamera.tscn")
const CameraSparks := preload("res://buildings/shop_fittings/walls/camera_sparks.gd")
const Combat := preload("res://characters/npc_combat.gd")
const Contact := preload("res://characters/npc_gun_contact.gd")
const Direction := preload("res://characters/melee_range.gd")
const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Streak := preload("res://characters/items/shot_streak.gd")
const Touch := preload("res://ui/touch/touch_controls.gd")
const Poses := preload("res://characters/polo_man/action_poses.gd")

var shop
var game
var visitor: CharacterRig
var officer: Combat
var _reload_time := 0.0


func has_weapon() -> bool:
	return game != null and Arsenal.SHOT_DAMAGE.has(game._equipped)


func aim_point() -> Vector2:
	if shop.touch and not shop.touch.aim_direction.is_zero_approx():
		return visitor.to_global(visitor.aim_center) + shop.touch.aim_direction * 400.0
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
	aim_cursor(aiming)
	if aiming:
		var target := aim_point()
		game.aim_at(target, visitor)
		if on_aim.is_valid():
			on_aim.call(target)
		if game._equipped in [Arsenal.UZI, Arsenal.CARBINE, Arsenal.AK47] and (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or (shop.touch and shop.touch.firing)):
			fire(target)
	elif game.sidearm.visible:
		game.sidearm.hide()
		visitor.rest_hand(CharacterRig.Hand.RIGHT)
		if hands_free:
			visitor.rest_hand(CharacterRig.Hand.LEFT)


func aim_cursor(active: bool) -> void:
	if not game:
		return
	var cursor = game.aim_cursor
	if active:
		var viewport_point := visitor.get_canvas_transform() * aim_point()
		cursor.global_position = cursor.get_canvas_transform().affine_inverse() * viewport_point
		cursor.scale = Vector2.ONE if shop.touch and shop.touch.aim_finger >= 0 else Vector2(2, 2) / visitor.get_viewport().get_stretch_transform().get_scale()
	if cursor.visible != active:
		cursor.visible = active
		if not active:
			cursor.clear_hit_result()
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if active else Input.MOUSE_MODE_VISIBLE


func fire(target: Vector2) -> void:
	if not has_weapon() or controls_blocked() or shop.held_item or _reload_time > 0 or shop.outfit.current != Poses.Action.IDLE:
		return
	if game._rounds[game._equipped] == 0:
		action(&"reload_revolver")
		return
	before_attack()
	game._try_fire(target, visitor, _resolve_shot)


func _resolve_shot(_muzzle: Vector2, _direction: Vector2, _damage: int, _spread: float) -> void:
	pass


func trace_shot(muzzle: Vector2, direction: Vector2, damage: int, spread: float,
		cameras: Array, opponents: Array, on_camera: Callable, on_hit: Callable) -> void:
	var chest := visitor.to_global(visitor.aim_center)
	var angles: Array = game.PELLET_ANGLES if game._equipped == Arsenal.SHOTGUN else [0.0]
	var hits := {}
	var struck_cameras := {}
	for angle: float in angles:
		var ray := direction.rotated(angle * spread)
		var origin := muzzle - ray * maxf(0, (muzzle - chest).dot(ray))
		var limit := 480.0
		var hit_camera: Sprite2D
		for camera: Sprite2D in cameras:
			var camera_distance := Contact.sprite_contact(camera, origin, ray, limit)
			if camera_distance < limit:
				hit_camera = camera
				limit = camera_distance
		var victim: Combat
		for npc: Combat in opponents:
			if not npc or npc.behavior == Combat.Behavior.DEAD:
				continue
			var distance := Contact.rig_contact(npc.rig, origin, ray, limit)
			if distance < limit:
				victim = npc
				limit = distance
		if victim:
			hits[victim] = hits.get(victim, 0) + damage
		elif hit_camera:
			struck_cameras[hit_camera] = true
		var tracer := Streak.new()
		tracer.position = muzzle
		tracer.rotation = ray.angle()
		tracer.length_px = maxf(1, limit - origin.distance_to(muzzle))
		shop.get_node("Room").add_child(tracer)
	for npc: Combat in hits:
		on_hit.call(npc, hits[npc], game._equipped)
		if npc.fallen():
			game.aim_cursor.show_hit_result(npc.behavior == Combat.Behavior.DEAD)
	for camera: Sprite2D in struck_cameras:
		on_camera.call(camera)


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
		if has_weapon() and _reload_time == 0 and game._rounds[game._equipped] < game._capacity[game._equipped] and game.arsenal.reserve[Arsenal.GUNS[game._equipped].ammo] > 0:
			_reload_time = game.RELOAD_DURATION
		return true
	var index := Touch.EQUIP.find(key)
	if index >= 0 and index < Arsenal.WEAPONS.size():
		_reload_time = 0
		game._equip(Arsenal.WEAPONS[index])
		return true
	return false


func handle_weapon_input(event: InputEvent) -> bool:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		fire(visitor.get_canvas_transform().affine_inverse() * event.position)
		return true
	for key: StringName in Touch.EQUIP:
		if event.is_action_pressed(key) and action(key):
			return true
	for key: StringName in [&"melee_attack", &"reload_revolver"]:
		if event.is_action_pressed(key) and action(key):
			return true
	return false
