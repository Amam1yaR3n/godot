extends RefCounted
## Equipment and firing state for one armed officer, on the street or inside a shop.
const Weapons := preload("res://characters/police/police_weapons.gd")
const WeaponRig := preload("res://characters/npc_weapon_rig.gd")
const ArmedCharacter := preload("res://characters/armed_character.gd")

var loadout := Weapons.new()
var issued_rank := -1
var _issued_seed := -1
var shot_in := Weapons.DRAW_TIME
var aim_point := Vector2.INF
var _clerk_pistol: Sprite2D


func hit_damage(total: int) -> int:
	return 100 if WeaponRig.Combat.force_gun_counter and total > 0 else total


# Counter clerks use a plain character rig. Mount the existing service pistol only when needed.
func _aim_at(actor: CharacterRig, target: Vector2) -> Vector2:
	if actor is WeaponRig:
		return actor.aim_weapon(loadout, target)
	if not _clerk_pistol:
		_clerk_pistol = preload("res://characters/police/PolicePistol.tscn").instantiate()
		actor.grip(CharacterRig.Hand.RIGHT).add_child(_clerk_pistol)
	var direction := actor.to_local(target) - actor.aim_center
	actor.facing = WeaponRig.Combat.Contact.facing(direction)
	_clerk_pistol.scale.y = -1.0 if direction.x < 0 else 1.0
	actor.aim_hand_at(CharacterRig.Hand.RIGHT, target)
	_clerk_pistol.show()
	return _clerk_pistol.get_node("Muzzle").global_position


func fire(actor: CharacterRig) -> void:
	if actor is WeaponRig:
		actor.fire_weapon()
	else:
		_clerk_pistol.get_node("Muzzle").flash(1.0)
		_clerk_pistol.get_node("Shot").play()


func issue(officer: ArmedCharacter, stars: int, holster_on_change := true) -> void:
	var rank := officer.equipment_rank(stars)
	if rank == issued_rank and _issued_seed == officer.appearance_seed:
		return
	issued_rank = rank
	_issued_seed = officer.appearance_seed
	var gun := Weapons.gun_for(rank, officer.appearance_seed)
	var kit: Dictionary = Weapons.LOADOUTS[rank]
	officer.combat.carried_ammo_kind = Weapons.Guns.GUNS[gun].ammo
	if loadout.gun != gun or loadout.level != 2 + int(kit.mods):
		if holster_on_change:
			officer.holster_weapon()
		shot_in = Weapons.DRAW_TIME
		aim_point = Vector2.INF
	loadout.configure(gun, 2 + int(kit.mods), kit.ammo)


func lower_weapon(officer: CharacterRig) -> void:
	if officer is WeaponRig:
		officer.holster_weapon()
	elif _clerk_pistol:
		_clerk_pistol.hide()
		_clerk_pistol.queue_free()
		_clerk_pistol = null
	shot_in = Weapons.DRAW_TIME
	aim_point = Vector2.INF


func aim_and_fire(officer: CharacterRig, delta: float, actual_target: Vector2, fire_range: float,
		vitals: Weapons.PlayerVitals, resolve_shot: Callable) -> void:
	if loadout.reload_left > 0.0:
		lower_weapon(officer)
		loadout.advance_reload(delta)
		return
	var chest := officer.to_global(officer.aim_center)
	if chest.distance_squared_to(actual_target) > fire_range * fire_range:
		aim_point = Vector2.INF
		shot_in = maxf(0.0, shot_in - delta)
		_aim_at(officer, actual_target)
		return
	var target := aim_point
	if not target.is_finite():
		target = actual_target
		if shot_in - delta <= 0.18:
			var offset := target - chest
			target = chest + offset.rotated(loadout.roll_aim_error(vitals, offset.length()))
			aim_point = target
	var muzzle := _aim_at(officer, target)
	shot_in -= delta
	if shot_in > 0:
		return
	shot_in = loadout.interval
	aim_point = Vector2.INF
	var forward := chest.direction_to(target)
	var center_ray := muzzle.direction_to(target)
	if center_ray.dot(forward) <= 0:
		center_ray = forward
	resolve_shot.call(self, officer, chest, muzzle, center_ray, fire_range)

