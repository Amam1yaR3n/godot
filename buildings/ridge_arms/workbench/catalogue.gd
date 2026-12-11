extends "res://buildings/ridge_arms/workbench/shop_panel.gd"

const Preview := preload("res://buildings/ridge_arms/workbench/stock_preview.gd")
const MedicineSlots := preload("res://ui/medicine_slots.gd")
const Rev := Arsenal.RevolverParts
const REV_ICONS := preload("res://buildings/ridge_arms/workbench/revolver/icons.png")
const Scoped := Arsenal.SniperParts
const SCOPED_ICONS := preload("res://buildings/ridge_arms/workbench/sniper/icons.png")
const ShellParts := Arsenal.ShotgunParts
const SHOTGUN_ICONS := preload("res://buildings/ridge_arms/workbench/shotgun/icons.png")
const AK_ICONS := preload("res://buildings/ridge_arms/workbench/ak/icons.png")
const CARBINE_ICONS := preload("res://buildings/ridge_arms/workbench/carbine/icons.png")
const UZI_ICONS := preload("res://buildings/ridge_arms/workbench/uzi/icons.png")
const ICONS := preload("res://buildings/ridge_arms/workbench/part_icons.png")
const LEVEL_NAMES := ["", "Ⅰ", "Ⅱ", "Ⅲ"]
var next_level := 0
var preview_round_states := 3
var gun := Arsenal.PISTOL
var parts := Arsenal.PARTS
var slots := Arsenal.SLOT_NAMES
var title: Label
var switch_gun: Button
var selected := 0
var preview_upgrade := true
var rows: Array[Button] = []
var variant_bar: GridContainer
var variant_buttons: Array[Button] = []
var stat_cells: Array[Label] = []
var bars: Array[ProgressBar] = []
var cash: Label
var heading: Label
var info: Label
var status: Label
var indicator_state: Button
var confirm: Button
var secondary: Button
var list: VBoxContainer
var preview: Preview
var stats: GridContainer


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_theme_stylebox_override("panel", _style(Color("#242f2b"), 10, 6))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 3)
	add_child(column)
	var header := HBoxContainer.new()
	column.add_child(header)
	var mark := TextureRect.new()
	var crest := AtlasTexture.new()
	crest.atlas = preload("res://buildings/ridge_arms/interior/room.png")
	crest.region = Rect2(138, 20, 54, 14)
	mark.texture = crest
	mark.custom_minimum_size = Vector2(40, 14)
	mark.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mark.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	header.add_child(mark)
	title = _label(header, 17, AMBER)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	switch_gun = _button(header, "", _switch_weapon)
	cash = _label(header, 14, GREEN)
	_button(header, "返回柜台", dismissed.emit)
	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 9)
	column.add_child(body)
	scroll = ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	scroll.custom_minimum_size.x = 132
	body.add_child(scroll)
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 2)
	scroll.add_child(list)
	var detail := VBoxContainer.new()
	detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail.add_theme_constant_override("separation", 2)
	body.add_child(detail)
	heading = _label(detail, 15, PAPER)
	variant_bar = GridContainer.new()
	variant_bar.columns = 3
	detail.add_child(variant_bar)
	var mat := PanelContainer.new()
	mat.add_theme_stylebox_override("panel", _style(Color("#323e3c"), 1, 1))
	mat.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail.add_child(mat)
	detail.sort_children.connect(_sync_preview_pitch)
	preview = Preview.new()
	preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mat.add_child(preview)
	stats = GridContainer.new()
	stats.columns = 3
	stats.add_theme_constant_override("h_separation", 4)
	stats.add_theme_constant_override("v_separation", 0)
	detail.add_child(stats)
	for i in 6:
		var metric := VBoxContainer.new()
		metric.add_theme_constant_override("separation", 1)
		metric.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		stats.add_child(metric)
		stat_cells.append(_label(metric, 11, PAPER))
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size.y = 2
		bar.add_theme_stylebox_override("background", _style(Color("#48544d"),0,0))
		bar.add_theme_stylebox_override("fill", _style(Color("#b9a680"),0,0))
		metric.add_child(bar)
		bars.append(bar)
	info = _label(detail, 11, AMBER)
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var footer := HBoxContainer.new()
	column.add_child(footer)
	status = _label(footer, 11, PAPER)
	status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status.clip_text = true
	indicator_state = _button(footer, "", _cycle_indicator)
	indicator_state.hide()
	secondary = _button(footer, "", _alternate)
	confirm = _button(footer, "", _confirm)
	minimum_size_changed.connect(_layout)
	get_viewport().size_changed.connect(_layout)
	SafeArea.watch(self, _layout)
	_layout()


