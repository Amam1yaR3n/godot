extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

enum Slot { BARREL, CYLINDER, SIGHT, TRIGGER, GRIP, LOADER }
enum Part { SNUB, LONG, BULL, SEVEN, FIVE, FLUTED, DOTS, AMBER, RACE, PACED, WALNUT, RUBBER, ROUND, DISC, STRIP }
const SLOT_NAMES := ["枪管", "转轮", "瞄具", "扳机", "握把", "装填器"]
const PARTS := [
	{"slot":Slot.BARREL, "name":"短鼻枪管", "price":75, "changes":{"interval": -0.05, "damage": -3},
	 "effects": ["间隔 0.35 秒，伤害 29", "间隔 0.31 秒，伤害 30", "间隔 0.27 秒，伤害 31"],
	 "upgrades": [
		{"price":1250, "changes":{"interval": -0.09, "damage": -2}},
		{"price":3250, "changes":{"interval": -0.13, "damage": -1}},
	 ]},
	{"slot":Slot.BARREL, "name":"长脊枪管", "price":100, "changes":{"interval": 0.04, "damage": 3},
	 "effects": ["伤害 35，间隔 0.44 秒", "伤害 40，间隔 0.43 秒", "伤害 45，间隔 0.42 秒"],
	 "upgrades": [
		{"price":1650, "changes":{"interval": 0.03, "damage": 8}},
		{"price":4150, "changes":{"interval": 0.02, "damage": 13}},
	 ]},
	{"slot":Slot.BARREL, "name":"厚肩枪管", "price":90, "changes":{"interval": 0.03, "spread_deg": -1.25},
	 "effects": ["散布 3.75°，间隔 0.43 秒", "散布 2.85°，间隔 0.43 秒", "散布 1.95°，间隔 0.43 秒"],
	 "upgrades": [
		{"price":1450, "changes":{"interval": 0.03, "spread_deg": -2.15}},
		{"price":3750, "changes":{"interval": 0.03, "spread_deg": -3.05}},
	 ]},
	{"slot":Slot.CYLINDER, "name":"七发宽转轮", "price":120, "changes":{"capacity": 1, "reload": 0.2},
	 "effects": ["7 发，整轮换弹 1.60 秒", "7 发，整轮换弹 1.36 秒", "7 发，整轮换弹 1.12 秒"],
	 "upgrades": [
		{"price":1600, "changes":{"capacity": 1, "reload": -0.04}},
		{"price":4200, "changes":{"capacity": 1, "reload": -0.28}},
	 ]},
	{"slot":Slot.CYLINDER, "name":"五发紧凑转轮", "price":80, "changes":{"capacity": -1, "reload": -0.28},
	 "effects": ["5 发，整轮换弹 1.12 秒", "5 发，整轮换弹 0.94 秒", "5 发，整轮换弹 0.76 秒"],
	 "upgrades": [
		{"price":1200, "changes":{"capacity": -1, "reload": -0.46}},
		{"price":3000, "changes":{"capacity": -1, "reload": -0.64}},
	 ]},
	{"slot":Slot.CYLINDER, "name":"深槽六发转轮", "price":85, "changes":{"reload": -0.12, "spread_deg": 0.4},
	 "effects": ["6 发，整轮换弹 1.28 秒，散布 5.4°", "6 发，整轮换弹 1.07 秒，散布 5.0°", "6 发，整轮换弹 0.86 秒，散布 4.6°"],
	 "upgrades": [
		{"price":1350, "changes":{"reload": -0.33, "spread_deg": 0}},
		{"price":3450, "changes":{"reload": -0.54, "spread_deg": -0.4}},
	 ]},
	{"slot":Slot.SIGHT, "name":"双点低照门", "price":50, "changes":{"spread_deg": -0.6},
	 "effects": ["散布 4.4°", "散布 3.5°", "散布 2.6°"],
	 "upgrades": [
		{"price":1000, "changes":{"spread_deg": -1.5}},
		{"price":2500, "changes":{"spread_deg": -2.4}},
	 ]},
	{"slot":Slot.SIGHT, "name":"琥珀窗短镜", "price":105, "changes":{"lead": 0.15},
	 "effects": ["瞄准前瞻距离 +15%", "瞄准前瞻距离 +25%", "瞄准前瞻距离 +35%"],
	 "upgrades": [
		{"price":1450, "changes":{"lead": 0.25}},
		{"price":3650, "changes":{"lead": 0.35}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"竞速弯扳机", "price":85, "changes":{"interval": -0.08, "spread_deg": 1},
	 "effects": ["间隔 0.32 秒，散布 6°", "间隔 0.28 秒，散布 5.6°", "间隔 0.24 秒，散布 5.2°"],
	 "upgrades": [
		{"price":1450, "changes":{"interval": -0.12, "spread_deg": 0.6}},
		{"price":3800, "changes":{"interval": -0.16, "spread_deg": 0.2}},
	 ]},
	{"slot":Slot.TRIGGER, "name":"稳拍宽扳机", "price":70, "changes":{"interval": 0.06, "spread_deg": -1.5},
	 "effects": ["散布 3.5°，间隔 0.46 秒", "散布 2.6°，间隔 0.44 秒", "散布 1.7°，间隔 0.42 秒"],
	 "upgrades": [
		{"price":1250, "changes":{"interval": 0.04, "spread_deg": -2.4}},
		{"price":3100, "changes":{"interval": 0.02, "spread_deg": -3.3}},
	 ]},
	{"slot":Slot.GRIP, "name":"胡桃木方底握把", "price":55, "changes":{"spread_deg": -0.75},
	 "effects": ["散布 4.25°", "散布 3.35°", "散布 2.45°"],
	 "upgrades": [
		{"price":1050, "changes":{"spread_deg": -1.65}},
		{"price":2650, "changes":{"spread_deg": -2.55}},
	 ]},
	{"slot":Slot.GRIP, "name":"炭灰软胶握把", "price":65, "changes":{"spread_deg": -1.25, "reload": 0.08},
	 "effects": ["散布 3.75°，整轮换弹 1.48 秒", "散布 2.7°，整轮换弹 1.44 秒", "散布 1.65°，整轮换弹 1.40 秒"],
	 "upgrades": [
		{"price":1200, "changes":{"spread_deg": -2.3, "reload": 0.04}},
		{"price":3050, "changes":{"spread_deg": -3.35, "reload": 0}},
	 ]},
	{"slot":Slot.GRIP, "name":"短尾圆底握把", "price":60, "changes":{"reload": -0.18, "spread_deg": 0.5},
	 "effects": ["整轮换弹 1.22 秒，散布 5.5°", "整轮换弹 1.03 秒，散布 5.2°", "整轮换弹 0.84 秒，散布 5.0°"],
	 "upgrades": [
		{"price":1150, "changes":{"reload": -0.37, "spread_deg": 0.2}},
		{"price":2900, "changes":{"reload": -0.56, "spread_deg": 0}},
	 ]},
	{"slot":Slot.LOADER, "name":"圆盘快装器", "price":100, "changes":{"reload": -0.4},
	 "effects": ["整轮换弹 1.00 秒", "整轮换弹 0.80 秒", "整轮换弹 0.62 秒"],
	 "upgrades": [
		{"price":1600, "changes":{"reload": -0.6}},
		{"price":4100, "changes":{"reload": -0.78}},
	 ]},
	{"slot":Slot.LOADER, "name":"分段装填条", "price":75, "changes":{"step": 0.46},
	 "effects": ["每组最多 2 发，耗时 0.46 秒", "每组最多 2 发，耗时 0.36 秒", "每组最多 2 发，耗时 0.28 秒"],
	 "upgrades": [
		{"price":1250, "changes":{"step": 0.36}},
		{"price":3150, "changes":{"step": 0.28}},
	 ]},
]
const FIRST := [Part.SNUB, Part.SEVEN, Part.DOTS, Part.RACE, Part.WALNUT, Part.DISC]
const COUNT := [3,3,2,2,3,2]
const STEP := 0.46

static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var s := {"capacity":6, "reload":1.40, "damage":32, "interval":0.40, "spread_deg":5.0, "lead":1.0, "strip":false}
	PartLevels.apply(s, mask, PARTS, levels)
	s.strip = bool(mask & (1 << Part.STRIP))
	if s.strip:
		s.step = s.step * maxf(0.15, s.reload) / 1.40
		s.reload = ceili(s.capacity / 2.0) * s.step
	s.reload = snappedf(s.reload, 0.01)
	PartLevels.apply_floor(s, "reload", 0.15, 1.0)
	s.interval = snappedf(s.interval, 0.01)
	s.spread_deg = snappedf(s.spread_deg, 0.01)
	PartLevels.apply_floor(s, "spread_deg", 0.6, 0.25)
	return s

# Zero is the factory silhouette. Subsequent rows follow the catalogue order.
static func variant(mask: int, slot: int) -> int:
	for i in COUNT[slot]:
		if mask & (1 << (FIRST[slot] + i)):
			return i + 1
	return 0
