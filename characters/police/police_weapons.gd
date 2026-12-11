extends RefCounted

const Guns := preload("res://characters/polo_man/arsenal.gd")
const PlayerVitals := preload("res://characters/polo_man/vitals.gd")
const MAX_WOUNDED_SPREAD_MULTIPLIER := 2.0
const CLOSE_AIM_DISTANCE := 80.0
# Fraction of the initial spread growth retained beyond close range.
const DISTANT_SPREAD_GROWTH := 0.09
const RANGE_FACTOR := 0.9
const HOLSTER_MARGIN := 32.0
const DRAW_TIME := 0.5
const DAMAGE_FACTOR := 0.90
const Armor := preload("res://characters/armor/body_armor.gd")
const SIDEARMS := [Guns.PISTOL, Guns.REVOLVER]
# Police use their wanted level. Security roles select a fixed row.
const LOADOUTS := [
	{"guns": SIDEARMS, "mods": 0, "ammo": 0, "armor": -1},
	{"guns": SIDEARMS, "mods": 0, "ammo": 0, "armor": -1},
	{"guns": SIDEARMS, "mods": 0, "ammo": 0, "armor": Armor.Model.B01},
	{"guns": [Guns.PISTOL, Guns.REVOLVER, Guns.SHOTGUN], "mods": 0, "ammo": 1, "armor": Armor.Model.B01},
	{"guns": [Guns.REVOLVER, Guns.UZI, Guns.SHOTGUN, Guns.CARBINE], "mods": 1, "ammo": 1, "armor": Armor.Model.D24},
	{"guns": [Guns.UZI, Guns.SHOTGUN, Guns.CARBINE, Guns.AK47], "mods": 1, "ammo": 1, "armor": Armor.Model.P30},
	{"guns": [Guns.SHOTGUN, Guns.CARBINE, Guns.AK47], "mods": 2, "ammo": 2, "armor": Armor.Model.P30},
]
# Seconds between shots and maximum angular error in degrees.
const INTERVAL := {Guns.PISTOL: 1.25, Guns.REVOLVER: 1.25, Guns.SHOTGUN: 1.45,
		Guns.UZI: 0.32, Guns.CARBINE: 0.48, Guns.AK47: 0.38}
const SPREAD := {Guns.PISTOL: 18.0, Guns.REVOLVER: 14.0, Guns.SHOTGUN: 12.0,
		Guns.UZI: 17.0, Guns.CARBINE: 10.0, Guns.AK47: 12.0}
const SOUND := {
	Guns.PISTOL: preload("res://characters/items/pistol_shot.wav"),
	Guns.REVOLVER: preload("res://characters/items/revolver_shot.wav"),
	Guns.SHOTGUN: preload("res://characters/items/shotgun_shot.wav"),
	Guns.UZI: preload("res://characters/items/uzi_shot.wav"),
	Guns.CARBINE: preload("res://characters/items/carbine_shot.wav"),
	Guns.AK47: preload("res://characters/items/ak47_shot.wav"),
}

const Rev := Guns.RevolverParts
const Uzi := Guns.UziParts
const Carbine := Guns.CarbineParts
# Each step adds a compatible part in a different slot.
const UPGRADES := {
	Guns.PISTOL: [Guns.Part.RUBBER_GRIP, Guns.Part.TRIGGER, Guns.Part.HEAVY_SLIDE, Guns.Part.RACE_SIGHT],
	Guns.REVOLVER: [Rev.Part.DOTS, Rev.Part.RUBBER, Rev.Part.LONG, Rev.Part.PACED],
	Guns.UZI: [Uzi.Part.DOTS, Uzi.Part.WIRE, Uzi.Part.RUBBER],
	Guns.CARBINE: [Carbine.Part.BEAD, Carbine.Part.GROOVED, Carbine.Part.LONG_BARREL, Carbine.Part.WALNUT],
}