func _sync_preview_pitch() -> void:
	if variant_buttons.is_empty():
		return
	var detail := variant_bar.get_parent() as VBoxContainer
	var mat := preview.get_parent() as PanelContainer
	var gap := detail.get_theme_constant("separation")
	var row_height := variant_buttons[0].get_combined_minimum_size().y
	var row_step := row_height + variant_bar.get_theme_constant("v_separation")
	var note_height := info.get_line_height() + gap
	# Budget against the fullest tab for each gun. A purchase, extra row or
	# comparison note must never change the native pixel size mid-preview.
	var spare := detail.size.y - heading.get_combined_minimum_size().y - stats.get_combined_minimum_size().y
	spare -= 3 * gap + mat.get_theme_stylebox("panel").get_minimum_size().y + row_height + 2
	var columns := variant_bar.columns
	var pistol_rows := floori((Arsenal.options_for_slot(Arsenal.Slot.MAGAZINE).size() - 1.0) / columns)
	var muzzle_rows := floori((Arsenal.options_for_slot(Arsenal.Slot.MUZZLE).size() - 1.0) / columns)
	var carbine_options := Arsenal.options_for_slot(Arsenal.CarbineParts.Slot.BARREL, Arsenal.CarbineParts.PARTS)
	var carbine_rows := floori((carbine_options.size() - 1.0) / columns)
	var pistol_height := spare - maxf(pistol_rows * row_step, muzzle_rows * row_step + note_height)
	var carbine_height := spare - carbine_rows * row_step - note_height
	var long_bounds := Preview.CARBINE_BOUNDS.size.max(Preview.RevLayout.PREVIEW_BOUNDS.size).max(Preview.UziLayout.PREVIEW_BOUNDS.size).max(Preview.AkView.Layout.PREVIEW_BOUNDS.size).max(Preview.ShotgunView.Layout.PREVIEW_BOUNDS.size).max(Preview.SniperView.Layout.PREVIEW_BOUNDS.size)
	var width_limit := (detail.size.x - 16) / maxf(Preview.PISTOL_BOUNDS.size.x, long_bounds.x)
	var height_limit := minf(pistol_height / Preview.PISTOL_BOUNDS.size.y, carbine_height / long_bounds.y)
	preview.pitch = clampf(minf(width_limit, height_limit), 0, Preview.NATIVE_PITCH)


func _layout() -> void:
	var bounds := _safe_bounds()
	var slots := get_tree().get_first_node_in_group(&"medicine_slots") as MedicineSlots
	if slots and slots.is_visible_in_tree() and not get_tree().paused:
		bounds.size.y = minf(bounds.size.y, slots.counter_reserved_rect().position.y - bounds.position.y)
	var extent := Vector2(minf(550, bounds.size.x-12), minf(304, bounds.size.y-8))
	scroll.custom_minimum_size.x = 108 if extent.x < 500 else 132
	stats.columns = 2 if extent.x < 500 else 3
	variant_bar.columns = 2 if extent.x < 430 else 3
	size = extent
	position = (bounds.get_center() - extent * 0.5).round()


func open(inventory: Arsenal) -> void:
	_arrive(inventory)
	_select_weapon(Arsenal.PISTOL)


func _switch_weapon() -> void:
	_select_weapon(_next_weapon())


func _next_weapon() -> Texture2D:
	var order := [Arsenal.PISTOL, Arsenal.REVOLVER, Arsenal.UZI, Arsenal.CARBINE, Arsenal.AK47, Arsenal.SHOTGUN, Arsenal.SNIPER]
	for offset in range(1, order.size()+1):
		var next: Texture2D = order[(order.find(gun)+offset) % order.size()]
		if arsenal.owned.has(next):
			return next
	return gun


