extends "res://ui/dialogue/dialogue_panel.gd"

signal workbench_requested
signal equip_requested(gun: Texture2D)

const Armor := preload("res://characters/armor/body_armor.gd")
const CounterPreview := preload("res://buildings/ridge_arms/workbench/stock_preview.gd")
enum Page { WELCOME, GUNS, AMMO, GUN_OFFER, AMMO_OFFER, ARMOR, ARMOR_OFFER, EXPLOSIVES, EXPLOSIVE_OFFER }

var armor: Armor
var armor_row: HBoxContainer
var armor_image: TextureRect
var armor_stats: Label

var page := Page.WELCOME
var selected := 0
var from_shelf := false
var prompt: Label
var navigation: Button
var grid: GridContainer
var choices: Array[Button] = []


func _ready() -> void:
	build("枪店店员", preload("res://characters/bookshop_owner/front.png"), Rect2(18, 20, 62, 62))
	prompt = line
	navigation = back_button
	armor_row = HBoxContainer.new()
	armor_row.add_theme_constant_override("separation", 12)
	copy.add_child(armor_row)
	copy.move_child(armor_row, line.get_index() + 1)
	var mat := PanelContainer.new()
	mat.add_theme_stylebox_override("panel", _style(Color("#65787c"), 4, 4))
	armor_row.add_child(mat)
	armor_image = TextureRect.new()
	armor_image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	armor_image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mat.add_child(armor_image)
	armor_stats = _label(armor_row, 12, INK)
	grid = GridContainer.new()
	grid.add_theme_constant_override("h_separation", 4)
	grid.add_theme_constant_override("v_separation", 3)
	replies.add_child(grid)


func open(inventory: Arsenal, ammo_shelf := false) -> void:
	_arrive(inventory)
	from_shelf = ammo_shelf
	selected = 0
	_show_page(Page.AMMO if from_shelf else Page.WELCOME)


func fit() -> void:
	if not grid or not is_visible_in_tree():
		return
	# Leave room for the portrait, frame and gutter. A long purchase caption
	# gets a whole row, while short replies can share up to three columns.
	var available := minf(494, _safe_bounds().size.x - 16) - 32 - 98 - 9
	available -= navigation.get_combined_minimum_size().x + 5
	var columns := mini(3, choices.size())
	while columns > 1:
		var widths := PackedFloat32Array()
		widths.resize(columns)
		for i in choices.size():
			var col := i % columns
			widths[col] = maxf(widths[col], choices[i].get_combined_minimum_size().x)
		var total := 4.0 * (columns - 1)
		for width in widths:
			total += width
		if total <= available:
			break
		columns -= 1
	grid.columns = maxi(1, columns)
	super.fit()


func _choice(caption: String, action: Callable, enabled := true) -> Button:
	var button := reply(grid, caption, action)
	button.custom_minimum_size.y = 25
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.disabled = not enabled
	if "$" in caption:
		price_color(button, true)
	choices.append(button)
	return button


