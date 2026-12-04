extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

const Layers := preload("res://buildings/ridge_arms/workbench/part_layers.gd")

enum Slot { MAGAZINE, STOCK, OPTIC, GRIP, FINISH }
enum Part { SHORT, LONG, LOOP, FOLDED, WIRE, WOOD, DOTS, AMBER, RING, WALNUT, RUBBER, WRAP, BLUED, PATROL, RIDGE }
const SLOT_NAMES := ["弹匣", "枪托", "瞄具", "握把", "机匣外观"]
const DRAW_ORDER := [Slot.STOCK, Slot.MAGAZINE, Slot.GRIP, Slot.FINISH, Slot.OPTIC]
const PARTS := [
	{"slot":Slot.MAGAZINE, "name":"齐底短匣", "price":70, "changes":{"capacity": -6, "reload": -0.24},
	 "effects": ["18 发，换弹 0.88 秒", "19 发，换弹 0.73 秒", "20 发，换弹 0.58 秒"],
	 "upgrades": [
		{"price":1300, "changes":{"capacity": -5, "reload": -0.39}},
		{"price":3300, "changes":{"capacity": -4, "reload": -0.54}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"窄身长匣", "price":110, "changes":{"capacity": 8, "reload": 0.22},
	 "effects": ["32 发，换弹 1.34 秒", "38 发，换弹 1.29 秒", "44 发，换弹 1.24 秒"],
	 "upgrades": [
		{"price":1750, "changes":{"capacity": 14, "reload": 0.17}},
		{"price":4550, "changes":{"capacity": 20, "reload": 0.12}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"拉环底匣", "price":90, "changes":{"reload": -0.14, "empty_reload": 0},
	 "effects": ["24 发，常规换弹 0.98 秒，空匣换弹 0.98 秒", "24 发，常规换弹 0.98 秒，空匣换弹 0.77 秒", "24 发，常规换弹 0.98 秒，空匣换弹 0.57 秒"],
	 "upgrades": [
		{"price":1400, "changes":{"reload": -0.14, "empty_reload": -0.21}},
		{"price":3650, "changes":{"reload": -0.14, "empty_reload": -0.41}},
	 ]},
	{"slot":Slot.STOCK, "name":"短框折叠托", "price":80, "changes":{"spread": -0.1, "moving_factor": 1},
	 "effects": ["散布 −10%，移动中再将散布乘以 100%", "散布 −10%，移动中再将散布乘以 84%", "散布 −10%，移动中再将散布乘以 68%"],
	 "upgrades": [
		{"price":1250, "changes":{"spread": -0.1, "moving_factor": 0.84}},
		{"price":3250, "changes":{"spread": -0.1, "moving_factor": 0.68}},
	 ]},
	{"slot":Slot.STOCK, "name":"展开式钢线托", "price":115, "changes":{"spread": -0.25, "move": -0.05},
	 "effects": ["散布 −25%，瞄准移速 −5%", "散布 −34%，瞄准移速 −3%", "散布 −43%，瞄准移速 −1%"],
	 "upgrades": [
		{"price":1650, "changes":{"spread": -0.34, "move": -0.03}},
		{"price":4250, "changes":{"spread": -0.43, "move": -0.01}},
	 ]},
	{"slot":Slot.STOCK, "name":"深木短托", "price":125, "changes":{"spread": -0.35, "move": -0.09, "sixth": 0},
	 "effects": ["散布 −35%，第 6 发起改为 −35%，瞄准移速 −9%", "散布 −35%，第 6 发起改为 −48%，瞄准移速 −9%", "散布 −35%，第 6 发起改为 −60%，瞄准移速 −9%"],
	 "upgrades": [
		{"price":1550, "changes":{"spread": -0.35, "move": -0.09, "sixth": -0.91}},
		{"price":4050, "changes":{"spread": -0.35, "move": -0.09, "sixth": -1.75}},
	 ]},
	{"slot":Slot.OPTIC, "name":"双点低照门", "price":60, "changes":{"spread": -0.08, "opening3": -0.49},
	 "effects": ["散布 −8%，前 3 发改为 −15%", "散布 −8%，前 3 发改为 −29%", "散布 −8%，前 3 发改为 −43%"],
	 "upgrades": [
		{"price":1100, "changes":{"spread": -0.08, "opening3": -1.47}},
		{"price":2800, "changes":{"spread": -0.08, "opening3": -2.45}},
	 ]},
	{"slot":Slot.OPTIC, "name":"琥珀窗短镜", "price":105, "changes":{"lead": 0.15},
	 "effects": ["瞄准前瞻 +15%", "瞄准前瞻 +24%", "瞄准前瞻 +33%"],
	 "upgrades": [
		{"price":1500, "changes":{"lead": 0.24}},
		{"price":3800, "changes":{"lead": 0.33}},
	 ]},
	{"slot":Slot.OPTIC, "name":"宽框环形镜", "price":120, "changes":{"lead": 0.22, "move": -0.04},
	 "effects": ["瞄准前瞻 +22%，瞄准移速 −4%", "瞄准前瞻 +34%，瞄准移速 −3%", "瞄准前瞻 +46%，瞄准移速 −2%"],
	 "upgrades": [
		{"price":1750, "changes":{"lead": 0.34, "move": -0.03}},
		{"price":4500, "changes":{"lead": 0.46, "move": -0.02}},
	 ]},
	{"slot":Slot.GRIP, "name":"胡桃木握片", "price":55, "changes":{"spread": -0.12},
	 "effects": ["散布 −12%", "散布 −22%", "散布 −32%"],
	 "upgrades": [
		{"price":1050, "changes":{"spread": -0.22}},
		{"price":2650, "changes":{"spread": -0.32}},
	 ]},
	{"slot":Slot.GRIP, "name":"炭灰软胶握套", "price":75, "changes":{"spread": -0.22, "reload": 0.06},
	 "effects": ["散布 −22%，换弹 1.18 秒", "散布 −32%，换弹 1.15 秒", "散布 −42%，换弹 1.12 秒"],
	 "upgrades": [
		{"price":1300, "changes":{"spread": -0.32, "reload": 0.03}},
		{"price":3350, "changes":{"spread": -0.42, "reload": 0}},
	 ]},
	{"slot":Slot.GRIP, "name":"沙色布缠握把", "price":65, "changes":{"spread": 0.08, "move": 0.05},
	 "effects": ["瞄准移速 +5%，散布 +8%", "瞄准移速 +12%，散布 +4%", "瞄准移速 +19%，散布 +0%"],
	 "upgrades": [
		{"price":1200, "changes":{"spread": 0.04, "move": 0.12}},
		{"price":3000, "changes":{"spread": 0, "move": 0.19}},
	 ]},
	{"slot":Slot.FINISH, "name":"旧蓝钢机匣", "price":45, "changes":{}},
	{"slot":Slot.FINISH, "name":"巡警灰机匣", "price":65, "changes":{}},
	{"slot":Slot.FINISH, "name":"枪店纪念版机匣", "price":95, "changes":{}},
]


static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var result := {"capacity":24,"reload":1.12,"spread":1.0,"move":1.0,"lead":1.0}
	PartLevels.apply(result, mask, PARTS, levels)
	result.spread_deg = snappedf(7.0 * result.spread, 0.01)
	result.reload = snappedf(result.reload, 0.01)
	PartLevels.apply_floor(result, "spread_deg", 0.1, 0.25)
	PartLevels.apply_floor(result, "reload", 0.15, 1.0)
	return result


static func variant(mask: int, slot: int) -> int:
	return Layers.variant(mask, slot)


static func draw_layers(canvas: CanvasItem, atlas: Texture2D, dest: Rect2, mask: int, detached := false) -> void:
	Layers.paint(canvas, atlas, dest, mask, DRAW_ORDER, detached)
