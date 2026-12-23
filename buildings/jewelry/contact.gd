extends CanvasLayer
## The sale is committed by the confirmation action, after inspecting the carried goods.
signal closed

const TouchID := preload("res://ui/touch/touch_id.gd")
const Elias := preload("res://buildings/bait_charter_shack/rewind/elias_job.gd")
const Ines := preload("res://buildings/side_b_records/ines_job.gd")
const Dialogue := preload("res://buildings/side_b_records/interior/contact_dialogue.gd")
const StolenGoods := preload("res://buildings/jewelry/stolen_goods.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")
const Sheet := preload("res://buildings/jewelry/ContactSheet.tscn")
const ServiceButtons := preload("res://ui/touch/service_buttons.gd")
const DIAMOND := preload("res://ui/jewelry_diamond.png")

const Specialty := Registry.Specialty
const INTEL_NAMES := {Specialty.JEWELRY: "珠宝", Specialty.CASH_TRUCK: "运钞车", Specialty.LUXURY_CAR: "豪车"}

var specialty: Specialty
var contact_name: String
var intel_price: int
var registry: Registry
var portrait: Texture2D
var dialogue: Dialogue
var shade := ColorRect.new()
var sheet: Control
var ledger: StolenGoods
var wallet: Node
var wanted: Node
var confirm: Button
var _controls: ServiceButtons
var _rows: VBoxContainer
var _scroll: ScrollContainer
var _story: Array = []
var _line := 0
var _scroll_finger := -1
var _start_y := 0.0
var _start_scroll := 0


func _ready() -> void:
	layer = 18
	process_mode = PROCESS_MODE_ALWAYS
	shade.color = Color(0.09, 0.12, 0.13, 0.22)
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dialogue = Dialogue.new()
	add_child(dialogue)
	var buys_jewelry := specialty == Specialty.JEWELRY
	intel_price = StolenGoods.TREASURE_PRICE if buys_jewelry else Registry.INTEL_PRICE
	dialogue.configure(contact_name, portrait, INTEL_NAMES[specialty], intel_price, buys_jewelry)
	dialogue.intel_requested.connect(_buy_intel)
	dialogue.dismissed.connect(close)
	if buys_jewelry:
		dialogue.sale_requested.connect(_show_sale)
		_build_sale_sheet()
	_welcome()
	if specialty == Specialty.LUXURY_CAR:
		match registry.mateo_stage:
			Registry.Mateo.Stage.FIRST_MEETING:
				_story = Registry.Mateo.BRIEFING
			Registry.Mateo.Stage.PICKUP_UNREAD, Registry.Mateo.Stage.PICKUP:
				if is_instance_valid(registry.mateo_target):
					dialogue.speak("聊么里有车的位置。我要那辆小杏仁，城里哪家喷漆店都收。")
				else:
					_story = ["上一辆报废了？我又给你留了一辆。同一个车位，这次稳着点。"]
			Registry.Mateo.Stage.RETURN_UNREAD, Registry.Mateo.Stage.RETURN_READ:
				_story = Registry.Mateo.DEBRIEF
			Registry.Mateo.Stage.TRACKER_UNREAD, Registry.Mateo.Stage.TRACKER:
				dialogue.speak("用「AI爽窥」挑一辆带普通追踪器的车，开到哪家喷漆店卖都行。")
		if not _story.is_empty():
			_show_line()
	if specialty == Specialty.CASH_TRUCK:
		if registry.elias_stage == Elias.Stage.FIRST_MEETING:
			_story = Elias.BRIEFING.duplicate()
			if registry.ines_stage >= Ines.Stage.INTEL_UNREAD:
				_story[0] = "伊内丝打过招呼了。" + str(_story[0])
			_show_line()
		elif Elias.active(registry.elias_stage):
			dialogue.speak("海崖巷那家。地址在聊么里，我等你拿到保险箱里的钱。")
		elif registry.elias_stage in [Elias.Stage.DONE_UNREAD, Elias.Stage.DONE]:
			_story = Elias.SECOND_BRIEFING
			_show_line()
		elif Elias.tailing(registry.elias_stage):
			dialogue.speak("车的位置在聊么里。等押运员开了金库，拿到钱再说。")
		else:
			dialogue.speak("以后想打听哪辆车带着钱，来我这儿。一条一万。")
	if buys_jewelry and registry:
		if registry.ines_stage < Ines.Stage.JOB_UNREAD:
			_story = Ines.BRIEFING
			dialogue.sale.hide()
			_show_line()
		elif registry.ines_stage in [Ines.Stage.DONE_UNREAD, Ines.Stage.DONE]:
			_story = Ines.SECOND_BRIEFING
			dialogue.sale.hide()
			_show_line()
		elif Ines.jewelry_job(registry.ines_stage):
			dialogue.speak("把喜鹊的货摆上来，我给你结账。" if ledger.has_delivery() else "盐草甸路那家喜鹊。先打碎展柜玻璃，再拿件首饰回来。")
		elif registry.ines_stage in [Ines.Stage.INTEL_UNREAD, Ines.Stage.INTEL]:
			dialogue.speak("喜鹊的货收了。想听点值钱的消息？头一条算我的。")
		elif Ines.active(registry.ines_stage):
			dialogue.speak("步行街那家阳光便利店。位置还在聊么里。")
	get_tree().paused = true


