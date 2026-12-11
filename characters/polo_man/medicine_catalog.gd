extends RefCounted

const Buff := preload("res://characters/polo_man/consumable_buff.gd")
enum Outlet { PHARMACY = 1, CLINIC = 2, HOSPITAL = 4 }
const ALL := Outlet.PHARMACY | Outlet.CLINIC | Outlet.HOSPITAL
const CARE := Outlet.CLINIC | Outlet.HOSPITAL

# Stable keys are also the inventory save format and native sprite filenames.
class Dose:
	var title: String
	var price: int
	var recovery: Vector3i
	var outlets: int
	var seconds: float
	var effects: Dictionary
	var clears_exhaustion: bool

	func _init(label: String, cost: int, percent: Vector3i, locations: int, duration := 0, modifiers := {}, clears := false) -> void:
		title = label
		price = cost
		recovery = percent
		outlets = locations
		seconds = duration
		effects = modifiers
		clears_exhaustion = clears

	func recovery_stats() -> PackedInt32Array:
		var stats := PackedInt32Array()
		for stat in 3:
			if recovery[stat] > 0:
				stats.append(stat)
		return stats

	func lines() -> PackedStringArray:
		var instant := PackedStringArray()
		for i in 3:
			if recovery[i]:
				instant.append("%s%d%%" % [Buff.STAT_NAMES[i], recovery[i]])
		var result := PackedStringArray()
		if not instant.is_empty():
			result.append("恢复 " + " ".join(instant))
		if clears_exhaustion:
			result.append("解除力竭")
		for effect: String in effects:
			var value: float = effects[effect]
			var description: String
			match effect:
				"stamina_rate": description = "耐力自然恢复速度 +%d%%" % roundi(value * 100)
				"focus_rate": description = "专注自然恢复速度 +%d%%" % roundi(value * 100)
				"sprint": description = "冲刺耐力消耗 −%d%%" % roundi(value * 100)
				"focus_drain": description = "专注消耗 −%d%%" % roundi(value * 100)
				"rest": description = "停跑%s秒后恢复耐力" % String.num(0.8 - value, 2)
				"health_rate": description = "半血以下且8秒未失血\n生命自然恢复速度 ×%d" % roundi(1 + value)
				"guard": description = "所受生命伤害 −%d%%" % roundi(value * 100)
				"shield": description = "下次生命伤害 −%d%%" % roundi(value * 100)
				"fatal":
					result.append("%ds内 抵挡1次致命伤" % int(seconds))
					result.append("触发后恢复生命%d%%" % roundi(value * 100))
					continue
			result.append_array(("%d秒内  %s" % [int(seconds), description]).split("\n"))
		return result


static var stock := {
	"pocket_stamina": Dose.new("便携耐力剂", 8, Vector3i(0,25,0), ALL),
	"pocket_focus": Dose.new("便携专注剂", 10, Vector3i(0,0,25), ALL),
	"treatment": Dose.new("治疗药", 14, Vector3i(30,0,0), ALL),
	"focus_tonic": Dose.new("专注恢复剂", 42, Vector3i(0,0,45), Outlet.PHARMACY, 15, {"focus_rate":0.20}),
	"adrenaline": Dose.new("肾上腺素急救笔", 45, Vector3i(0,50,0), ALL, 0, {}, true),
	"rapid_kit": Dose.new("快速急救包", 48, Vector3i(50,0,0), CARE),
	"observation": Dose.new("观察急救包", 58, Vector3i(35,0,30), CARE),
	"distance": Dose.new("长跑补给剂", 65, Vector3i(0,40,0), Outlet.PHARMACY, 18, {"sprint":0.25}),
	"steady": Dose.new("稳神剂", 70, Vector3i(0,0,40), Outlet.PHARMACY, 12, {"focus_drain":0.25}),
	"action_kit": Dose.new("行动急救包", 72, Vector3i(40,30,0), CARE),
	"interval": Dose.new("折返补给剂", 78, Vector3i(0,35,0), Outlet.PHARMACY, 20, {"rest":0.50}),
	"dual_tonic": Dose.new("双效提神剂", 85, Vector3i(0,40,40), Outlet.PHARMACY | Outlet.HOSPITAL, 20, {"stamina_rate":0.25}),
	"guard_kit": Dose.new("防护急救包", 92, Vector3i(45,0,0), Outlet.CLINIC, 12, {"guard":0.15}),
	"aftercare": Dose.new("休整护理包", 98, Vector3i(25,20,0), CARE, 45, {"health_rate":2.0}),
	"endurance": Dose.new("耐力应急剂", 135, Vector3i(0,75,0), Outlet.PHARMACY, 25, {"stamina_rate":0.40}, true),
	"trauma": Dose.new("高级创伤急救包", 145, Vector3i(75,0,0), Outlet.CLINIC),
	"focus_rescue": Dose.new("专注应急剂", 150, Vector3i(0,0,75), Outlet.PHARMACY, 25, {"focus_rate":0.40}),
	"marathon": Dose.new("长程耐力剂", 155, Vector3i(0,55,0), Outlet.PHARMACY, 30, {"sprint":0.45}),
	"deep_focus": Dose.new("长效专注剂", 165, Vector3i(0,0,55), Outlet.PHARMACY, 18, {"focus_drain":0.40}),
	"shield": Dose.new("单次防护急救包", 170, Vector3i(60,0,0), Outlet.CLINIC, 20, {"shield":0.50}),
	"relay": Dose.new("折返应急剂", 175, Vector3i(20,55,0), Outlet.PHARMACY, 25, {"rest":0.65, "stamina_rate":0.30}),
	"sustained_guard": Dose.new("持续防护急救包", 185, Vector3i(50,0,0), Outlet.CLINIC, 18, {"guard":0.25}),
	"mobility": Dose.new("机动专注套装", 195, Vector3i(0,45,45), Outlet.HOSPITAL, 20, {"sprint":0.30, "focus_drain":0.25}),
	"combined": Dose.new("综合急救箱", 210, Vector3i(45,40,35), Outlet.HOSPITAL),
	"critical": Dose.new("危重应急箱", 235, Vector3i(40,20,0), Outlet.HOSPITAL, 10, {"fatal":0.20}),
}


static func icon(id: String) -> Texture2D:
	var directory := "res://buildings/palm_rx/interior/"
	if id not in ["treatment", "adrenaline"]:
		directory += "medicines/"
	return load(directory + id + ".png")
