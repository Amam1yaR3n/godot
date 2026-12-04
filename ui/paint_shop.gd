extends "res://ui/touch/service_buttons.gd"

signal sale_requested(vehicle: VehicleChassis, proceeds: int)

enum Service { PAINT, REPAIR, SELL, REGISTER }
const Paint := preload("res://vehicles/body_paint.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const SERVICES := ["喷漆", "维修", "售卖", "登记"]
const PRICE := 80
const SALE_RATIO := 0.40
const Registry := preload("res://vehicles/vehicle_registry.gd")

@onready var confirm: Button = $Confirm
@onready var amount: Label = $Confirm/Price
var wallet: Wallet
var registry: Registry
var _service := Service.PAINT
var _quote := 0
var _vehicle: VehicleChassis
var _selected := -1
var _scan_in := 0.0


func _ready() -> void:
	var group := ButtonGroup.new()
	for i in Paint.COLORS.size():
		var button := Button.new()
		var style := StyleBoxFlat.new()
		style.bg_color = Paint.colors_from_hex(Paint.COLORS[i])[2]
		style.set_border_width_all(1)
		style.border_color = Color("#343e40")
		button.add_theme_stylebox_override("normal", style)
		button.add_theme_stylebox_override("hover", style)
		var selected := style.duplicate() as StyleBoxFlat
		selected.set_border_width_all(3)
		selected.border_color = Color("#faf5e6")
		button.add_theme_stylebox_override("pressed", selected)
		button.add_theme_stylebox_override("hover_pressed", selected)
		button.custom_minimum_size = Vector2(24, 24)
		button.toggle_mode = true
		button.button_group = group
		button.tooltip_text = Paint.NAMES[i]
		button.accessibility_name = Paint.NAMES[i]
		$Swatches.add_child(button)
		button.pressed.connect(_select.bind(i))
		buttons.append(button)
	var services := ButtonGroup.new()
	var active := StyleBoxFlat.new()
	active.bg_color = Color("#263c40")
	active.border_color = Color("#8ddbc6")
	active.border_width_bottom = 2
	active.set_corner_radius_all(2)
	for i in SERVICES.size():
		var tab := Button.new()
		tab.text = SERVICES[i]
		tab.custom_minimum_size = Vector2(43, 24)
		tab.add_theme_font_size_override("font_size", 12)
		tab.add_theme_stylebox_override("pressed", active)
		tab.add_theme_stylebox_override("hover_pressed", active)
		tab.toggle_mode = true
		tab.button_group = services
		$Services.add_child(tab)
		tab.pressed.connect(_choose_service.bind(i))
		buttons.append(tab)
	buttons.append(confirm)
	amount.text = "$%d" % PRICE


func track(vehicle: VehicleChassis, delta := 0.0) -> void:
	if vehicle != _vehicle or not vehicle:
		hide()
		_vehicle = vehicle
		_scan_in = 0.0
	if not vehicle:
		return
	_scan_in -= delta
	if _scan_in > 0.0:
		return
	_scan_in = 0.10
	var inside := _in_shop()
	if inside and not visible:
		_service = Service.PAINT
		_selected = -1
		for button: Button in $Swatches.get_children():
			button.set_pressed_no_signal(false)
	visible = inside
	if inside:
		_update_offer()


func _in_shop() -> bool:
	if not is_instance_valid(_vehicle) or not _vehicle.player_driven or not Registry.eligible(_vehicle):
		return false
	for door in get_tree().get_nodes_in_group(&"paint_shop_doors"):
		if door.contains_vehicle(_vehicle):
			return true
	return false


func _select(color: int) -> void:
	_selected = color
	for i in Paint.COLORS.size():
		buttons[i].set_pressed_no_signal(i == color)
	_update_offer()


func _choose_service(service: Service) -> void:
	_service = service
	_update_offer()


func _price() -> int:
	match _service:
		Service.REPAIR:
			return _vehicle.condition.repair_price()
		Service.SELL:
			return roundi(_vehicle.modified_value() * SALE_RATIO)
		Service.REGISTER:
			return 0 if registry.owns(_vehicle) else _vehicle.condition.insured_value
	return PRICE


func _update_offer() -> void:
	for tab: Button in $Services.get_children():
		tab.set_pressed_no_signal(tab.get_index() == _service)
	$Swatches.visible = _service == Service.PAINT
	_quote = _price()
	var caption: String
	var available := true
	match _service:
		Service.PAINT:
			var already := _selected >= 0 and _selected == int(_vehicle.get_meta(&"paint_color", -1))
			available = _selected >= 0 and not already
			if already:
				_quote = 0
			if _selected < 0:
				caption = "选择车漆"
			elif already:
				caption = "%s · 当前车漆" % Paint.NAMES[_selected]
			else:
				caption = "确认喷漆 · %s" % Paint.NAMES[_selected]
		Service.REPAIR:
			available = _quote > 0
			caption = "确认维修" if available else "车况完好"
		Service.SELL:
			caption = "确认售卖"
		Service.REGISTER:
			available = _quote > 0
			caption = "确认登记" if available else "已登记"
			if available:
				var reason := registry.registration_block(_vehicle)
				if not reason.is_empty():
					caption = reason
					available = false
	if available and _service != Service.SELL and wallet.balance < _quote:
		caption = "余额不足"
		available = false
	confirm.disabled = not available
	confirm.text = caption
	amount.text = ("+$%d" if _service == Service.SELL else "$%d") % _quote
	confirm.accessibility_name = caption + " " + amount.text


func _purchase() -> void:
	if not is_visible_in_tree() or get_tree().paused or not _in_shop():
		return
	if confirm.disabled or _quote != _price():
		_update_offer()
		return
	match _service:
		Service.PAINT:
			if _selected < 0 or _selected == int(_vehicle.get_meta(&"paint_color", -1)) or not wallet.spend(PRICE):
				return
			Paint.apply(_vehicle, _selected)
			if _vehicle.has_meta(&"placement_order"):
				var block := _vehicle.get_parent()
				var finishes: Dictionary = block.get_meta(&"vehicle_finishes", {})
				finishes[_vehicle.name] = _selected
				block.set_meta(&"vehicle_finishes", finishes)
		Service.REPAIR:
			if wallet.spend(_quote):
				_vehicle.condition.repair()
		Service.SELL:
			sale_requested.emit(_vehicle, _quote)
			return
		Service.REGISTER:
			if _quote > 0:
				registry.register(_vehicle, _quote)
	if registry.tracks(_vehicle):
		registry.save()
	_update_offer()