func _select_weapon(next: Texture2D) -> void:
	if not arsenal.owned.has(next):
		return
	gun = next
	var titles := {Arsenal.PISTOL:"手枪", Arsenal.REVOLVER:"左轮", Arsenal.UZI:"冲锋枪", Arsenal.CARBINE:"卡宾", Arsenal.AK47:"AK", Arsenal.SHOTGUN:"霰弹枪", Arsenal.SNIPER:"狙击步枪"}
	title.text = titles[gun] + "改装"
	var next_gun := _next_weapon()
	switch_gun.visible = next_gun != gun
	switch_gun.text = "改装" + str(titles[next_gun])
	preview.revolver = gun == Arsenal.REVOLVER
	preview.uzi = gun == Arsenal.UZI
	preview.sniper = gun == Arsenal.SNIPER
	preview.shotgun = gun == Arsenal.SHOTGUN
	preview.ak = gun == Arsenal.AK47
	preview.carbine = gun == Arsenal.CARBINE
	parts = Arsenal.parts_for(gun)
	var icons := ICONS
	match gun:
		Arsenal.SNIPER:
			slots = Scoped.SLOT_NAMES
			icons = SCOPED_ICONS
		Arsenal.SHOTGUN:
			slots = ShellParts.SLOT_NAMES
			icons = SHOTGUN_ICONS
		Arsenal.AK47:
			slots = Arsenal.AkParts.SLOT_NAMES
			icons = AK_ICONS
		Arsenal.CARBINE:
			slots = Arsenal.CarbineParts.SLOT_NAMES
			icons = CARBINE_ICONS
		Arsenal.UZI:
			slots = Arsenal.UziParts.SLOT_NAMES
			icons = UZI_ICONS
		Arsenal.REVOLVER:
			slots = Rev.SLOT_NAMES
			icons = REV_ICONS
		_:
			slots = Arsenal.SLOT_NAMES
	if rows.is_empty():
		for slot in Arsenal.SLOT_NAMES.size():
			var button := _button(list, "", _select_row.bind(slot))
			button.custom_minimum_size.y = 25
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			var icon := AtlasTexture.new()
			icon.atlas = icons
			button.icon = icon
			rows.append(button)
	for i in rows.size():
		rows[i].visible = i < slots.size()
		(rows[i].icon as AtlasTexture).atlas = icons
	scroll.scroll_vertical = 0
	_select_row(0)
	_layout()


func _select_row(index: int) -> void:
	rows[index].grab_focus()
	var equipped := Arsenal.slot_part(arsenal.fitted_for(gun), index, parts)
	selected = equipped if equipped >= 0 else Arsenal.options_for_slot(index, parts)[0]
	preview_upgrade = true
	status.text = ""
	_render()


func _choose_variant(index: int) -> void:
	selected = int(variant_buttons[index].get_meta("part"))
	preview_upgrade = true
	status.text = ""
	_render()


func _render() -> void:
	_cancel_touch()
	cash.text = "$%d  " % arsenal.wallet.balance
	var slot: int = parts[selected].slot
	for i in slots.size():
		var equipped := Arsenal.slot_part(arsenal.fitted_for(gun), i, parts)
		var icon_part := selected if slot == i else equipped
		if icon_part < 0:
			icon_part = Arsenal.options_for_slot(i, parts)[0]
		var icon := rows[i].icon as AtlasTexture
		icon.region = Rect2(0, icon_part * 48, 64, 48)
		rows[i].add_theme_constant_override("icon_max_width", 32)
		rows[i].text = slots[i] + ("  ✓" if equipped >= 0 else "")
		rows[i].add_theme_stylebox_override("normal", _style(Color("#6b604a") if i == slot else Color("#34403b")))
	confirm.disabled = false
	_show_part()
	confirm.add_theme_color_override("font_color", GREEN if "$" in confirm.text else PAPER)
	preview.queue_redraw()


func _cycle_indicator() -> void:
	preview.preview_rounds = posmod(preview.preview_rounds - 1, preview_round_states)
	_render()


