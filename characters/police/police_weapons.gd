extends RefCounted

const Guns := preload("res://characters/polo_man/arsenal.gd")
const RANGE_FACTOR := 0.9
const HOLSTER_MARGIN := 32.0
const DRAW_TIME := 0.5
const DAMAGE_FACTOR := 0.90
# Percent receiving at least grade I, II or III at each wanted level.
const AMMO_CHANCES := [
	[0, 0, 0], [20, 0, 0], [45, 10, 0], [70, 30, 5], [90, 55, 20], [100, 85, 55],
]
const TIERS := [
	[Guns.PISTOL],
	[Guns.REVOLVER, Guns.SHOTGUN, Guns.PISTOL],
	[Guns.UZI, Guns.CARBINE],
	[Guns.CARBINE, Guns.AK47, Guns.SNIPER],
]
# Seconds between shots and maximum angular error in degrees.
const INTERVAL := {Guns.PISTOL: 1.25, Guns.REVOLVER: 1.25, Guns.SHOTGUN: 1.45,
		Guns.UZI: 0.32, Guns.CARBINE: 0.48, Guns.AK47: 0.38, Guns.SNIPER: 2.1}
const SPREAD := {Guns.PISTOL: 18.0, Guns.REVOLVER: 14.0, Guns.SHOTGUN: 12.0,
		Guns.UZI: 17.0, Guns.CARBINE: 10.0, Guns.AK47: 12.0, Guns.SNIPER: 4.0}
const SOUND := {
	Guns.PISTOL: preload("res://characters/items/pistol_shot.wav"),
	Guns.REVOLVER: preload("res://characters/items/revolver_shot.wav"),
	Guns.SHOTGUN: preload("res://characters/items/shotgun_shot.wav"),
	Guns.UZI: preload("res://characters/items/uzi_shot.wav"),
	Guns.CARBINE: preload("res://characters/items/carbine_shot.wav"),
	Guns.AK47: preload("res://characters/items/ak47_shot.wav"),
	Guns.SNIPER: preload("res://characters/items/carbine_shot.wav"),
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


static func for_officer(level: int, appearance_seed: int) -> Texture2D:
	var pool: Array = TIERS[clampi(level - 2, 0, TIERS.size() - 1)]
	return pool[posmod(appearance_seed, pool.size())]


static func ammo_for_officer(stars: int, percentile: int) -> int:
	var chances: Array = AMMO_CHANCES[clampi(stars, 1, AMMO_CHANCES.size()) - 1]
	for grade in range(chances.size(), 0, -1):
		if percentile < chances[grade - 1]:
			return grade
	return 0


func configure(model: Texture2D, stars: int, ammo_grade := 0) -> void:
	gun = model
	level = stars
	var grade := clampi(stars - 2, 0, 4)
	parts = 0
	interval = INTERVAL[gun]
	spread = deg_to_rad(float(SPREAD[gun]))
	ammo_level = ammo_grade
	var fitted_damage: int = Guns.SHOT_DAMAGE[gun]
	fitted_stats = {}
	if not UPGRADES.has(gun):
		# Models without workbench parts get internal accuracy and cycling upgrades.
		spread *= pow(0.86, grade)
		interval *= pow(0.92, grade)
	elif grade > 0:
		var upgrades: Array = UPGRADES[gun]
		for i in mini(grade, upgrades.size()):
			parts |= 1 << int(upgrades[i])
		var factory := _catalog_stats(0)
		fitted_stats = _catalog_stats(parts)
		spread *= float(fitted_stats.spread_deg) / float(factory.spread_deg)
		interval += float(fitted_stats.get("interval", 0)) - float(factory.get("interval", 0))
		fitted_damage += int(fitted_stats.get("damage", 0)) - int(factory.get("damage", 0))
	damage = roundi(Guns.damage_at_ammo_level(gun, fitted_damage, ammo_level) * DAMAGE_FACTOR)


func _catalog_stats(mask: int) -> Dictionary:
	match gun:
		Guns.PISTOL: return Guns.pistol_stats(mask)
		Guns.REVOLVER: return Rev.stats(mask)
		Guns.UZI: return Uzi.stats(mask)
		_: return Carbine.stats(mask)
