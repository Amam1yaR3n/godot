extends "res://buildings/ridge_arms/workbench/shop_panel.gd"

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
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var box := _style(Color("#25342e"), 9, 6)
	box.border_width_top = 2
	box.border_color = Color("#b39b70")
	add_theme_stylebox_override("panel", box)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	add_child(row)
	var portrait_frame := PanelContainer.new()
	portrait_frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	portrait_frame.add_theme_stylebox_override("panel", _style(Color("#545c4b"), 2, 2))
	row.add_child(portrait_frame)
	var portrait := TextureRect.new()
	var face := AtlasTexture.new()
	face.atlas = preload("res://characters/bookshop_owner/front.png")
	face.region = Rect2(21, 21, 56, 65)
	portrait.texture = face
	portrait.custom_minimum_size = Vector2(40, 47)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait_frame.add_child(portrait)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 3)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(column)
	var header := HBoxContainer.new()
	column.add_child(header)
	var speaker := _label(header, 13, AMBER)
	speaker.text = "枪店店员"
	speaker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	navigation = _button(header, "离开", _back)
	prompt = _label(column, 14, PAPER)
	prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	armor_row = HBoxContainer.new()
	armor_row.add_theme_constant_override("separation", 12)
	column.add_child(armor_row)
	var mat := PanelContainer.new()
	mat.add_theme_stylebox_override("panel", _style(Color("#323e3b"), 4, 4))
	armor_row.add_child(mat)
	armor_image = TextureRect.new()
	armor_image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	armor_image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mat.add_child(armor_image)
	armor_stats = _label(armor_row, 12, PAPER)
	grid = GridContainer.new()
	grid.add_theme_constant_override("h_separation", 4)
	grid.add_theme_constant_override("v_separation", 3)
	column.add_child(grid)
	get_viewport().size_changed.connect(_layout)


func open(inventory: Arsenal, ammo_shelf := false) -> void:
	_arrive(inventory)
	from_shelf = ammo_shelf
	selected = 0
	_show_page(Page.AMMO if from_shelf else Page.WELCOME)


func _layout() -> void:
	var bounds := _safe_bounds()
	grid.columns = 2 if bounds.size.x < 430 else 3
	var width := minf(494, bounds.size.x - 16)
	# A wrapped message can change the minimum height after the new width settles.
	size = Vector2(width, get_combined_minimum_size().y)
	position = Vector2(roundf(bounds.get_center().x - size.x * 0.5), bounds.end.y - size.y - 8)


func _choice(caption: String, action: Callable, enabled := true) -> Button:
	var button := _button(grid, caption, action)
	button.custom_minimum_size.y = 25
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.disabled = not enabled
	if "$" in caption:
		for state in ["font_color", "font_hover_color", "font_focus_color"]:
			button.add_theme_color_override(state, GREEN)
	choices.append(button)
	return button


func _show_page(next: Page, receipt := "", focus_index := 0) -> void:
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
			for i in Arsenal.AMMO.size():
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
			var affordable := arsenal.wallet.balance >= int(data.price)
			prompt.text = data.name
			armor_image.texture = data.preview
			armor_image.custom_minimum_size = armor_image.texture.get_size() * CounterPreview.NATIVE_PITCH
			var usage := "瞄准拉环，松开投掷　·　3 秒起爆" if item == Arsenal.GRENADE else "开火安置，再按引爆"
			armor_stats.text = "%s\n携带 %d / %d" % [usage, count, data.limit]
			if not full and not affordable:
				armor_stats.text += "　余额不足"
			_choice("携带已满" if full else "购买一枚  $%d" % data.price, _buy_explosive, affordable and not full)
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
			var affordable := arsenal.wallet.balance >= int(model.price)
			var caption := "购买并穿戴  $%d" % model.price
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
	_layout()
	_layout.call_deferred()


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
	var affordable := owned or arsenal.wallet.balance >= int(data.price)
	if not affordable:
		prompt.text += "　余额不足"
	_choice("装备" if owned else "购买并装备  $%d" % int(data.price), _buy_gun, affordable)


func _buy_gun() -> void:
	var gun: Texture2D = Arsenal.WEAPONS[selected]
	if arsenal.owned.has(gun) or arsenal.buy_weapon(gun):
		equip_requested.emit(gun)
		_show_page(Page.GUN_OFFER, "已装备 ")


func _ammo_offer(receipt: String) -> void:
	var data: Dictionary = Arsenal.AMMO[selected]
	var missing := arsenal.refill_count(selected)
	armor_image.texture = Arsenal.AMMO_PREVIEWS[selected]
	armor_image.custom_minimum_size = armor_image.texture.get_size() * CounterPreview.NATIVE_PITCH
	armor_stats.text = "备弹 %d / %d" % [arsenal.reserve[selected], data.limit]
	prompt.text = receipt + str(data.name)
	if not arsenal.uses_ammo(selected):
		prompt.text += "　尚无对应武器"
		return
	var level := arsenal.ammo_level(selected)
	var next_level := level + 1
	var percent: int = Arsenal.AMMO_DAMAGE_PERCENT[level]
	armor_stats.text += "\n%s　原厂伤害 +%d%%" % [Arsenal.AMMO_LEVEL_NAMES[level], percent]
	if missing == 0:
		prompt.text += "　已补满"
	else:
		var price := arsenal.refill_price(selected, missing)
		if arsenal.wallet.balance < price:
			prompt.text += "　余额不足"
		_choice("补满  $%d" % price, _buy_ammo, arsenal.wallet.balance >= price)
	var fee := Arsenal.ammo_upgrade_price(selected, next_level)
	if fee > 0:
		armor_stats.text += " → +%d%%" % Arsenal.AMMO_DAMAGE_PERCENT[next_level]
		_choice("永久升至%s  $%d" % [Arsenal.AMMO_LEVEL_NAMES[next_level], fee],
				_upgrade_ammo.bind(selected, next_level), arsenal.wallet.balance >= fee)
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
