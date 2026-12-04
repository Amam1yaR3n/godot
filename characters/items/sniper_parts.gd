extends RefCounted

const PartLevels := preload("res://characters/items/part_levels.gd")

const Layers := preload("res://buildings/ridge_arms/workbench/part_layers.gd")
enum Slot { OPTIC, FOREND, STOCK, MAGAZINE, RETICLE, FINISH }
const SLOT_NAMES := ["瞄具", "前护木", "枪托", "弹匣", "分划片", "机匣外观"]
const ORDER := [Slot.MAGAZINE, Slot.STOCK, Slot.FOREND, Slot.OPTIC, Slot.FINISH]
const PALMS := [Vector2(51,17), Vector2(48,16), Vector2(53,17), Vector2(50,17)]
# Palm positions are in local gameplay units, measured from the full magazine's top-left.
const GRABS := [Vector2(5,8), Vector2(5,6), Vector2(5,13), Vector2(4,12.5)]
const PARTS := [
	{"slot":Slot.OPTIC, "name":"巡街短镜", "price":100, "changes":{"zoom": 0.08, "lead": -36, "leave": 1},
	 "effects": ["开镜倍率 0.58，前瞻 112 px，收镜耗时为原厂的 100%", "开镜倍率 0.58，前瞻 124 px，收镜耗时为原厂的 83%", "开镜倍率 0.58，前瞻 136 px，收镜耗时为原厂的 66%"],
	 "upgrades": [
		{"price":1450, "changes":{"zoom": 0.08, "lead": -24, "leave": 0.83}},
		{"price":3700, "changes":{"zoom": 0.08, "lead": -12, "leave": 0.66}},
	 ]},
	{"slot":Slot.OPTIC, "name":"港湾观察镜", "price":145, "changes":{"zoom": -0.06, "lead": 32},
	 "effects": ["开镜倍率 0.44，最大前瞻 180 px", "开镜倍率 0.43，最大前瞻 200 px", "开镜倍率 0.42，最大前瞻 220 px"],
	 "upgrades": [
		{"price":2000, "changes":{"zoom": -0.07, "lead": 52}},
		{"price":5200, "changes":{"zoom": -0.08, "lead": 72}},
	 ]},
	{"slot":Slot.OPTIC, "name":"琥珀宽窗镜", "price":130, "changes":{"lead": -16, "enter": 0.8},
	 "effects": ["开镜耗时为原厂的 80%，前瞻 132 px", "开镜耗时为原厂的 65%，前瞻 140 px", "开镜耗时为原厂的 50%，前瞻 148 px"],
	 "upgrades": [
		{"price":1800, "changes":{"lead": -8, "enter": 0.65}},
		{"price":4650, "changes":{"lead": 0, "enter": 0.5}},
	 ]},
	{"slot":Slot.FOREND, "name":"短榉木护木", "price":70, "changes":{"move": 0.08, "lead": -8},
	 "effects": ["开镜移速 +8%，前瞻 140 px", "开镜移速 +16%，前瞻 144 px", "开镜移速 +24%，前瞻 148 px"],
	 "upgrades": [
		{"price":1250, "changes":{"move": 0.16, "lead": -4}},
		{"price":3200, "changes":{"move": 0.24, "lead": 0}},
	 ]},
	{"slot":Slot.FOREND, "name":"深槽胡桃木护木", "price":95, "changes":{"move": -0.06, "settle": 0.75},
	 "effects": ["镜头平移收稳耗时为原厂的 75%，开镜移速 −6%", "镜头平移收稳耗时为原厂的 58%，开镜移速 −4%", "镜头平移收稳耗时为原厂的 42%，开镜移速 −2%"],
	 "upgrades": [
		{"price":1550, "changes":{"move": -0.04, "settle": 0.58}},
		{"price":4050, "changes":{"move": -0.02, "settle": 0.42}},
	 ]},
	{"slot":Slot.FOREND, "name":"港务帆布护木", "price":80, "changes":{"move": 0.03, "micro": 0.8},
	 "effects": ["小幅推杆前瞻为原厂的 80%，满幅前瞻 100%，开镜移速 +3%", "小幅推杆前瞻为原厂的 66%，满幅前瞻 100%，开镜移速 +3%", "小幅推杆前瞻为原厂的 52%，满幅前瞻 100%，开镜移速 +3%"],
	 "upgrades": [
		{"price":1350, "changes":{"move": 0.03, "micro": 0.66}},
		{"price":3450, "changes":{"move": 0.03, "micro": 0.52}},
	 ]},
	{"slot":Slot.STOCK, "name":"短尾灰钢框架托", "price":90, "changes":{"enter": 0.85, "lead": -10},
	 "effects": ["开镜耗时为原厂的 85%，前瞻 138 px", "开镜耗时为原厂的 70%，前瞻 143 px", "开镜耗时为原厂的 55%，前瞻 148 px"],
	 "upgrades": [
		{"price":1500, "changes":{"enter": 0.7, "lead": -5}},
		{"price":3800, "changes":{"enter": 0.55, "lead": 0}},
	 ]},
	{"slot":Slot.STOCK, "name":"高脊胡桃木托", "price":100, "changes":{"lead": 14, "move": -0.05},
	 "effects": ["前瞻 162 px，开镜移速 −5%", "前瞻 180 px，开镜移速 −3%", "前瞻 198 px，开镜移速 −1%"],
	 "upgrades": [
		{"price":1550, "changes":{"lead": 32, "move": -0.03}},
		{"price":3950, "changes":{"lead": 50, "move": -0.01}},
	 ]},
	{"slot":Slot.STOCK, "name":"皮垫巡守托", "price":85, "changes":{"leave": 0.75, "enter": 1.08},
	 "effects": ["收镜耗时为原厂的 75%，开镜耗时为原厂的 108%", "收镜耗时为原厂的 58%，开镜耗时为原厂的 104%", "收镜耗时为原厂的 42%，开镜耗时为原厂的 100%"],
	 "upgrades": [
		{"price":1350, "changes":{"leave": 0.58, "enter": 1.04}},
		{"price":3450, "changes":{"leave": 0.42, "enter": 1}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"齐平短匣", "price":70, "changes":{"capacity": -2, "reload": -0.3},
	 "effects": ["3 发，换弹 1.55 秒", "3 发，换弹 1.25 秒", "3 发，换弹 0.95 秒"],
	 "upgrades": [
		{"price":1350, "changes":{"capacity": -2, "reload": -0.6}},
		{"price":3500, "changes":{"capacity": -2, "reload": -0.9}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"加长勤务匣", "price":115, "changes":{"capacity": 2, "reload": 0.3},
	 "effects": ["7 发，换弹 2.15 秒", "8 发，换弹 2.05 秒", "9 发，换弹 1.95 秒"],
	 "upgrades": [
		{"price":1800, "changes":{"capacity": 3, "reload": 0.2}},
		{"price":4700, "changes":{"capacity": 4, "reload": 0.1}},
	 ]},
	{"slot":Slot.MAGAZINE, "name":"帆布拉环匣", "price":90, "changes":{"empty_reload": -0.25},
	 "effects": ["5 发，空匣换弹 1.60 秒，非空匣 1.85 秒", "5 发，空匣换弹 1.35 秒，非空匣 1.85 秒", "5 发，空匣换弹 1.10 秒，非空匣 1.85 秒"],
	 "upgrades": [
		{"price":1500, "changes":{"empty_reload": -0.5}},
		{"price":3800, "changes":{"empty_reload": -0.75}},
	 ]},
	{"slot":Slot.RETICLE, "name":"细十字分划", "price":55, "changes":{"reticle_level": 1},
	 "effects": ["中央留空，细十字定位", "保留中央留空，随亮暗背景切换描边", "保留自适应描边，命中反馈移至外圈并保留结果色"],
	 "upgrades": [
		{"price":1050, "changes":{"reticle_level": 2}},
		{"price":2650, "changes":{"reticle_level": 3}},
	 ]},
	{"slot":Slot.RETICLE, "name":"分段环分划", "price":85, "changes":{"reticle_level": 1},
	 "effects": ["4 段显示开火冷却进度", "8 段显示进度", "保留 8 段，首次就绪时环边亮 0.15 秒"],
	 "upgrades": [
		{"price":1350, "changes":{"reticle_level": 2}},
		{"price":3400, "changes":{"reticle_level": 3}},
	 ]},
	{"slot":Slot.RETICLE, "name":"下标记分划", "price":75, "changes":{"reticle_level": 1},
	 "effects": ["标出最后 2 发和空仓", "分别标出最后 4 发和空仓", "全程显示准确余弹数，空仓标记保留"],
	 "upgrades": [
		{"price":1250, "changes":{"reticle_level": 2}},
		{"price":3100, "changes":{"reticle_level": 3}},
	 ]},
	{"slot":Slot.FINISH, "name":"旧蓝钢", "price":50, "changes":{}},
	{"slot":Slot.FINISH, "name":"港务灰绿", "price":55, "changes":{}},
	{"slot":Slot.FINISH, "name":"山脊铜嵌纪念版", "price":105, "changes":{}},
]
const EMPTY_PULL_SAVING := 0.25

static func stats(mask: int, levels: Dictionary = {}) -> Dictionary:
	var result := {"zoom":0.50,"lead":148,"enter":1.0,"leave":1.0,"settle":1.0,"micro":1.0,
		"capacity":5,"move":1.0,"reload":1.85}
	PartLevels.apply(result, mask, PARTS, levels)
	result.mag = Layers.variant(mask, Slot.MAGAZINE)
	result.reticle = Layers.variant(mask, Slot.RETICLE)
	result.support = PALMS[Layers.variant(mask, Slot.FOREND)]
	return result