func _show_page(next: Page, receipt := "", focus_index := 0) -> void:
	_cancel_touch()
	page = next
	armor_row.visible = page in [Page.ARMOR_OFFER, Page.EXPLOSIVE_OFFER, Page.AMMO_OFFER]
	for button in choices:
		grid.remove_child(button)
		button.queue_free()
	choices.clear()
	navigation.text = "离开" if page == Page.WELCOME or (from_shelf and page == Page.AMMO) else "返回"
	match page:
		Page.WELCOME:
			prompt.text = "今天想看点什么？"
			_choice("买枪", _show_page.bind(Page.GUNS))
			_choice("改装", workbench_requested.emit)
			_choice("买子弹", _show_page.bind(Page.AMMO))
			if armor:
				_choice("买防弹衣", _show_page.bind(Page.ARMOR))
			_choice("买爆炸物", _show_page.bind(Page.EXPLOSIVES))
		Page.GUNS:
			prompt.text = "想看看哪一把？"
			for i in Arsenal.WEAPONS.size():
				var gun: Texture2D = Arsenal.WEAPONS[i]
				var name_text := str(Arsenal.GUNS[gun].name)
				_choice(name_text + (" ✓" if arsenal.owned.has(gun) else ""), _offer.bind(i))
		Page.AMMO:
			prompt.text = "选哪种子弹？"
			for i in Arsenal.Ammo.values():
				if i == Arsenal.Ammo.GATLING and not arsenal.uses_ammo(i):
					continue
				var level := arsenal.ammo_level(i)
				var caption: String = Arsenal.AMMO[i].name
				if level > 0:
					caption += " " + str(Arsenal.AMMO_LEVEL_NAMES[level])
				_choice(caption, _offer.bind(i))
		Page.EXPLOSIVES:
			prompt.text = "爆炸物"
			for i in Arsenal.EXPLOSIVES.size():
				var item: Texture2D = Arsenal.EXPLOSIVES[i]
				_choice(Arsenal.EXPLOSIVE_DATA[item].name, _explosive_offer.bind(i))
		Page.EXPLOSIVE_OFFER:
			var item: Texture2D = Arsenal.EXPLOSIVES[selected]
			var data: Dictionary = Arsenal.EXPLOSIVE_DATA[item]
			var count := arsenal.charges[item]
			var full := count >= int(data.limit)
			var affordable := arsenal.wallet.can_afford(int(data.price))
			prompt.text = data.name
			armor_image.texture = data.preview
			armor_image.custom_minimum_size = armor_image.texture.get_size() * CounterPreview.NATIVE_PITCH
			var usage := "瞄准拉环，松开投掷　·　3 秒起爆" if item == Arsenal.GRENADE else "开火安置，再按引爆"
			armor_stats.text = "%s\n携带 %d / %d" % [usage, count, data.limit]
			if not full and not affordable:
				armor_stats.text += "　余额不足"
			_choice("携带已满" if full else "购买一枚  $%d" % arsenal.wallet.purchase_price(data.price), _buy_explosive, affordable and not full)
		Page.ARMOR:
			prompt.text = "防弹衣"
			for i in Armor.MODELS.size():
				var mark := " ✓" if i == armor.equipped else ""
				_choice(str(Armor.MODELS[i].name) + mark, _armor_offer.bind(i))
		Page.ARMOR_OFFER:
			var model: Dictionary = Armor.MODELS[selected]
			prompt.text = model.name
			armor_image.texture = load("res://characters/armor/%s/counter.png" % model.id)
			armor_image.custom_minimum_size = armor_image.texture.get_size() * CounterPreview.NATIVE_PITCH
			var left: float = armor.remaining.get(selected, model.capacity)
			armor_stats.text = "耐久 %s / %d　冲刺 %s 秒\n手枪类减伤 %d%%　霰弹 %d%%\n步枪减伤 %d%%　狙击 %d%%" % [
				String.num(left, 1).trim_suffix(".0"), model.capacity, String.num(model.sprint, 1).trim_suffix(".0"), model.resist[0], model.resist[1], model.resist[2], model.resist[3]]
			var owned: bool = armor.remaining.get(selected, 0.0) > 0.0
			var wearing := armor.equipped == selected
			var affordable := arsenal.wallet.can_afford(int(model.price))
			var caption := "购买并穿戴  $%d" % arsenal.wallet.purchase_price(model.price)
			if owned:
				caption = "已穿戴" if wearing else "穿戴"
			elif not affordable:
				prompt.text += "　余额不足"
			_choice(caption, _wear_armor.bind(selected), not wearing if owned else affordable)
			if wearing:
				_choice("脱下", _wear_armor.bind(-1))
		Page.GUN_OFFER:
			_gun_offer(receipt)
		Page.AMMO_OFFER:
			_ammo_offer(receipt)
	var focus: Button = navigation
	if focus_index < choices.size() and not choices[focus_index].disabled:
		focus = choices[focus_index]
	focus.grab_focus()
	fit()
	fit.call_deferred()


func _explosive_offer(index: int) -> void:
	selected = index
	_show_page(Page.EXPLOSIVE_OFFER)


func _buy_explosive() -> void:
	var item: Texture2D = Arsenal.EXPLOSIVES[selected]
	if arsenal.buy_explosive(item):
		equip_requested.emit(item)
		_show_page(Page.EXPLOSIVE_OFFER)


func _armor_offer(index: int) -> void:
	selected = index
	_show_page(Page.ARMOR_OFFER)


func _wear_armor(index: int) -> void:
	if armor.choose(index, arsenal.wallet):
		_show_page(Page.ARMOR_OFFER)


func _offer(index: int) -> void:
	selected = index
	_show_page(Page.GUN_OFFER if page == Page.GUNS else Page.AMMO_OFFER)