func _card_values(s: Dictionary) -> Array:
	var damage := arsenal.hit_damage(gun, s.get("damage", Arsenal.SHOT_DAMAGE[gun]))
	match gun:
		Arsenal.SNIPER:
			return [snappedf(s.zoom,0.01),roundi(s.enter*100),s.capacity,s.lead,s.reload,roundi(s.move*100)]
		Arsenal.SHOTGUN:
			return [s.interval, s.spread_deg, s.capacity, roundi(s.lead*100), ShellParts.SHELL_TIME, roundi(s.move*100)]
		Arsenal.CARBINE, Arsenal.AK47, Arsenal.UZI:
			return [damage, s.spread_deg, s.capacity, roundi(s.lead*100), s.reload, roundi(s.move*100)]
		Arsenal.REVOLVER:
			return [damage, s.spread_deg, s.capacity, roundi(s.lead*100), s.reload, roundi(60.0/s.interval)]
	return [damage, s.spread_deg, s.capacity, s.reach, s.reload, roundi(60.0/s.interval)]


func _performance_card(projected: Dictionary) -> void:
	var values := _card_values(projected)
	var old := _card_values(arsenal.stats_for(gun, arsenal.fitted_for(gun)))
	var revolver := gun == Arsenal.REVOLVER
	var labels := ["威力", "连射散布", "转轮" if revolver else "弹匣", "前瞻" if revolver else "射程", "换弹", "射速"]
	var units := ["", "°", " 发", "%" if revolver else " px", " 秒", "/分"]
	# Fixed scales across tiers keep a longer bar meaningful after a second purchase.
	var scores := [values[0]/(45.0 if revolver else 40.0), 1.0 - values[1]/8.0,
		values[2]/(7.0 if revolver else 32.0), values[3]/(135.0 if revolver else 792.0),
		(0.15 if revolver else Arsenal.MIN_RELOAD)/values[4], values[5]*Arsenal.MIN_INTERVAL/60.0]
	if gun in [Arsenal.UZI, Arsenal.CARBINE, Arsenal.AK47]:
		labels[3] = "前瞻"
		labels[5] = "瞄准移速"
		units[3] = "%"
		units[5] = "%"
		var max_capacity := 52.0 if gun == Arsenal.AK47 else (44.0 if gun == Arsenal.UZI else 32.0)
		scores[2] = values[2] / max_capacity
		scores[4] = (0.38 if gun == Arsenal.AK47 else 0.58) / values[4]
		scores[3] = values[3] / (146.0 if gun == Arsenal.UZI else 155.0)
		scores[5] = values[5] / (119.0 if gun == Arsenal.UZI else (140.0 if gun == Arsenal.AK47 else 126.0))
	if gun == Arsenal.SHOTGUN:
		labels = ["泵动周期", "连射散布", "容量", "前瞻", "常规装填", "瞄准移速"]
		units = [" 秒", "°", " 发", "%", " 秒", "%"]
		scores = [0.42/values[0], 1.0-values[1]/8.0, values[2]/12.0, values[3]/135.0, ShellParts.EMPTY_FIRST/values[4], values[5]/143.0]
	if gun == Arsenal.SNIPER:
		labels = ["缩放","开镜耗时","容量","前瞻","常规换弹","瞄准移速"]
		units = ["","%"," 发"," px"," 秒","%"]
		scores = [values[0]/0.6,28.0/values[1],values[2]/9.0,values[3]/270.0,0.95/values[4],values[5]/124.0]
	for i in 6:
		var change := " → %s" % str(values[i]) if old[i] != values[i] else ""
		stat_cells[i].text = "%s %s%s%s" % [labels[i], old[i], change, units[i]]
		var better: bool = values[i] < old[i] if i == 4 or i == 1 or (gun == Arsenal.SHOTGUN and i == 0) else values[i] > old[i]
		stat_cells[i].self_modulate = Color.WHITE if change.is_empty() else (GREEN if better else Color("#e2a195"))
		if gun == Arsenal.SNIPER and i == 0:
			stat_cells[i].self_modulate = Color.WHITE
		bars[i].value = 100.0 * float(scores[i])
	stats.show()