func _build_sale_sheet() -> void:
	sheet = Sheet.instantiate()
	add_child(sheet)
	if not contact_name.is_empty():
		sheet.get_node("%Title").text = contact_name
	_controls = sheet.get_node("%Contents")
	_scroll = sheet.get_node("%Scroll")
	_scroll.get_v_scroll_bar().focus_mode = Control.FOCUS_ALL
	_rows = sheet.get_node("%Rows")
	for item_name: String in ledger.bag:
		_add_lot(item_name, ledger.bag[item_name])
	_rows.minimum_size_changed.connect(_fit_list)
	_fit_list()
	var leave: Button = sheet.get_node("%Leave")
	leave.text = "返回"
	leave.pressed.connect(_welcome)
	confirm = sheet.get_node("%Confirm")
	var price: Label = sheet.get_node("%Price")
	price.text = "$%d" % ledger.value()
	confirm.accessibility_name = confirm.text + " " + price.text
	confirm.pressed.connect(sell)
	_controls.buttons.assign([leave, confirm])


func _welcome() -> void:
	if sheet:
		sheet.hide()
	shade.show()
	dialogue.show()
	_refresh_choices()
	var first := dialogue.leave
	if dialogue.sale and not dialogue.sale.disabled:
		first = dialogue.sale
	elif not dialogue.intel.disabled:
		first = dialogue.intel
	first.grab_focus()
	dialogue.fit.call_deferred()


func _refresh_choices() -> void:
	if dialogue.sale:
		dialogue.sale.disabled = ledger.bag.is_empty() or wanted.level > 0
		dialogue.sale.text = "出售珠宝（先摆脱通缉）" if wanted.level > 0 else "出售珠宝"
	var locked := (specialty == Specialty.LUXURY_CAR and not registry.luxury_intel_available()
			or specialty == Specialty.JEWELRY and registry.ines_stage < Ines.Stage.INTEL_UNREAD
			or specialty == Specialty.CASH_TRUCK and registry.elias_stage < Elias.Stage.INTEL_UNREAD)
	if locked:
		dialogue.intel.hide()
		dialogue.intel.disabled = true
		return
	if registry.has_pending_intel(specialty):
		dialogue.intel.show()
		dialogue.intel.disabled = true
		dialogue.intel.text = "上一条情报未完成"
		dialogue.price_color(dialogue.intel, false)
		return
	if specialty == Specialty.JEWELRY:
		intel_price = StolenGoods.tip_price(registry)
	else:
		intel_price = registry.intel_price(specialty == Specialty.CASH_TRUCK)
	dialogue.intel.show()
	dialogue.price_color(dialogue.intel, intel_price > 0)
	dialogue.intel.text = "领取免费%s情报" % INTEL_NAMES[specialty] if intel_price == 0 else "购买%s情报　$%d" % [INTEL_NAMES[specialty], intel_price]
	dialogue.intel.disabled = not wallet.can_pay(intel_price)
	if dialogue.intel.disabled:
		dialogue.speak("情报费不足。")


func _show_sale() -> void:
	if not _story.is_empty() or not sheet or not dialogue.visible or dialogue.sale.disabled:
		return
	dialogue.hide()
	shade.hide()
	sheet.show()
	confirm.grab_focus()


func _show_line() -> void:
	dialogue.speak(_story[_line])
	dialogue.price_color(dialogue.intel, false)
	dialogue.intel.show()
	dialogue.intel.disabled = false
	dialogue.intel.text = "继续"
	if _line == _story.size() - 1:
		dialogue.intel.text = "知道了" if specialty == Specialty.LUXURY_CAR and registry.mateo_stage >= Registry.Mateo.Stage.RETURN_UNREAD else "接下这单"
	dialogue.intel.grab_focus()
	dialogue.fit.call_deferred()


