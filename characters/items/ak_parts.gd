extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

const Layers := preload("res://buildings/ridge_arms/workbench/part_layers.gd")
enum Slot { MAGAZINE, STOCK, FOREND, OPTIC, GRIP, FINISH }
enum Part { SHORT, LONG, TAB, SWALLOW, LAMINATE, FRAME, HONEY, PALM, CANVAS, BEADS, WINDOW, SCOPE, SLIM, RUBBER, LEATHER, BLUED, HARBOR, RIDGE }

const SLOT_NAMES := ["弹匣", "枪托", "护木", "瞄具", "握把", "机匣外观"]
const DRAW_ORDER := [Slot.STOCK, Slot.MAGAZINE, Slot.GRIP, Slot.FINISH, Slot.FOREND, Slot.OPTIC]
const PARTS := [
	{"slot":Slot.MAGAZINE, "name":"短弧钢匣", "price":85, "changes":{"capacity": -10, "reload": -0.3},
	 "effects": ["20 发，换弹 1.10 秒", "21 发，换弹 0.91 秒", "22 发，换弹 0.72 秒"],
	 "upgrades": [
		{"price":1500, "changes":{"capacity": -9, "reload": -0.49}},
		{"price":3750, "changes":{"capacity": -8, "reload": -0.68}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"加长弧匣", "price":150, "changes":{"capacity": 10, "reload": 0.28},
	 "effects": ["40 发，换弹 1.68 秒", "46 发，换弹 1.60 秒", "52 发，换弹 1.52 秒"],
	 "upgrades": [
		{"price":2100, "changes":{"capacity": 16, "reload": 0.2}},
		{"price":5500, "changes":{"capacity": 22, "reload": 0.12}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"红布提耳弯匣", "price":110, "changes":{"reload": -0.18, "partial_reload": 0},
	 "effects": ["30 发，常规换弹 1.22 秒，非空匣换弹 1.22 秒", "30 发，常规换弹 1.22 秒，非空匣换弹 1.00 秒", "30 发，常规换弹 1.22 秒，非空匣换弹 0.78 秒"],
	 "upgrades": [
		{"price":1650, "changes":{"reload": -0.18, "partial_reload": -0.22}},
		{"price":4150, "changes":{"reload": -0.18, "partial_reload": -0.44}},
	 ]},
	{"slot":Slot.STOCK, "name":"燕尾短木托", "price":95, "changes":{"move": 0.07, "spread_deg": 0.4},
	 "effects": ["瞄准移速 +7%，散布 +0.4°", "瞄准移速 +14%，散布 +0.2°", "瞄准移速 +21%，散布 +0°"],
	 "upgrades": [
		{"price":1500, "changes":{"move": 0.14, "spread_deg": 0.2}},
		{"price":3850, "changes":{"move": 0.21, "spread_deg": 0}},
	 ]},
	{"slot":Slot.STOCK, "name":"宽肩层压木托", "price":135, "changes":{"spread_deg": -0.8, "move": -0.05},
	 "effects": ["散布 5.2°，瞄准移速 −5%", "散布 4.3°，瞄准移速 −3%", "散布 3.4°，瞄准移速 −1%"],
	 "upgrades": [
		{"price":1850, "changes":{"spread_deg": -1.7, "move": -0.03}},
		{"price":4750, "changes":{"spread_deg": -2.6, "move": -0.01}},
	 ]},
	{"slot":Slot.STOCK, "name":"三角框架托", "price":120, "changes":{"move": 0.04, "recovery": 0.08},
	 "effects": ["瞄准移速 +4%，散布收拢速度 +8%", "瞄准移速 +7%，散布收拢速度 +22%", "瞄准移速 +10%，散布收拢速度 +36%"],
	 "upgrades": [
		{"price":1750, "changes":{"move": 0.07, "recovery": 0.22}},
		{"price":4400, "changes":{"move": 0.1, "recovery": 0.36}},
	 ]},
	{"slot":Slot.FOREND, "name":"蜜色短护木", "price":85, "changes":{"move": 0.04, "spread_deg": 0.2, "start_move": 0.04},
	 "effects": ["瞄准移速 +4%，静止起步前 0.6 秒改为 +8%，散布 +0.2°", "瞄准移速 +4%，静止起步前 0.6 秒改为 +17%，散布 +0.2°", "瞄准移速 +4%，静止起步前 0.6 秒改为 +26%，散布 +0.2°"],
	 "upgrades": [
		{"price":1300, "changes":{"move": 0.04, "spread_deg": 0.2, "start_move": 0.13}},
		{"price":3350, "changes":{"move": 0.04, "spread_deg": 0.2, "start_move": 0.22}},
	 ]},
	{"slot":Slot.FOREND, "name":"赤褐鼓腹护木", "price":125, "changes":{"spread_deg": -0.6, "move": -0.03, "fourth": 0},
	 "effects": ["散布 5.4°，第 4 发起改为 5.4°，瞄准移速 −3%", "散布 5.1°，第 4 发起改为 4.3°，瞄准移速 −3%", "散布 4.8°，第 4 发起改为 3.2°，瞄准移速 −3%"],
	 "upgrades": [
		{"price":1650, "changes":{"spread_deg": -0.9, "move": -0.03, "fourth": -0.8}},
		{"price":4250, "changes":{"spread_deg": -1.2, "move": -0.03, "fourth": -1.6}},
	 ]},
	{"slot":Slot.FOREND, "name":"帆布缠护木", "price":100, "changes":{"recovery": 0.2},
	 "effects": ["散布收拢速度 +20%", "散布收拢速度 +45%", "散布收拢速度 +75%"],
	 "upgrades": [
		{"price":1550, "changes":{"recovery": 0.45}},
		{"price":3900, "changes":{"recovery": 0.75}},
	 ]},
	{"slot":Slot.OPTIC, "name":"双珠低照门", "price":70, "changes":{"spread_deg": -0.3, "opening2": -0.3},
	 "effects": ["散布 −0.3°，前 2 发改为 −0.6°", "散布 −0.3°，前 2 发改为 −1.3°", "散布 −0.3°，前 2 发改为 −2.0°"],
	 "upgrades": [
		{"price":1200, "changes":{"spread_deg": -0.3, "opening2": -1}},
		{"price":3050, "changes":{"spread_deg": -0.3, "opening2": -1.7}},
	 ]},
	{"slot":Slot.OPTIC, "name":"琥珀方窗镜", "price":125, "changes":{"lead": 0.15},
	 "effects": ["瞄准前瞻 +15%", "瞄准前瞻 +25%", "瞄准前瞻 +35%"],
	 "upgrades": [
		{"price":1600, "changes":{"lead": 0.25}},
		{"price":4100, "changes":{"lead": 0.35}},
	 ]},
	{"slot":Slot.OPTIC, "name":"巡线筒镜", "price":160, "changes":{"lead": 0.25, "move": -0.06},
	 "effects": ["瞄准前瞻 +25%，瞄准移速 −6%", "瞄准前瞻 +40%，瞄准移速 −4%", "瞄准前瞻 +55%，瞄准移速 −2%"],
	 "upgrades": [
		{"price":2050, "changes":{"lead": 0.4, "move": -0.04}},
		{"price":5250, "changes":{"lead": 0.55, "move": -0.02}},
	 ]},
	{"slot":Slot.GRIP, "name":"窄背木握片", "price":65, "changes":{"move": 0.03},
	 "effects": ["瞄准移速 +3%", "瞄准移速 +9%", "瞄准移速 +15%"],
	 "upgrades": [
		{"price":1100, "changes":{"move": 0.09}},
		{"price":2800, "changes":{"move": 0.15}},
	 ]},
	{"slot":Slot.GRIP, "name":"炭灰胶纹握把", "price":95, "changes":{"recovery": 0.15, "move": -0.02},
	 "effects": ["散布收拢速度 +15%，瞄准移速 −2%", "散布收拢速度 +35%，瞄准移速 −1%", "散布收拢速度 +60%，瞄准移速 −0%"],
	 "upgrades": [
		{"price":1450, "changes":{"recovery": 0.35, "move": -0.01}},
		{"price":3650, "changes":{"recovery": 0.6, "move": 0}},
	 ]},
	{"slot":Slot.GRIP, "name":"旧皮绕带握把", "price":90, "changes":{"reload": -0.1},
	 "effects": ["换弹耗时 −0.10 秒", "换弹耗时 −0.22 秒", "换弹耗时 −0.34 秒"],
	 "upgrades": [
		{"price":1350, "changes":{"reload": -0.22}},
		{"price":3500, "changes":{"reload": -0.34}},
	 ]},
	{"slot":Slot.FINISH, "name":"旧蓝钢", "price":55, "changes":{}},
	{"slot":Slot.FINISH, "name":"港务灰绿", "price":75, "changes":{}},
	{"slot":Slot.FINISH, "name":"山脊铜章纪念版", "price":110, "changes":{}},
]


static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var result := {"capacity":30, "damage":29, "spread_deg":6.0, "reload":1.40, "move":1.0, "lead":1.0, "recovery":1.0}
	PartLevels.apply(result, mask, PARTS, levels)
	for key in ["reload", "spread_deg"]:
		result[key] = snappedf(result[key], 0.01)
	result.mag = Layers.variant(mask, Slot.MAGAZINE)
	var forend := Layers.variant(mask, Slot.FOREND)
	result.support = Vector2([48,45,49,48][forend], 10 if forend == 2 else 9)
	PartLevels.apply_floor(result, "spread_deg", 0.1, 0.25)
	PartLevels.apply_floor(result, "reload", 0.15, 1.0)
	return result
