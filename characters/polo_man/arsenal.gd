extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")
## Player-owned inventory shared by the street and the Ridge Arms counter.
signal changed
signal carry_changed(previous: Texture2D, current: Texture2D)

const RevolverParts := preload("res://characters/items/revolver_parts.gd")
const SniperParts := preload("res://characters/items/sniper_parts.gd")
const ShotgunParts := preload("res://characters/items/shotgun_parts.gd")
const AkParts := preload("res://characters/items/ak_parts.gd")
const CarbineParts := preload("res://characters/items/carbine_parts.gd")
const UziParts := preload("res://characters/items/uzi_parts.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const CloudSave := preload("res://web/cloud_save.gd")
const PISTOL := preload("res://characters/items/sidearm.png")
const REVOLVER := preload("res://characters/items/revolver.png")
const UZI := preload("res://characters/items/uzi.png")
const CARBINE := preload("res://characters/items/carbine.png")
const SHOTGUN := preload("res://characters/items/shotgun.png")
const AK47 := preload("res://characters/items/ak47.png")
const SNIPER := preload("res://characters/items/sniper.png")
const GATLING := preload("res://characters/items/gatling.tres")
const GATLING_CAPACITY := 300
const PELLET_ANGLES := [-0.14, -0.095, -0.045, 0.0, 0.05, 0.10, 0.145]
const SHOT_DAMAGE := {PISTOL: 22, REVOLVER: 32, UZI: 15, CARBINE: 26, AK47: 29, SHOTGUN: 9, SNIPER: 100, GATLING: 16}
const RIFLE_ART := {
	GATLING: {"grip": Vector2(11, 16), "forend": Vector2(33, 5), "muzzle": Vector2(83, 15)},
	SNIPER: {"grip": Vector2(25, 20), "forend": Vector2(51, 17), "muzzle": Vector2(88, 12)},
	CARBINE: {"grip": Vector2(20, 13), "forend": Vector2(40, 9), "muzzle": Vector2(63, 6)},
	AK47: {"grip": Vector2(22, 14), "forend": Vector2(48, 9), "muzzle": Vector2(71, 7)},
}
const SHOTGUN_GRIP := Vector2(23, 13)
const PUMP_REST := Vector2(49, 10) - SHOTGUN_GRIP
const SHORT_GUNS := [PISTOL, REVOLVER, UZI]
const LONG_GUNS := [CARBINE, SHOTGUN, AK47, SNIPER, GATLING]
const WEAPONS := [PISTOL, REVOLVER, UZI, CARBINE, SHOTGUN, AK47, SNIPER]
const GRENADE := preload("res://characters/items/explosives/grenade.png")
const STICKY := preload("res://characters/items/explosives/sticky.png")
const EXPLOSIVES := [GRENADE, STICKY]
const GUN_SLOT_ACTIONS := [&"equip_short_gun", &"equip_long_gun"]
const EQUIP_ACTIONS := GUN_SLOT_ACTIONS + [&"equip_grenade", &"equip_sticky"]
const EXPLOSIVE_DATA := {
	GRENADE: {"name":"手雷", "price":60, "limit":5, "radius":108.0, "damage":80, "preview":preload("res://characters/items/explosives/grenade_counter.png")},
	STICKY: {"name":"黏弹", "price":100, "limit":3, "radius":96.0, "damage":100, "preview":preload("res://characters/items/explosives/sticky_counter.png")},
}
enum Ammo { PISTOL, REVOLVER, SMG, RIFLE, SHELL, GATLING }
const AMMO_PREVIEWS := {
	Ammo.PISTOL: preload("res://buildings/ridge_arms/workbench/ammo/pistol.png"),
	Ammo.REVOLVER: preload("res://buildings/ridge_arms/workbench/ammo/revolver.png"),
	Ammo.SMG: preload("res://buildings/ridge_arms/workbench/ammo/smg.png"),
	Ammo.RIFLE: preload("res://buildings/ridge_arms/workbench/ammo/rifle.png"),
	Ammo.SHELL: preload("res://buildings/ridge_arms/workbench/ammo/shell.png"),
	Ammo.GATLING: GATLING,
}
const AMMO_DAMAGE_PERCENT := [0, 20, 40, 60]
const AMMO_LEVEL_NAMES := ["普通", "Ⅰ", "Ⅱ", "Ⅲ"]
const AMMO_UPGRADE_FEES := [3000, 6000, 12000]
const RIFLE_UPGRADE_FEES := [4500, 9000, 18000]
# Reserve counts exclude loaded rounds. Rifles share the same reserve.
const AMMO := [
	{"name":"手枪弹", "limit":100, "box":50, "price":29},
	{"name":"左轮弹", "limit":100, "box":50, "price":38},
	{"name":"冲锋枪弹", "limit":300, "box":50, "price":34},
	{"name":"步枪弹", "limit":300, "box":30, "price":26},
	{"name":"霰弹", "limit":100, "box":10, "price":18},
	{"name":"加特林子弹", "limit":GATLING_CAPACITY, "box":30, "price":26},
]
const GUNS := {
	PISTOL: {"name":"半自动手枪", "price":0, "ammo":Ammo.PISTOL, "capacity":12},
	REVOLVER: {"name":"左轮手枪", "price":320, "ammo":Ammo.REVOLVER, "capacity":6},
	UZI: {"name":"乌兹冲锋枪", "price":650, "ammo":Ammo.SMG, "capacity":24},
	CARBINE: {"name":"卡宾步枪", "price":900, "ammo":Ammo.RIFLE, "capacity":15},
	SHOTGUN: {"name":"泵动霰弹枪", "price":350, "ammo":Ammo.SHELL, "capacity":6},
	AK47: {"name":"AK 步枪", "price":1250, "ammo":Ammo.RIFLE, "capacity":30},
	SNIPER: {"name":"狙击步枪", "price":1600, "ammo":Ammo.RIFLE, "capacity":5},
}
enum Slot { OPTIC, MAGAZINE, MUZZLE, TRIGGER, SLIDE, GRIP }
enum Part {
	OPTIC, MAGAZINE, SUPPRESSOR, TRIGGER, SLIDE, WIDE_OPTIC, LONG_MAGAZINE, QUIET_MUZZLE, FLAT_TRIGGER, HEAVY_SLIDE,
	RACE_SIGHT, HOODED_OPTIC, FLUSH_MAG, FINGER_MAG, SHORT_MAG, MUZZLE_RING, POCKET_MUZZLE, PACED_TRIGGER,
	ANGLED_TRIGGER, LIGHT_SLIDE, RIDGE_SLIDE, SERVICE_SLIDE, RUBBER_GRIP, SLIM_GRIP, WALNUT_GRIP,
}
const MIN_RELOAD := 0.45
const MIN_INTERVAL := 0.11
const MIN_SPREAD_DEG := 0.8
const DRAW_ORDER := [Slot.SLIDE, Slot.GRIP, Slot.OPTIC, Slot.MAGAZINE, Slot.MUZZLE, Slot.TRIGGER]
const SLOT_NAMES := ["瞄准镜", "弹匣", "枪口", "扳机", "滑套", "握把"]
const PARTS := [
	{"slot":Slot.OPTIC, "name":"低位反射镜", "price":80, "changes":{"reach": 128},
	 "effects": ["游戏射程 480 px", "游戏射程 528 px", "游戏射程 576 px"],
	 "upgrades": [
		{"price":1250, "changes":{"reach": 176}},
		{"price":3200, "changes":{"reach": 224}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"快换扩容弹匣", "price":65, "changes":{"capacity": 6, "reload": -0.26},
	 "effects": ["18 发，换弹 0.86 秒", "18 发，换弹 0.70 秒", "20 发，换弹 0.54 秒"],
	 "upgrades": [
		{"price":1435, "changes":{"capacity": 6, "reload": -0.42}},
		{"price":3600, "changes":{"capacity": 8, "reload": -0.58}},
	 ]},
	{"slot":Slot.MUZZLE, "name":"短款消音器", "price":120, "changes":{"noise": -0.65},
	 "effects": ["游戏枪声半径为原厂的 35%", "游戏枪声半径为原厂的 26%", "游戏枪声半径为原厂的 18%"],
	 "upgrades": [
		{"price":1500, "changes":{"noise": -0.74}},
		{"price":3900, "changes":{"noise": -0.82}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"竞赛扳机", "price":75, "changes":{"interval": -0.09},
	 "effects": ["最短开火间隔 0.15 秒", "最短开火间隔 0.13 秒", "最短开火间隔 0.11 秒"],
	 "upgrades": [
		{"price":1550, "changes":{"interval": -0.11}},
		{"price":4150, "changes":{"interval": -0.13}},
	 ]},
	{"slot":Slot.SLIDE, "name":"平衡滑套", "price":95, "changes":{"damage": 6, "spread_deg": -2.5},
	 "effects": ["伤害 28，散布 2.5°", "伤害 30，散布 2.0°", "伤害 32，散布 1.5°"],
	 "upgrades": [
		{"price":1750, "changes":{"damage": 8, "spread_deg": -3}},
		{"price":4500, "changes":{"damage": 10, "spread_deg": -3.5}},
	 ]},
	{"slot":Slot.OPTIC, "name":"圆窗瞄具", "price":90, "changes":{"reach": 72, "spread_deg": -1},
	 "effects": ["射程 424 px，散布 4°", "射程 448 px，散布 3.3°", "射程 472 px，散布 2.6°"],
	 "upgrades": [
		{"price":1300, "changes":{"reach": 96, "spread_deg": -1.7}},
		{"price":3250, "changes":{"reach": 120, "spread_deg": -2.4}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"加长弹匣", "price":100, "changes":{"capacity": 12, "reload": 0.26},
	 "effects": ["24 发，换弹 1.38 秒", "28 发，换弹 1.32 秒", "32 发，换弹 1.26 秒"],
	 "upgrades": [
		{"price":1650, "changes":{"capacity": 16, "reload": 0.2}},
		{"price":4300, "changes":{"capacity": 20, "reload": 0.14}},
	 ]},
	{"slot":Slot.MUZZLE, "name":"方壳消音器", "price":145, "changes":{"noise": -0.8, "reach": -24},
	 "effects": ["枪声半径为原厂的 20%，射程 328 px", "枪声半径为原厂的 14%，射程 340 px", "枪声半径为原厂的 10%，射程 352 px"],
	 "upgrades": [
		{"price":1850, "changes":{"noise": -0.86, "reach": -12}},
		{"price":4750, "changes":{"noise": -0.9, "reach": 0}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"直面扳机", "price":70, "changes":{"interval": -0.05, "spread_deg": -0.6},
	 "effects": ["间隔 0.19 秒，散布 4.4°", "间隔 0.17 秒，散布 3.6°", "间隔 0.15 秒，散布 2.8°"],
	 "upgrades": [
		{"price":1350, "changes":{"interval": -0.07, "spread_deg": -1.4}},
		{"price":3450, "changes":{"interval": -0.09, "spread_deg": -2.2}},
	 ]},
	{"slot":Slot.SLIDE, "name":"配重滑套", "price":110, "changes":{"damage": 10, "interval": 0.03},
	 "effects": ["伤害 32，间隔 0.27 秒", "伤害 36，间隔 0.26 秒", "伤害 40，间隔 0.25 秒"],
	 "upgrades": [
		{"price":1850, "changes":{"damage": 14, "interval": 0.02}},
		{"price":4850, "changes":{"damage": 18, "interval": 0.01}},
	 ]},
	{"slot":Slot.OPTIC, "name":"双排竞速照门", "price":60, "changes":{"spread_deg": -1.8},
	 "effects": ["散布 3.2°", "散布 2.5°", "散布 1.8°"],
	 "upgrades": [
		{"price":1050, "changes":{"spread_deg": -2.5}},
		{"price":2650, "changes":{"spread_deg": -3.2}},
	 ]},
	{"slot":Slot.OPTIC, "name":"遮光长窗瞄具", "price":105, "changes":{"reach": 168, "spread_deg": 0.5},
	 "effects": ["射程 520 px，散布 5.5°", "射程 576 px，散布 5.2°", "射程 640 px，散布 5.0°"],
	 "upgrades": [
		{"price":1600, "changes":{"reach": 224, "spread_deg": 0.2}},
		{"price":4250, "changes":{"reach": 288, "spread_deg": 0}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"齐平快换弹匣", "price":70, "changes":{"reload": -0.42},
	 "effects": ["12 发，换弹 0.70 秒", "12 发，换弹 0.56 秒", "12 发，换弹 0.45 秒"],
	 "upgrades": [
		{"price":1400, "changes":{"reload": -0.56}},
		{"price":3550, "changes":{"reload": -0.67}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"指托弹匣", "price":75, "changes":{"capacity": 3, "reload": -0.12, "spread_deg": -0.7},
	 "effects": ["15 发，散布 4.3°，换弹 1.00 秒", "16 发，散布 3.4°，换弹 1.00 秒", "17 发，散布 2.5°，换弹 1.00 秒"],
	 "upgrades": [
		{"price":1250, "changes":{"capacity": 4, "reload": -0.12, "spread_deg": -1.6}},
		{"price":3100, "changes":{"capacity": 5, "reload": -0.12, "spread_deg": -2.5}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"窄身短弹匣", "price":60, "changes":{"capacity": -3, "reload": -0.54, "spread_deg": -0.5},
	 "effects": ["9 发，换弹 0.58 秒，散布 4.5°", "10 发，换弹 0.50 秒，散布 4.5°", "11 发，换弹 0.45 秒，散布 4.5°"],
	 "upgrades": [
		{"price":1200, "changes":{"capacity": -2, "reload": -0.62, "spread_deg": -0.5}},
		{"price":3000, "changes":{"capacity": -1, "reload": -0.67, "spread_deg": -0.5}},
	 ]},
	{"slot":Slot.MUZZLE, "name":"护圈枪口", "price":85, "changes":{"spread_deg": -2.2},
	 "effects": ["散布 2.8°", "散布 2.1°", "散布 1.5°"],
	 "upgrades": [
		{"price":1350, "changes":{"spread_deg": -2.9}},
		{"price":3450, "changes":{"spread_deg": -3.5}},
	 ]},
	{"slot":Slot.MUZZLE, "name":"袖珍消音器", "price":95, "changes":{"noise": -0.45, "spread_deg": -0.8},
	 "effects": ["枪声半径为原厂的 55%，散布 4.2°", "枪声半径为原厂的 44%，散布 3.6°", "枪声半径为原厂的 33%，散布 3.0°"],
	 "upgrades": [
		{"price":1450, "changes":{"noise": -0.56, "spread_deg": -1.4}},
		{"price":3700, "changes":{"noise": -0.67, "spread_deg": -2}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"稳拍扳机", "price":65, "changes":{"interval": 0.03, "spread_deg": -2.2},
	 "effects": ["散布 2.8°，间隔 0.27 秒", "散布 2.0°，间隔 0.26 秒", "散布 1.3°，间隔 0.25 秒"],
	 "upgrades": [
		{"price":1150, "changes":{"interval": 0.02, "spread_deg": -3}},
		{"price":3050, "changes":{"interval": 0.01, "spread_deg": -3.7}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"折线快扣扳机", "price":95, "changes":{"interval": -0.11, "spread_deg": 1.2},
	 "effects": ["间隔 0.13 秒，散布 6.2°", "间隔 0.12 秒，散布 5.5°", "间隔 0.11 秒，散布 4.8°"],
	 "upgrades": [
		{"price":1450, "changes":{"interval": -0.12, "spread_deg": 0.5}},
		{"price":3800, "changes":{"interval": -0.13, "spread_deg": -0.2}},
	 ]},
	{"slot":Slot.SLIDE, "name":"轻量滑套", "price":85, "changes":{"damage": -2, "interval": -0.04, "reload": -0.1},
	 "effects": ["间隔 0.20 秒，换弹 1.02 秒，伤害 20", "间隔 0.18 秒，换弹 0.90 秒，伤害 20", "间隔 0.16 秒，换弹 0.78 秒，伤害 20"],
	 "upgrades": [
		{"price":1450, "changes":{"damage": -2, "interval": -0.06, "reload": -0.22}},
		{"price":3650, "changes":{"damage": -2, "interval": -0.08, "reload": -0.34}},
	 ]},
	{"slot":Slot.SLIDE, "name":"长脊滑套", "price":100, "changes":{"damage": 2, "reach": 56, "interval": 0.02},
	 "effects": ["射程 408 px，伤害 24，间隔 0.26 秒", "射程 456 px，伤害 27，间隔 0.26 秒", "射程 504 px，伤害 30，间隔 0.26 秒"],
	 "upgrades": [
		{"price":1600, "changes":{"damage": 5, "reach": 104, "interval": 0.02}},
		{"price":4100, "changes":{"damage": 8, "reach": 152, "interval": 0.02}},
	 ]},
	{"slot":Slot.SLIDE, "name":"勤务滑套", "price":50, "changes":{"damage": 2, "spread_deg": -1, "interval": -0.01},
	 "effects": ["伤害 24，散布 4°，间隔 0.23 秒", "伤害 25，散布 3.5°，间隔 0.22 秒", "伤害 26，散布 3°，间隔 0.21 秒"],
	 "upgrades": [
		{"price":1000, "changes":{"damage": 3, "spread_deg": -1.5, "interval": -0.02}},
		{"price":2550, "changes":{"damage": 4, "spread_deg": -2, "interval": -0.03}},
	 ]},
	{"slot":Slot.GRIP, "name":"软胶握片", "price":55, "changes":{"spread_deg": -1.5, "reload": 0.06},
	 "effects": ["散布 3.5°，换弹 1.18 秒", "散布 2.7°，换弹 1.15 秒", "散布 1.9°，换弹 1.12 秒"],
	 "upgrades": [
		{"price":1050, "changes":{"spread_deg": -2.3, "reload": 0.03}},
		{"price":2700, "changes":{"spread_deg": -3.1, "reload": 0}},
	 ]},
	{"slot":Slot.GRIP, "name":"薄背握片", "price":65, "changes":{"spread_deg": 0.5, "reload": -0.2},
	 "effects": ["换弹 0.92 秒，散布 5.5°", "换弹 0.78 秒，散布 5.2°", "换弹 0.64 秒，散布 5.0°"],
	 "upgrades": [
		{"price":1200, "changes":{"spread_deg": 0.2, "reload": -0.34}},
		{"price":3050, "changes":{"spread_deg": 0, "reload": -0.48}},
	 ]},
	{"slot":Slot.GRIP, "name":"胡桃木握片", "price":45, "changes":{"spread_deg": -0.8},
	 "effects": ["散布 4.2°", "散布 3.4°", "散布 2.6°"],
	 "upgrades": [
		{"price":950, "changes":{"spread_deg": -1.6}},
		{"price":2400, "changes":{"spread_deg": -2.4}},
	 ]},
]

var wallet: Wallet
var unlimited_ammo := false
var owned := {PISTOL:true}
var carried: Array[Texture2D] = [PISTOL, null]
var loaded: Dictionary[Texture2D, int] = {PISTOL:12, REVOLVER:0, UZI:0, CARBINE:0, SHOTGUN:0, AK47:0, SNIPER:0, GATLING:0}
var reserve: Array[int] = [24, 0, 0, 0, 0]
var ammo_upgrade_path := "user://ammo_upgrades.cfg"
var _ammo_levels := ConfigFile.new()
var charges: Dictionary[Texture2D, int] = {GRENADE:0, STICKY:0}
var purchased_parts := 0
var part_levels: Dictionary = {}
var level_revisions: Dictionary = {}
var quick_magazine_level: int:
	get: return level_for(PISTOL, Part.MAGAZINE)
var fitted := 0
var revolver_fitted := 0
var revolver_purchased := 0
var sniper_fitted := 0
var sniper_purchased := 0
var shotgun_fitted := 0
var shotgun_purchased := 0
var ak_fitted := 0
var ak_purchased := 0
var carbine_fitted := 0
var carbine_purchased := 0
var uzi_fitted := 0
var uzi_purchased := 0


static func has_part(mask: int, part: int) -> bool:
	return (mask & (1 << part)) != 0


static func options_for_slot(slot: int, parts := PARTS) -> Array[int]:
	var options: Array[int] = []
	for i in parts.size():
		if parts[i].slot == slot:
			options.append(i)
	return options


static func slot_part(mask: int, slot: int, parts := PARTS) -> int:
	for i in parts.size():
		if parts[i].slot == slot and has_part(mask, i):
			return i
	return -1


static func with_part(mask: int, part: int, upgraded: bool, parts := PARTS) -> int:
	var previous := slot_part(mask, parts[part].slot, parts)
	if previous >= 0:
		mask &= ~(1 << previous)
	return mask | (1 << part) if upgraded else mask


static func pistol_stats(mask: int, magazine_level := 1, levels: Dictionary = {}) -> Dictionary:
	var stats := {"capacity":12, "reload":1.12, "damage":22, "reach":352, "interval":0.24, "spread_deg":5.0, "noise":1.0}
	if magazine_level > 1 and levels.is_empty():
		levels = {Part.MAGAZINE: magazine_level}
	PartLevels.apply(stats, mask, PARTS, levels)
	# Keep mixed-slot combinations within the supported spread and timing ranges.
	stats.spread_deg = snappedf(stats.spread_deg, 0.1)
	PartLevels.apply_floor(stats, "spread_deg", MIN_SPREAD_DEG, 0.25)
	stats.interval = snappedf(stats.interval, 0.01)
	PartLevels.apply_floor(stats, "interval", MIN_INTERVAL, 4.0)
	stats.reload = snappedf(stats.reload, 0.01)
	PartLevels.apply_floor(stats, "reload", MIN_RELOAD, 1.0)
	return stats


func fitted_for(gun: Texture2D) -> int:
	match gun:
		REVOLVER: return revolver_fitted
		SNIPER: return sniper_fitted
		SHOTGUN: return shotgun_fitted
		AK47: return ak_fitted
		CARBINE: return carbine_fitted
		UZI: return uzi_fitted
		_: return fitted


func paid_for(gun: Texture2D) -> int:
	match gun:
		REVOLVER: return revolver_purchased
		SNIPER: return sniper_purchased
		SHOTGUN: return shotgun_purchased
		AK47: return ak_purchased
		CARBINE: return carbine_purchased
		UZI: return uzi_purchased
		_: return purchased_parts


func capacity(gun: Texture2D) -> int:
	return GATLING_CAPACITY if gun == GATLING else _capacity_for(gun, fitted_for(gun))


func level_for(gun: Texture2D, part: int) -> int:
	return part_levels.get(gun, {}).get(part, 1)


func stats_for(gun: Texture2D, mask: int, preview_part := -1, preview_level := 0) -> Dictionary:
	var levels: Dictionary = part_levels.get(gun, {})
	if preview_level > 0:
		levels = levels.duplicate()
		levels[preview_part] = preview_level
	return weapon_stats(gun, mask, levels)


static func weapon_stats(gun: Texture2D, mask: int, levels: Dictionary = {}) -> Dictionary:
	match gun:
		PISTOL: return pistol_stats(mask, 1, levels)
		REVOLVER: return RevolverParts.stats(mask, levels)
		UZI: return UziParts.stats(mask, levels)
		CARBINE: return CarbineParts.stats(mask, levels)
		AK47: return AkParts.stats(mask, levels)
		SHOTGUN: return ShotgunParts.stats(mask, levels)
		SNIPER: return SniperParts.stats(mask, levels)
	return {}


func _capacity_for(gun: Texture2D, mask: int) -> int:
	return stats_for(gun, mask).capacity


func displaced_rounds(mask: int, gun := PISTOL) -> int:
	var size := _capacity_for(gun, mask)
	return maxi(0, loaded[gun] - size)


func can_store_displaced(mask: int, gun := PISTOL) -> bool:
	var kind: int = GUNS[gun].ammo
	return reserve[kind] + displaced_rounds(mask, gun) <= int(AMMO[kind].limit)


static func carry_slot(gun: Texture2D) -> int:
	return 0 if gun in SHORT_GUNS else 1


func item_for_action(action: StringName) -> Texture2D:
	var slot := GUN_SLOT_ACTIONS.find(action)
	if slot >= 0:
		return carried[slot]
	match action:
		&"equip_grenade": return GRENADE
		&"equip_sticky": return STICKY
	return null


func can_equip(item: Texture2D) -> bool:
	return owned.has(item) and (item in carried or item in EXPLOSIVES)


func carry(gun: Texture2D) -> void:
	if not owned.has(gun) or not SHOT_DAMAGE.has(gun):
		return
	var slot := carry_slot(gun)
	var previous := carried[slot]
	if previous != gun:
		carried[slot] = gun
		carry_changed.emit(previous, gun)


func _receive_gun(gun: Texture2D, rounds: int) -> void:
	owned[gun] = true
	loaded[gun] = rounds
	if carried[carry_slot(gun)] == null:
		carry(gun)
	changed.emit()


func collect_gatling(rounds := GATLING_CAPACITY) -> bool:
	if owned.has(GATLING):
		return false
	_receive_gun(GATLING, clampi(rounds, 0, GATLING_CAPACITY))
	return true


func buy_weapon(gun: Texture2D) -> bool:
	if not GUNS.has(gun) or owned.has(gun) or not wallet.spend(GUNS[gun].price):
		return false
	_receive_gun(gun, GUNS[gun].capacity)
	return true


func buy_explosive(item: Texture2D) -> bool:
	if not EXPLOSIVE_DATA.has(item):
		return false
	var data: Dictionary = EXPLOSIVE_DATA[item]
	if charges[item] >= int(data.limit) or not wallet.spend(data.price):
		return false
	charges[item] += 1
	owned[item] = true
	changed.emit()
	return true


func use_explosive(item: Texture2D) -> bool:
	if charges.get(item, 0) <= 0:
		return false
	charges[item] -= 1
	changed.emit()
	return true


func return_grenade() -> void:
	charges[GRENADE] = mini(charges[GRENADE] + 1, EXPLOSIVE_DATA[GRENADE].limit)
	changed.emit()


func uses_ammo(kind: int) -> bool:
	if kind == Ammo.GATLING:
		return owned.has(GATLING)
	for gun in owned:
		if GUNS.has(gun) and GUNS[gun].ammo == kind:
			return true
	return false


func load_ammo_upgrades() -> Error:
	if ammo_upgrade_path.is_empty() or not FileAccess.file_exists(ammo_upgrade_path):
		return OK
	var saved := ConfigFile.new()
	var error := saved.load(ammo_upgrade_path)
	if error == OK:
		_ammo_levels = saved
	return error


func ammo_level(kind: int) -> int:
	var value: Variant = _ammo_levels.get_value("ammo", Ammo.find_key(kind), 0)
	return clampi(value, 0, AMMO_UPGRADE_FEES.size()) if value is int else 0


static func ammo_upgrade_price(kind: int, target_level: int) -> int:
	if kind < 0 or kind >= Ammo.size() or target_level < 1 or target_level > AMMO_UPGRADE_FEES.size():
		return 0
	var fees := RIFLE_UPGRADE_FEES if kind in [Ammo.RIFLE, Ammo.GATLING] else AMMO_UPGRADE_FEES
	return fees[target_level - 1]


func upgrade_ammo(kind: int, target_level: int) -> bool:
	var price := ammo_upgrade_price(kind, target_level)
	if price == 0 or not uses_ammo(kind) or not wallet.can_afford(price):
		return false
	# Reopen before buying so a stale offer cannot overwrite another acquired level.
	if load_ammo_upgrades() != OK or target_level != ammo_level(kind) + 1:
		return false
	var key: String = Ammo.find_key(kind)
	_ammo_levels.set_value("ammo", key, target_level)
	if not ammo_upgrade_path.is_empty():
		var pending := ammo_upgrade_path + ".tmp"
		var error := _ammo_levels.save(pending)
		if error == OK:
			error = DirAccess.rename_absolute(pending, ammo_upgrade_path)
		if error != OK:
			_ammo_levels.set_value("ammo", key, target_level - 1)
			return false
	if not wallet.spend(price):
		_ammo_levels.set_value("ammo", key, target_level - 1)
		if not ammo_upgrade_path.is_empty() and _ammo_levels.save(ammo_upgrade_path) != OK:
			push_error("Could not restore unpaid ammo upgrade")
		return false
	if not ammo_upgrade_path.is_empty():
		CloudSave.push_file(ammo_upgrade_path)
	changed.emit()
	return true


func hit_damage(gun: Texture2D, damage_with_parts: int) -> int:
	var kind: int = Ammo.GATLING if gun == GATLING else GUNS[gun].ammo
	return damage_at_ammo_level(gun, damage_with_parts, ammo_level(kind))


static func damage_at_ammo_level(gun: Texture2D, damage_with_parts: int, level: int) -> int:
	var factory_damage: int = SHOT_DAMAGE[gun]
	var percent: int = AMMO_DAMAGE_PERCENT[level]
	return damage_with_parts + roundi(factory_damage * percent / 100.0)


func ammo_stock(kind: int) -> int:
	return loaded[GATLING] if kind == Ammo.GATLING else reserve[kind]


func _set_ammo_stock(kind: int, amount: int) -> void:
	if kind == Ammo.GATLING:
		loaded[GATLING] = amount
	else:
		reserve[kind] = amount


func refill_count(kind: int) -> int:
	return maxi(0, int(AMMO[kind].limit) - ammo_stock(kind))


func refill_price(kind: int, amount: int) -> int:
	return ceili(float(amount * int(AMMO[kind].price)) / int(AMMO[kind].box))


func collect_ammo(kind: int, amount: int) -> int:
	if kind == Ammo.GATLING and not uses_ammo(kind):
		return 0
	var collected := clampi(amount, 0, refill_count(kind))
	if collected > 0:
		_set_ammo_stock(kind, ammo_stock(kind) + collected)
		changed.emit()
	return collected


func buy_ammo(kind: int) -> bool:
	if kind < 0 or kind >= AMMO.size() or not uses_ammo(kind):
		return false
	var amount := refill_count(kind)
	if amount <= 0:
		return false
	var previous := ammo_stock(kind)
	# Payment saves the reward weapon's ammunition together with the new balance.
	_set_ammo_stock(kind, previous + amount)
	if not wallet.spend(refill_price(kind, amount)):
		_set_ammo_stock(kind, previous)
		return false
	changed.emit()
	return true


static func parts_for(gun: Texture2D) -> Array:
	match gun:
		SNIPER: return SniperParts.PARTS
		SHOTGUN: return ShotgunParts.PARTS
		AK47: return AkParts.PARTS
		CARBINE: return CarbineParts.PARTS
		UZI: return UziParts.PARTS
		REVOLVER: return RevolverParts.PARTS
		PISTOL: return PARTS
		_: return []


func upgrade_quick_magazine(target_level: int) -> bool:
	return upgrade_part(PISTOL, Part.MAGAZINE, target_level)


func upgrade_part(gun: Texture2D, part: int, target_level: int) -> bool:
	var parts := parts_for(gun)
	if not owned.has(gun) or part < 0 or part >= parts.size():
		return false
	if not has_part(fitted_for(gun), part) or not has_part(paid_for(gun), part):
		return false
	var upgrades: Array = parts[part].get("upgrades", [])
	if target_level != level_for(gun, part) + 1 or target_level > upgrades.size() + 1:
		return false
	if not wallet.spend(upgrades[target_level - 2].price):
		return false
	if not part_levels.has(gun):
		part_levels[gun] = {}
	part_levels[gun][part] = target_level
	level_revisions[gun] = level_revisions.get(gun, 0) + 1
	changed.emit()
	return true


func install(part: int, upgraded: bool, gun := PISTOL) -> bool:
	var parts := parts_for(gun)
	if not owned.has(gun) or part < 0 or part >= parts.size():
		return false
	var old := fitted_for(gun)
	var next := with_part(old, part, upgraded, parts)
	if next == old or not can_store_displaced(next, gun):
		return false
	var paid := paid_for(gun)
	if upgraded and not has_part(paid, part):
		if not wallet.spend(parts[part].price):
			return false
		paid |= 1 << part
	var excess := displaced_rounds(next, gun)
	loaded[gun] -= excess
	reserve[GUNS[gun].ammo] += excess
	if gun == SNIPER:
		sniper_fitted = next
		sniper_purchased = paid
	elif gun == SHOTGUN:
		shotgun_fitted = next
		shotgun_purchased = paid
	elif gun == AK47:
		ak_fitted = next
		ak_purchased = paid
	elif gun == CARBINE:
		carbine_fitted = next
		carbine_purchased = paid
	elif gun == UZI:
		uzi_fitted = next
		uzi_purchased = paid
	elif gun == REVOLVER:
		revolver_fitted = next
		revolver_purchased = paid
	else:
		fitted = next
		purchased_parts = paid
	changed.emit()
	return true


func has_round(gun: Texture2D) -> bool:
	return unlimited_ammo or loaded[gun] > 0


func transfer_rounds(gun: Texture2D, requested: int) -> void:
	if not GUNS.has(gun):
		return
	var kind: int = GUNS[gun].ammo
	var size := capacity(gun)
	var amount := clampi(requested, 0, mini(reserve[kind], size - loaded[gun]))
	loaded[gun] += amount
	reserve[kind] -= amount