var gun: Texture2D = Guns.PISTOL
var level := 2
var parts := 0
var interval: float = INTERVAL[Guns.PISTOL]
var spread := deg_to_rad(float(SPREAD[Guns.PISTOL]))
var ammo_level := 0
var damage := roundi(Guns.SHOT_DAMAGE[Guns.PISTOL] * DAMAGE_FACTOR)
var fitted_stats := {}
var capacity := 0
var rounds := 0
var reload_left := 0.0
var _reload_time := 0.0


func _init() -> void:
	configure(gun, level)


func spend_round() -> bool:
	if rounds <= 0 or reload_left > 0.0:
		return false
	rounds -= 1
	if rounds == 0:
		reload_left = _reload_time
	return true


func advance_reload(delta: float) -> void:
	if reload_left <= 0.0:
		return
	reload_left -= delta
	while reload_left <= 0.000001:
		if gun != Guns.SHOTGUN:
			rounds = capacity
		else:
			rounds += 1
		if rounds >= capacity:
			reload_left = 0.0
			return
		reload_left += Guns.ShotgunParts.insert_time(fitted_stats.side, true, rounds, fitted_stats)


func save_magazine() -> Dictionary:
	return {"gun": gun.resource_path, "rounds": rounds, "reload_left": reload_left}


func restore_magazine(saved: Dictionary) -> void:
	if saved.get("gun") == gun.resource_path:
		rounds = clampi(saved.rounds, 0, capacity)
		reload_left = saved.reload_left


func roll_aim_error(vitals: PlayerVitals, distance: float) -> float:
	var health_fraction := clampf(vitals.health / (vitals.BASE_CAP + vitals.extra_health), 0.0, 1.0)
	var max_error := spread * lerpf(MAX_WOUNDED_SPREAD_MULTIPLIER, 1.0, health_fraction)
	var distance_scale := CLOSE_AIM_DISTANCE / maxf(distance, CLOSE_AIM_DISTANCE)
	max_error *= lerpf(DISTANT_SPREAD_GROWTH, 1.0, distance_scale)
	return randf_range(-max_error, max_error)


static func gun_for(rank: int, appearance_seed: int) -> Texture2D:
	var pool: Array = LOADOUTS[rank].guns
	return pool[posmod(hash(appearance_seed), pool.size())]


func configure(model: Texture2D, stars: int, ammo_grade := 0, fitted_parts := -1) -> void:
	if not INTERVAL.has(model):
		return
	var new_weapon := model != gun or capacity == 0
	gun = model
	level = stars
	var grade := clampi(stars - 2, 0, 4)
	parts = 0
	interval = INTERVAL[gun]
	spread = deg_to_rad(float(SPREAD[gun]))
	ammo_level = ammo_grade
	var fitted_damage: int = Guns.SHOT_DAMAGE[gun]
	if not UPGRADES.has(gun):
		# Models without workbench parts get internal accuracy and cycling upgrades.
		spread *= pow(0.86, grade)
		interval *= pow(0.92, grade)
	elif fitted_parts >= 0:
		parts = fitted_parts
	elif grade > 0:
		var upgrades: Array = UPGRADES[gun]
		for i in mini(grade, upgrades.size()):
			parts |= 1 << int(upgrades[i])
	fitted_stats = Guns.weapon_stats(gun, parts)
	if parts != 0:
		var factory := Guns.weapon_stats(gun, 0)
		spread *= float(fitted_stats.spread_deg) / float(factory.spread_deg)
		interval += float(fitted_stats.get("interval", 0)) - float(factory.get("interval", 0))
		fitted_damage += int(fitted_stats.get("damage", 0)) - int(factory.get("damage", 0))
	damage = roundi(Guns.damage_at_ammo_level(gun, fitted_damage, ammo_level) * DAMAGE_FACTOR)
	var was_full := rounds == capacity
	capacity = fitted_stats.capacity
	rounds = capacity if new_weapon or was_full else mini(rounds, capacity)
	if new_weapon or rounds == capacity:
		reload_left = 0.0
	if gun == Guns.SHOTGUN:
		_reload_time = Guns.ShotgunParts.insert_time(fitted_stats.side, true, 0, fitted_stats)
	else:
		_reload_time = fitted_stats.reload + float(fitted_stats.get("empty_reload", 0.0))
