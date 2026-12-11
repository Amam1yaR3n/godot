extends RefCounted

signal equipped_changed(model: String)

const WEAR_FRACTION := 0.4
const Guns := preload("res://characters/polo_man/arsenal.gd")
enum Model { B01, D24, P30, R16, C40, A55, H90 }
const MODELS := [
	{"id":"b01", "name":"B-01 旧港背心", "price":60, "capacity":13, "resist":[35,15,0,0], "sprint":10.0},
	{"id":"d24", "name":"D-24 码头勤务甲", "price":280, "capacity":77, "resist":[45,55,10,0], "sprint":8.5},
	{"id":"p30", "name":"P-30 港警巡勤甲", "price":580, "capacity":88, "resist":[75,55,35,10], "sprint":8.0},
	{"id":"r16", "name":"R-16 矶隼轻板甲", "price":620, "capacity":50, "resist":[50,30,75,30], "sprint":9.5},
	{"id":"c40", "name":"C-40 船坞护卫甲", "price":760, "capacity":110, "resist":[65,90,25,5], "sprint":7.0},
	{"id":"a55", "name":"A-55 岬角重板甲", "price":1100, "capacity":121, "resist":[70,60,80,40], "sprint":6.5},
	{"id":"h90", "name":"H-90 防波堤押运甲", "price":1650, "capacity":182, "resist":[85,85,85,50], "sprint":5.0},
]
const GUN_GROUP := {Guns.PISTOL:0, Guns.REVOLVER:0, Guns.UZI:0, Guns.SHOTGUN:1,
		Guns.CARBINE:2, Guns.AK47:2, Guns.SNIPER:3, Guns.GATLING:2}

var equipped := -1
var remaining: Dictionary[int, float] = {}


func choose(index: int, wallet: Guns.Wallet) -> bool:
	if index < -1 or index >= MODELS.size():
		return false
	if index >= 0 and remaining.get(index, 0.0) <= 0.0:
		if not wallet.spend(MODELS[index].price):
			return false
		remaining[index] = MODELS[index].capacity
	equipped = index
	equipped_changed.emit("" if index < 0 else MODELS[index].id)
	return true


func sprint_drain(base: float) -> float:
	return base if equipped < 0 else base * 10.0 / float(MODELS[equipped].sprint)


func damage_after_hit(raw: float, gun: Texture2D) -> float:
	if raw <= 0 or equipped < 0 or not GUN_GROUP.has(gun):
		return raw
	var spent := minf(remaining[equipped], raw * WEAR_FRACTION)
	remaining[equipped] -= spent
	var reduction := float(MODELS[equipped].resist[GUN_GROUP[gun]]) * 0.01
	return raw - spent / WEAR_FRACTION * reduction
