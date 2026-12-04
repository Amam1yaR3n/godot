extends RefCounted
## Equipment and firing state for one armed officer, on the street or inside a shop.
const Weapons := preload("res://characters/police/police_weapons.gd")
const Officer := preload("res://characters/police/officer.gd")

var loadout := Weapons.new()
var ammo_stars := 0
var shot_in := Weapons.DRAW_TIME
var aim_point := Vector2.INF


func issue(officer: Officer, stars: int, holster_on_change := true) -> void:
	var rank := clampi(stars + officer.equipment_rank_bonus, 1, Weapons.AMMO_CHANCES.size())
	var gun := Weapons.for_officer(rank, officer.appearance_seed)
	officer.combat.carried_ammo_kind = Weapons.Guns.GUNS[gun].ammo
	var change_weapon := loadout.level != rank or loadout.gun != gun
	if not change_weapon and ammo_stars == stars:
		return
	if change_weapon:
		if holster_on_change:
			officer.holster_weapon()
		shot_in = Weapons.DRAW_TIME
		aim_point = Vector2.INF
	ammo_stars = stars
	var percentile := posmod(hash(officer.appearance_seed), 100)
	loadout.configure(gun, rank, Weapons.ammo_for_officer(stars, percentile))


func lower_weapon(officer: Officer) -> void:
	officer.holster_weapon()
	shot_in = Weapons.DRAW_TIME
	aim_point = Vector2.INF


func aim_and_fire(officer: Officer, delta: float, actual_target: Vector2, fire_range: float, resolve_shot: Callable) -> void:
	var chest := officer.to_global(officer.aim_center)
	if chest.distance_squared_to(actual_target) > fire_range * fire_range:
		aim_point = Vector2.INF
		shot_in = maxf(0.0, shot_in - delta)
		officer.aim_weapon(loadout, actual_target)
		return
	var target := aim_point
	if not target.is_finite():
		target = actual_target
		if shot_in - delta <= 0.18:
			var spread := loadout.spread
			target = chest + (target - chest).rotated(randf_range(-spread, spread))
			aim_point = target
	var muzzle := officer.aim_weapon(loadout, target)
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

