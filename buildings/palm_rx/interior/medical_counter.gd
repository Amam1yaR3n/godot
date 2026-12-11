extends "res://buildings/food_counter/food_counter.gd"

const Medication := preload("res://buildings/palm_rx/interior/medicine.gd")
const Catalog := preload("res://characters/polo_man/medicine_catalog.gd")
@export_flags("药房", "诊所", "医院") var outlet := 1

var _pending: Medication
var _recovery_basis := Label.new()


func _ready() -> void:
	super()
	_recovery_basis.text = "恢复量按各项上限计算"
	_recovery_basis.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_recovery_basis.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_recovery_basis.add_theme_font_size_override("font_size", 10)
	_recovery_basis.add_theme_color_override("font_color", Menu.DETAIL_INK)
	menu.replies.add_child(_recovery_basis)
	var samples := {}
	for product: Medication in menu.stock:
		samples[product.medicine_id] = product
	menu.stock.clear()
	for id: String in Catalog.stock:
		var dose: Catalog.Dose = Catalog.stock[id]
		if not (dose.outlets & outlet):
			continue
		var product: Medication = samples.get(id)
		if not product:
			product = Medication.new()
			product.hide()
			add_child(product)
		product.configure(id)
		menu.stock.append(product)
	menu.slot_selected.connect(_purchase)
	if wallet:
		wallet.medicines_changed.connect(_refresh_replacements)


func _hands_allow_order() -> bool:
	return not held_item or not till.robbed


func _buy(sample: Product) -> void:
	if not menu.visible or not wallet or not menu.stock.has(sample):
		return
	_pending = sample as Medication
	if not wallet.can_afford(sample.price):
		_declined = true
		menu.speak("钱不够，再看看别的？")
		return
	var free := wallet.medicines.find("")
	if free >= 0:
		_purchase(free)
	else:
		_show_replacements()


func _show_replacements() -> void:
	_recovery_basis.hide()
	var labels := PackedStringArray()
	var stats: Array[PackedInt32Array] = []
	for id in wallet.medicines:
		labels.append("空栏" if id.is_empty() else Catalog.stock[id].title)
		stats.append(PackedInt32Array() if id.is_empty() else Catalog.stock[id].recovery_stats())
	menu.choose_slot(_pending.item_name, labels, stats)


func _refresh_replacements() -> void:
	if _pending and not menu.replacement_choices.is_empty():
		_show_replacements()


func _purchase(slot: int) -> void:
	if not _pending or not menu.visible or slot < 0 or slot >= wallet.medicines.size():
		return
	var replacing := not wallet.medicines[slot].is_empty()
	var selected := _pending
	_pending = null
	if not wallet.buy_medicine(selected.medicine_id, slot):
		_pending = selected
		_declined = true
		menu.speak("购药失败，余额和栏位已保留。")
		return
	_declined = false
	bubbles.thank_customer()
	_close_menu()
	if replacing:
		var slots := get_tree().get_first_node_in_group(&"medicine_slots")
		if slots:
			slots.present_replacement(slot)


func _close_menu() -> void:
	_recovery_basis.show()
	_pending = null
	menu.reset_choices()
	super()
