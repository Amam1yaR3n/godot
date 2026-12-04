extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

const Layers := preload("res://buildings/ridge_arms/workbench/part_layers.gd")
enum Slot { TUBE, PUMP, STOCK, OPTIC, SIDE, FINISH }
enum Part { SHORT_TUBE, LONG_TUBE, HEAVY_CAP, CHESTNUT, PALM, WRAP, BEECH, WALNUT, FRAME, BEAD, RING, AMBER, LEATHER, CANVAS, INDICATOR, BLUED, HARBOR, RIDGE }
const SLOT_NAMES := ["储弹管", "泵柄", "枪托", "瞄具", "机匣侧件", "机匣外观"]
const DRAW_ORDER := [Slot.TUBE, Slot.STOCK, Slot.FINISH, Slot.SIDE, Slot.OPTIC, Slot.PUMP]
const PARTS := [
	{"slot":Slot.TUBE, "name":"短身巡街管", "price":55, "changes":{"capacity": -2, "move": 0.06},
	 "effects": ["4 发，瞄准移速 +6%", "4 发，瞄准移速 +14%", "5 发，瞄准移速 +22%"],
	 "upgrades": [
		{"price":1100, "changes":{"capacity": -2, "move": 0.14}},
		{"price":2850, "changes":{"capacity": -1, "move": 0.22}},
	 ]},
	{"slot":Slot.TUBE, "name":"加长勤务管", "price":100, "changes":{"capacity": 2, "move": -0.05},
	 "effects": ["8 发，瞄准移速 −5%", "10 发，瞄准移速 −3%", "12 发，瞄准移速 −1%"],
	 "upgrades": [
		{"price":1700, "changes":{"capacity": 4, "move": -0.03}},
		{"price":4400, "changes":{"capacity": 6, "move": -0.01}},
	 ]},
	{"slot":Slot.TUBE, "name":"厚帽平衡管", "price":70, "changes":{"spread_deg": -0.3, "move": -0.02},
	 "effects": ["散布 2.7°，瞄准移速 −2%", "散布 2.2°，瞄准移速 −1%", "散布 1.7°，瞄准移速 −0%"],
	 "upgrades": [
		{"price":1300, "changes":{"spread_deg": -0.8, "move": -0.01}},
		{"price":3300, "changes":{"spread_deg": -1.3, "move": 0}},
	 ]},
	{"slot":Slot.PUMP, "name":"栗木短泵柄", "price":75, "changes":{"interval": -0.08, "spread_deg": 0.4},
	 "effects": ["泵动周期 0.56 秒，散布 3.4°", "泵动周期 0.49 秒，散布 3.2°", "泵动周期 0.42 秒，散布 3.0°"],
	 "upgrades": [
		{"price":1550, "changes":{"interval": -0.15, "spread_deg": 0.2}},
		{"price":3950, "changes":{"interval": -0.22, "spread_deg": 0}},
	 ]},
	{"slot":Slot.PUMP, "name":"鼓腹槽纹泵柄", "price":85, "changes":{"interval": 0.06, "spread_deg": -0.6},
	 "effects": ["散布 2.4°，泵动周期 0.70 秒", "散布 1.9°，泵动周期 0.68 秒", "散布 1.4°，泵动周期 0.66 秒"],
	 "upgrades": [
		{"price":1500, "changes":{"interval": 0.04, "spread_deg": -1.1}},
		{"price":3850, "changes":{"interval": 0.02, "spread_deg": -1.6}},
	 ]},
	{"slot":Slot.PUMP, "name":"帆布包覆泵柄", "price":70, "changes":{"recovery": 0.2},
	 "effects": ["散布收拢速度 +20%", "散布收拢速度 +45%", "散布收拢速度 +75%"],
	 "upgrades": [
		{"price":1250, "changes":{"recovery": 0.45}},
		{"price":3150, "changes":{"recovery": 0.75}},
	 ]},
	{"slot":Slot.STOCK, "name":"短尾榉木托", "price":65, "changes":{"move": 0.07, "spread_deg": 0.3},
	 "effects": ["瞄准移速 +7%，散布 +0.3°", "瞄准移速 +14%，散布 +0.15°", "瞄准移速 +21%，散布 +0°"],
	 "upgrades": [
		{"price":1200, "changes":{"move": 0.14, "spread_deg": 0.15}},
		{"price":3050, "changes":{"move": 0.21, "spread_deg": 0}},
	 ]},
	{"slot":Slot.STOCK, "name":"宽肩胡桃木托", "price":90, "changes":{"spread_deg": -0.7, "move": -0.04},
	 "effects": ["散布 2.3°，瞄准移速 −4%", "散布 1.8°，瞄准移速 −2%", "散布 1.3°，瞄准移速 −0%"],
	 "upgrades": [
		{"price":1500, "changes":{"spread_deg": -1.2, "move": -0.02}},
		{"price":3850, "changes":{"spread_deg": -1.7, "move": 0}},
	 ]},
	{"slot":Slot.STOCK, "name":"灰钢框架托", "price":85, "changes":{"move": 0.03, "recovery": 0.08},
	 "effects": ["瞄准移速 +3%，散布收拢速度 +8%", "瞄准移速 +6%，散布收拢速度 +20%", "瞄准移速 +9%，散布收拢速度 +35%"],
	 "upgrades": [
		{"price":1350, "changes":{"move": 0.06, "recovery": 0.2}},
		{"price":3450, "changes":{"move": 0.09, "recovery": 0.35}},
	 ]},
	{"slot":Slot.OPTIC, "name":"象牙色珠点", "price":35, "changes":{"spread_deg": -0.2, "opening1": -0.2},
	 "effects": ["常规散布 −0.2°，复位后首发改为 −0.4°", "常规散布 −0.2°，复位后首发改为 −0.8°", "常规散布 −0.2°，复位后首发改为 −1.2°"],
	 "upgrades": [
		{"price":950, "changes":{"spread_deg": -0.2, "opening1": -0.6}},
		{"price":2400, "changes":{"spread_deg": -0.2, "opening1": -1}},
	 ]},
	{"slot":Slot.OPTIC, "name":"宽耳环形照门", "price":65, "changes":{"spread_deg": -0.4, "move": -0.02},
	 "effects": ["散布 2.6°，瞄准移速 −2%", "散布 2.1°，瞄准移速 −1%", "散布 1.6°，瞄准移速 −0%"],
	 "upgrades": [
		{"price":1250, "changes":{"spread_deg": -0.9, "move": -0.01}},
		{"price":3200, "changes":{"spread_deg": -1.4, "move": 0}},
	 ]},
	{"slot":Slot.OPTIC, "name":"琥珀矮窗镜", "price":90, "changes":{"lead": 0.15},
	 "effects": ["瞄准前瞻 +15%", "瞄准前瞻 +25%", "瞄准前瞻 +35%"],
	 "upgrades": [
		{"price":1400, "changes":{"lead": 0.25}},
		{"price":3550, "changes":{"lead": 0.35}},
	 ]},
	{"slot":Slot.SIDE, "name":"双环皮革弹套", "price":70, "changes":{"empty_first": 0.54},
	 "effects": ["空仓首发 0.54 秒，后续每发 0.70 秒", "空仓首发 0.41 秒，后续每发 0.70 秒", "空仓首发 0.29 秒，后续每发 0.70 秒"],
	 "upgrades": [
		{"price":1250, "changes":{"empty_first": 0.41}},
		{"price":3200, "changes":{"empty_first": 0.29}},
	 ]},
	{"slot":Slot.SIDE, "name":"三格帆布弹套", "price":85, "changes":{"move": -0.02, "third_shell": 0.58},
	 "effects": ["前两发各 0.70 秒，第 3 发起每发 0.58 秒，瞄准移速 −2%", "前两发各 0.70 秒，第 3 发起每发 0.46 秒，瞄准移速 −2%", "前两发各 0.70 秒，第 3 发起每发 0.34 秒，瞄准移速 −2%"],
	 "upgrades": [
		{"price":1150, "changes":{"move": -0.02, "third_shell": 0.46}},
		{"price":2900, "changes":{"move": -0.02, "third_shell": 0.34}},
	 ]},
	{"slot":Slot.SIDE, "name":"黄铜余弹指示片", "price":50, "changes":{"indicator_level": 1},
	 "effects": ["区分空仓、1 发和其余", "另外区分 2 发与 3 发以上", "逐发显示当前余弹，适配不同储弹管"],
	 "upgrades": [
		{"price":1000, "changes":{"indicator_level": 2}},
		{"price":2550, "changes":{"indicator_level": 3}},
	 ]},
	{"slot":Slot.FINISH, "name":"旧蓝钢", "price":35, "changes":{}},
	{"slot":Slot.FINISH, "name":"港务灰绿", "price":45, "changes":{}},
	{"slot":Slot.FINISH, "name":"山脊铜章纪念版", "price":75, "changes":{}},
]
const CYCLE := 0.64
const SHELL_TIME := 0.70
const EMPTY_FIRST := 0.54
const THIRD_ONWARD := 0.58
const PALMS := [Vector2(49,10),Vector2(48,10),Vector2(49,11),Vector2(49,10)]
const LEATHER_PICKUP := Vector2(32,7)


static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var result := {"capacity":6,"interval":CYCLE,"spread_deg":3.0,"move":1.0,"lead":1.0,"recovery":1.0}
	PartLevels.apply(result, mask, PARTS, levels)
	result.interval = snappedf(result.interval,0.01)
	result.spread_deg = snappedf(result.spread_deg, 0.01)
	PartLevels.apply_floor(result, "spread_deg", 0.1, 0.25)
	result.pump = Layers.variant(mask, Slot.PUMP)
	result.side = Layers.variant(mask, Slot.SIDE)
	return result


static func insert_time(side: int, started_empty: bool, index: int, values: Dictionary = {}) -> float:
	if side == 1 and started_empty and index == 0:
		return values.get("empty_first", EMPTY_FIRST)
	if side == 2 and index >= 2:
		return values.get("third_shell", THIRD_ONWARD)
	return SHELL_TIME
