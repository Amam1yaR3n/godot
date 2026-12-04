extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

enum Slot { MAGAZINE, STOCK, FOREND, OPTIC, BARREL, FINISH }
enum Part { SHORT_MAG, LONG_MAG, TAB, SHORT_STOCK, WALNUT, FRAME, HONEY, GROOVED, WRAP, BEAD, AMBER, PATROL_SCOPE, SHORT_BARREL, LONG_BARREL, BANDED, BLUED, FOREST, RIDGE }
const SLOT_NAMES := ["弹匣", "枪托", "护木", "瞄具", "枪管", "机匣外观"]
const DRAW_ORDER := [Slot.STOCK, Slot.MAGAZINE, Slot.BARREL, Slot.FINISH, Slot.FOREND, Slot.OPTIC]
const PARTS := [
	{"slot":Slot.MAGAZINE, "name":"齐底短匣", "price":75, "changes":{"capacity": -5, "reload": -0.34},
	 "effects": ["10 发，换弹 1.06 秒", "11 发，换弹 0.86 秒", "12 发，换弹 0.66 秒"],
	 "upgrades": [
		{"price":1400, "changes":{"capacity": -4, "reload": -0.54}},
		{"price":3500, "changes":{"capacity": -3, "reload": -0.74}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"巡用长匣", "price":125, "changes":{"capacity": 9, "reload": 0.26},
	 "effects": ["24 发，换弹 1.66 秒", "28 发，换弹 1.58 秒", "32 发，换弹 1.50 秒"],
	 "upgrades": [
		{"price":1850, "changes":{"capacity": 13, "reload": 0.18}},
		{"price":4800, "changes":{"capacity": 17, "reload": 0.1}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"红布提耳弹匣", "price":95, "changes":{"reload": -0.22},
	 "effects": ["15 发，换弹 1.18 秒", "15 发，换弹 0.95 秒", "15 发，换弹 0.72 秒"],
	 "upgrades": [
		{"price":1550, "changes":{"reload": -0.45}},
		{"price":3900, "changes":{"reload": -0.68}},
	 ]},
	{"slot":Slot.STOCK, "name":"短尾木托", "price":85, "changes":{"move": 0.07, "spread_deg": 0.4},
	 "effects": ["瞄准移速 +7%，散布 +0.4°", "瞄准移速 +14%，散布 +0.2°", "瞄准移速 +21%，散布 +0°"],
	 "upgrades": [
		{"price":1400, "changes":{"move": 0.14, "spread_deg": 0.2}},
		{"price":3550, "changes":{"move": 0.21, "spread_deg": 0}},
	 ]},
	{"slot":Slot.STOCK, "name":"宽肩胡桃木托", "price":125, "changes":{"move": -0.05, "spread_deg": -0.8},
	 "effects": ["散布 3.2°，瞄准移速 −5%", "散布 2.6°，瞄准移速 −3%", "散布 2.0°，瞄准移速 −1%"],
	 "upgrades": [
		{"price":1650, "changes":{"move": -0.03, "spread_deg": -1.4}},
		{"price":4200, "changes":{"move": -0.01, "spread_deg": -2}},
	 ]},
	{"slot":Slot.STOCK, "name":"镂空框架托", "price":110, "changes":{"move": 0.04, "spread_deg": -0.2},
	 "effects": ["瞄准移速 +4%，散布 3.8°", "瞄准移速 +7%，散布 3.4°", "瞄准移速 +10%，散布 3.0°"],
	 "upgrades": [
		{"price":1600, "changes":{"move": 0.07, "spread_deg": -0.6}},
		{"price":4000, "changes":{"move": 0.1, "spread_deg": -1}},
	 ]},
	{"slot":Slot.FOREND, "name":"蜂蜜色短护木", "price":80, "changes":{"move": 0.05, "spread_deg": 0.2, "start_move": 0.03},
	 "effects": ["瞄准移速 +5%，由静止起步的前 0.6 秒改为 +8%，散布 +0.2°", "瞄准移速 +5%，由静止起步的前 0.6 秒改为 +18%，散布 +0.2°", "瞄准移速 +5%，由静止起步的前 0.6 秒改为 +28%，散布 +0.2°"],
	 "upgrades": [
		{"price":1250, "changes":{"move": 0.05, "spread_deg": 0.2, "start_move": 0.13}},
		{"price":3200, "changes":{"move": 0.05, "spread_deg": 0.2, "start_move": 0.23}},
	 ]},
	{"slot":Slot.FOREND, "name":"深槽长护木", "price":115, "changes":{"move": -0.03, "spread_deg": -0.6, "stationary": 0},
	 "effects": ["散布 3.4°，静止时改为 3.4°，瞄准移速 −3%", "散布 3.2°，静止时改为 2.6°，瞄准移速 −3%", "散布 3.0°，静止时改为 1.8°，瞄准移速 −3%"],
	 "upgrades": [
		{"price":1550, "changes":{"move": -0.03, "spread_deg": -0.8, "stationary": -0.6}},
		{"price":3900, "changes":{"move": -0.03, "spread_deg": -1, "stationary": -1.2}},
	 ]},
	{"slot":Slot.FOREND, "name":"沙色布缠护木", "price":95, "changes":{"recovery": 0.25},
	 "effects": ["散布收拢速度 +25%", "散布收拢速度 +50%", "散布收拢速度 +80%"],
	 "upgrades": [
		{"price":1500, "changes":{"recovery": 0.5}},
		{"price":3800, "changes":{"recovery": 0.8}},
	 ]},
	{"slot":Slot.OPTIC, "name":"白珠低照门", "price":65, "changes":{"spread_deg": -0.3, "opening2": -0.3},
	 "effects": ["散布 −0.3°，前 2 发改为 −0.6°", "散布 −0.3°，前 2 发改为 −1.2°", "散布 −0.3°，前 2 发改为 −1.8°"],
	 "upgrades": [
		{"price":1150, "changes":{"spread_deg": -0.3, "opening2": -0.9}},
		{"price":2900, "changes":{"spread_deg": -0.3, "opening2": -1.5}},
	 ]},
	{"slot":Slot.OPTIC, "name":"琥珀短窗镜", "price":115, "changes":{"lead": 0.15},
	 "effects": ["瞄准前瞻 +15%", "瞄准前瞻 +25%", "瞄准前瞻 +35%"],
	 "upgrades": [
		{"price":1500, "changes":{"lead": 0.25}},
		{"price":3850, "changes":{"lead": 0.35}},
	 ]},
	{"slot":Slot.OPTIC, "name":"巡线长镜", "price":150, "changes":{"lead": 0.25, "move": -0.06},
	 "effects": ["瞄准前瞻 +25%，瞄准移速 −6%", "瞄准前瞻 +40%，瞄准移速 −4%", "瞄准前瞻 +55%，瞄准移速 −2%"],
	 "upgrades": [
		{"price":1900, "changes":{"lead": 0.4, "move": -0.04}},
		{"price":4900, "changes":{"lead": 0.55, "move": -0.02}},
	 ]},
	{"slot":Slot.BARREL, "name":"紧凑短管", "price":105, "changes":{"interval": -0.03, "damage": -2},
	 "effects": ["间隔 0.20 秒，伤害 24", "间隔 0.18 秒，伤害 25", "间隔 0.16 秒，伤害 26"],
	 "upgrades": [
		{"price":1650, "changes":{"interval": -0.05, "damage": -1}},
		{"price":4250, "changes":{"interval": -0.07, "damage": 0}},
	 ]},
	{"slot":Slot.BARREL, "name":"长脊枪管", "price":145, "changes":{"interval": 0.03, "damage": 3},
	 "effects": ["伤害 29，间隔 0.26 秒", "伤害 34，间隔 0.25 秒", "伤害 39，间隔 0.24 秒"],
	 "upgrades": [
		{"price":1950, "changes":{"interval": 0.02, "damage": 8}},
		{"price":5100, "changes":{"interval": 0.01, "damage": 13}},
	 ]},
	{"slot":Slot.BARREL, "name":"厚箍枪管", "price":120, "changes":{"interval": 0.02, "spread_deg": -0.5, "fifth": 0},
	 "effects": ["散布 3.5°，第 5 发起改为 3.5°，间隔 0.25 秒", "散布 3.2°，第 5 发起改为 2.6°，间隔 0.25 秒", "散布 2.9°，第 5 发起改为 1.7°，间隔 0.25 秒"],
	 "upgrades": [
		{"price":1650, "changes":{"interval": 0.02, "spread_deg": -0.8, "fifth": -0.6}},
		{"price":4200, "changes":{"interval": 0.02, "spread_deg": -1.1, "fifth": -1.2}},
	 ]},
	{"slot":Slot.FINISH, "name":"旧蓝钢机匣", "price":50, "changes":{}},
	{"slot":Slot.FINISH, "name":"林务橄榄机匣", "price":65, "changes":{}},
	{"slot":Slot.FINISH, "name":"山脊纪念机匣", "price":100, "changes":{}},
]
const Layers := preload("res://buildings/ridge_arms/workbench/part_layers.gd")
const SUPPORT_X := [40, 36, 45, 41]
const MUZZLE_X := [63, 58, 75, 64]


static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var result := {"capacity":15,"damage":26,"interval":0.23,"reload":1.4,"spread_deg":4.0,"recovery":1.0,"lead":1.0,"move":1.0}
	PartLevels.apply(result, mask, PARTS, levels)
	for key in ["interval","reload","spread_deg"]:
		result[key] = snappedf(result[key],0.01)
	result.mag = Layers.variant(mask,Slot.MAGAZINE)
	result.support = Vector2(SUPPORT_X[Layers.variant(mask,Slot.FOREND)],9)
	result.muzzle = Vector2(MUZZLE_X[Layers.variant(mask,Slot.BARREL)],6)
	PartLevels.apply_floor(result, "spread_deg", 0.1, 0.25)
	PartLevels.apply_floor(result, "reload", 0.15, 1.0)
	return result