func _advance_story() -> void:
	if _line + 1 < _story.size():
		_line += 1
		_show_line()
		return
	if specialty == Specialty.CASH_TRUCK:
		var second := registry.elias_stage >= Elias.Stage.DONE_UNREAD
		if not registry.set_elias_stage(Elias.Stage.TAIL_UNREAD if second else Elias.Stage.BANK_UNREAD):
			dialogue.speak("这单没记上。再试一次。")
			return
		_story = []
		_welcome()
		dialogue.speak("出门看聊么。点开定位就能找到那辆车。" if second else "位置发你了。海崖巷，别跑错分行。")
		return
	if specialty == Specialty.JEWELRY:
		var second := registry.ines_stage in [Ines.Stage.DONE_UNREAD, Ines.Stage.DONE]
		if not registry.set_ines_stage(Ines.Stage.JEWELRY_UNREAD if second else Ines.Stage.JOB_UNREAD):
			dialogue.speak("这单没记上。再试一次。")
			return
		_story = []
		dialogue.sale.show()
		_welcome()
		dialogue.speak("喜鹊的位置发你了。拿到货，回来找我。" if second else "地址发你了。我要步行街那家的钱。")
		return
	var returning := registry.mateo_stage >= Registry.Mateo.Stage.RETURN_UNREAD
	var committed := registry.acknowledge_mateo(true) if returning else registry.accept_mateo_job()
	if not committed:
		dialogue.speak("这单没记上。再试一次。")
		return
	_story = []
	_welcome()
	dialogue.speak("第二单发到聊么了。你挑车，我等货。" if returning else "车位发到聊么了。我等店里的电话。")


func _buy_intel() -> void:
	if not dialogue.visible or dialogue.intel.disabled or is_queued_for_deletion():
		return
	if not _story.is_empty():
		_advance_story()
		return
	var receipt: String
	if specialty == Specialty.JEWELRY:
		receipt = ledger.buy_treasure_tip(registry)
	else:
		receipt = registry.buy_intel(specialty == Specialty.CASH_TRUCK)
	_refresh_choices()
	dialogue.speak(receipt)
	dialogue.fit.call_deferred()


func _fit_list() -> void:
	_scroll.custom_minimum_size.y = minf(132, _rows.get_combined_minimum_size().y)


func _add_lot(item_name: String, lot: Dictionary) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	_rows.add_child(row)
	var image := TextureRect.new()
	image.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	image.texture = DIAMOND if item_name == ledger.COMMON else ledger.Treasures.texture(lot.icon)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	image.custom_minimum_size = Vector2(28, 28)
	row.add_child(image)
	var item := Label.new()
	item.text = "%s ×%d" % [item_name, lot.quantity] if item_name != ledger.COMMON and lot.quantity > 1 else item_name
	item.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	item.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(item)
	var price := Label.new()
	price.theme_type_variation = &"CounterPrice"
	price.text = "$%d" % lot.value
	row.add_child(price)


func sell() -> void:
	if sheet and sheet.visible and not is_queued_for_deletion():
		if ledger.sell(wallet, wanted.level, registry):
			close()
		else:
			_welcome()
			dialogue.speak("这笔账没结成，东西你先留着。")


func close() -> void:
	if is_queued_for_deletion():
		return
	queue_free()
	get_tree().paused = false
	closed.emit()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_scroll_finger = -1


func _input(event: InputEvent) -> void:
	if not sheet or not sheet.visible:
		return
	if event.is_action_pressed("ui_cancel"):
		_welcome()
	elif event is InputEventScreenTouch or event is InputEventScreenDrag:
		if _controls.handle_touch(event):
			get_viewport().set_input_as_handled()
			return
		var finger := TouchID.from_index(event.index)
		if event is InputEventScreenTouch:
			if event.pressed and not event.canceled and _scroll_finger < 0 and _scroll.get_global_rect().has_point(event.position):
				_scroll_finger = finger
				_start_y = event.position.y
				_start_scroll = _scroll.scroll_vertical
			elif finger == _scroll_finger and (not event.pressed or event.canceled):
				_scroll_finger = -1
		elif finger == _scroll_finger:
			_scroll.scroll_vertical = _start_scroll + roundi(_start_y - event.position.y)
	else:
		return
	get_viewport().set_input_as_handled()