func _show_part() -> void:
	var part: Dictionary = parts[selected]
	var slot: int = part.slot
	var options := Arsenal.options_for_slot(slot, parts)
	while variant_buttons.size() < options.size():
		var option := _button(variant_bar, "", _choose_variant.bind(variant_buttons.size()))
		option.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		variant_buttons.append(option)
	for n in variant_buttons.size():
		var button := variant_buttons[n]
		button.visible = n < options.size()
		if not button.visible:
			continue
		var i := options[n]
		button.set_meta("part", i)
		button.text = parts[i].name
		if Arsenal.has_part(arsenal.fitted_for(gun), i):
			button.text += " ✓"
		button.add_theme_stylebox_override("normal", _style(Color("#6b604a") if preview_upgrade and i == selected else Color("#34403b")))
	var paid := Arsenal.has_part(arsenal.paid_for(gun), selected)
	preview.parts = Arsenal.with_part(arsenal.fitted_for(gun), selected, preview_upgrade, parts)
	secondary.text = "预览原厂" if preview_upgrade else "预览配件"
	secondary.show()
	heading.text = slots[slot] if preview_upgrade else "原厂" + str(slots[slot])
	var level := arsenal.level_for(gun, selected)
	next_level = 0
	if preview_upgrade and part.has("upgrades"):
		heading.text = "%s %s" % [part.name, LEVEL_NAMES[level]]
		if Arsenal.has_part(arsenal.fitted_for(gun), selected) and level <= part.upgrades.size():
			next_level = level + 1
			level = next_level
			heading.text += " → " + LEVEL_NAMES[level]
	var projected := arsenal.stats_for(gun, preview.parts, selected, next_level)
	_performance_card(projected)
	preview.show_loader = gun == Arsenal.REVOLVER and slot == Rev.Slot.LOADER
	preview.show_glass = gun == Arsenal.SNIPER and slot == Scoped.Slot.RETICLE
	preview.indicator_level = projected.get("indicator_level", 1)
	indicator_state.visible = gun == Arsenal.SHOTGUN and selected == ShellParts.Part.INDICATOR and preview_upgrade
	if indicator_state.visible:
		preview_round_states = [3, 4, int(projected.capacity) + 1][preview.indicator_level - 1]
		preview.preview_rounds = mini(preview.preview_rounds, preview_round_states - 1)
		indicator_state.text = "预览：%d 发" % preview.preview_rounds
	else:
		preview.preview_rounds = 2
	info.text = ""
	if preview_upgrade:
		if part.has("effects"):
			info.text = part.effects[level - 1]
			if projected.has("floor_bonus"):
				info.text += "　组合触底后，散布收拢 +%d%%" % roundi(projected.floor_bonus * 100.0)
		else:
			info.text = "外观配件"
	info.visible = not info.text.is_empty()
	confirm.text = "恢复原厂" if not preview_upgrade else ("安装配件" if paid else "购买并安装  $%d" % arsenal.wallet.purchase_price(part.price))
	if next_level > 0:
		var price: int = part.upgrades[next_level - 2].price
		confirm.text = "升至%s  $%d" % [LEVEL_NAMES[next_level], arsenal.wallet.purchase_price(price)]
		confirm.disabled = not arsenal.wallet.can_afford(price)
		if confirm.disabled:
			status.text = "余额不足"
	elif preview.parts == arsenal.fitted_for(gun):
		confirm.text = "已装配"
		confirm.disabled = true
	if preview_upgrade and not paid and not arsenal.wallet.can_afford(int(part.price)):
		confirm.disabled = true
		status.text = "余额不足"
	if not arsenal.can_store_displaced(preview.parts, gun):
		confirm.disabled = true
		status.text = "备弹空间不足"


func _alternate() -> void:
	status.text = ""
	preview_upgrade = not preview_upgrade
	_render()


func _confirm() -> void:
	if confirm.disabled:
		return
	if next_level > 0:
		var bought := arsenal.upgrade_part(gun, selected, next_level)
		_render()
		if bought:
			status.text = "已升至" + LEVEL_NAMES[arsenal.level_for(gun, selected)]
	elif arsenal.install(selected, preview_upgrade, gun):
		_render()
		status.text = "已安装 " + str(parts[selected].name) if preview_upgrade else "已恢复原厂"