func _gun_offer(receipt: String) -> void:
	var gun: Texture2D = Arsenal.WEAPONS[selected]
	var data: Dictionary = Arsenal.GUNS[gun]
	var owned := arsenal.owned.has(gun)
	var capacity := arsenal.capacity(gun)
	prompt.text = "%s%s　·　%s %d 发　·　备弹 %d / %d" % [receipt, data.name, "转轮" if gun == Arsenal.REVOLVER else "弹匣", capacity, arsenal.reserve[data.ammo], Arsenal.AMMO[data.ammo].limit]
	var affordable := owned or arsenal.wallet.can_afford(int(data.price))
	if not affordable:
		prompt.text += "　余额不足"
	if owned:
		_choice("装备" if arsenal.can_equip(gun) else "已存入武器箱", _buy_gun, arsenal.can_equip(gun))
	else:
		var verb := "购买并入箱" if arsenal.carried[Arsenal.carry_slot(gun)] else "购买并装备"
		_choice("%s  $%d" % [verb, arsenal.wallet.purchase_price(data.price)], _buy_gun, affordable)


func _buy_gun() -> void:
	var gun: Texture2D = Arsenal.WEAPONS[selected]
	var first_purchase := not arsenal.owned.has(gun)
	if first_purchase and not arsenal.buy_weapon(gun):
		return
	var carried := arsenal.can_equip(gun)
	if not first_purchase and not carried:
		return
	if carried:
		equip_requested.emit(gun)
	var receipt := "已装备 " if carried else ""
	if first_purchase:
		receipt = "要换枪，打开枪店或车库的武器箱就行。\n" + receipt
	_show_page(Page.GUN_OFFER, receipt)


func _ammo_offer(receipt: String) -> void:
	var data: Dictionary = Arsenal.AMMO[selected]
	var missing := arsenal.refill_count(selected)
	armor_image.texture = Arsenal.AMMO_PREVIEWS[selected]
	armor_image.custom_minimum_size = armor_image.texture.get_size() * CounterPreview.NATIVE_PITCH
	var stock_label := "剩余" if selected == Arsenal.Ammo.GATLING else "备弹"
	armor_stats.text = "%s %d / %d" % [stock_label, arsenal.ammo_stock(selected), data.limit]
	prompt.text = receipt + str(data.name)
	if not arsenal.uses_ammo(selected):
		prompt.text += "　尚无对应武器"
		return
	if missing == 0:
		prompt.text += "　已补满"
	else:
		var price := arsenal.refill_price(selected, missing)
		if not arsenal.wallet.can_afford(price):
			prompt.text += "　余额不足"
		_choice("补满  $%d" % arsenal.wallet.purchase_price(price), _buy_ammo, arsenal.wallet.can_afford(price))
	_ammo_upgrade_offer()


func _ammo_upgrade_offer() -> void:
	var level := arsenal.ammo_level(selected)
	var next_level := level + 1
	armor_stats.text += "\n%s　原厂伤害 +%d%%" % [Arsenal.AMMO_LEVEL_NAMES[level], Arsenal.AMMO_DAMAGE_PERCENT[level]]
	var fee := Arsenal.ammo_upgrade_price(selected, next_level)
	if fee > 0:
		armor_stats.text += " → +%d%%" % Arsenal.AMMO_DAMAGE_PERCENT[next_level]
		_choice("永久升至%s  $%d" % [Arsenal.AMMO_LEVEL_NAMES[next_level], arsenal.wallet.purchase_price(fee)],
				_upgrade_ammo.bind(selected, next_level), arsenal.wallet.can_afford(fee))
	else:
		armor_stats.text += "　已满级"


func _upgrade_ammo(kind: int, target_level: int) -> void:
	if page != Page.AMMO_OFFER or selected != kind:
		return
	var bought := arsenal.upgrade_ammo(kind, target_level)
	_show_page(Page.AMMO_OFFER, "已升级 " if bought else "升级未完成　")


func _buy_ammo() -> void:
	if arsenal.buy_ammo(selected):
		_show_page(Page.AMMO_OFFER, "")


func _back() -> void:
	match page:
		Page.EXPLOSIVE_OFFER: _show_page(Page.EXPLOSIVES, "", selected)
		Page.EXPLOSIVES: _show_page(Page.WELCOME, "", 4)
		Page.ARMOR_OFFER: _show_page(Page.ARMOR, "", selected)
		Page.ARMOR: _show_page(Page.WELCOME, "", 3)
		Page.GUN_OFFER: _show_page(Page.GUNS, "", selected)
		Page.AMMO_OFFER: _show_page(Page.AMMO, "", selected)
		Page.GUNS: _show_page(Page.WELCOME)
		Page.AMMO:
			if from_shelf:
				dismissed.emit()
			else:
				_show_page(Page.WELCOME, "", 2)
		_: dismissed.emit()
