extends "res://ui/touch/service_buttons.gd"

const Upgrade := VehicleChassis.Upgrade
const PARTS := [Upgrade.POWER, Upgrade.BRAKES, Upgrade.STEERING, Upgrade.ARMOR]
const NAMES := ["动力", "刹车", "转向", "防弹装甲"]
const Wallet := preload("res://characters/polo_man/wallet.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")

var wallet: Wallet
var registry: Registry
var _vehicle: VehicleChassis
var _scan_in := 0.0
var _receipts: Dictionary[int, Tween] = {}
var _prices: Array[Label] = []


func _ready() -> void:
	visibility_changed.connect(_clear_receipts)
	for i in PARTS.size():
		var button := Button.new()
		button.custom_minimum_size = Vector2(252, 26)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		add_child(button)
		var price := Label.new()
		button.add_child(price)
		price.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		price.offset_right = -6
		price.mouse_filter = Control.MOUSE_FILTER_IGNORE
		price.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		price.theme_type_variation = &"ServicePrice"
		_prices.append(price)
		buttons.append(button)
		button.pressed.connect(_install.bind(i))


func track(vehicle: VehicleChassis, delta := 0.0) -> void:
	if vehicle != _vehicle:
		_cancel_press()
		_clear_receipts()
		_vehicle = vehicle
		_scan_in = 0.0
	if not vehicle and not visible:
		return
	_scan_in -= delta
	if vehicle and _scan_in > 0.0:
		return
	_scan_in = 0.12
	visible = _service_bay() != null
	if visible:
		_update_offers()


func _service_bay() -> StorefrontDoor:
	if not is_instance_valid(_vehicle) or not _vehicle.player_driven or _vehicle.condition.invulnerable or _vehicle.condition.wrecked or _vehicle.velocity.length_squared() > 36:
		return null
	for bay in get_tree().get_nodes_in_group(&"customs_bays"):
		if bay.contains_vehicle(_vehicle):
			return bay
	return null


func _effect(part: Upgrade, level: int) -> String:
	match part:
		Upgrade.POWER:
			return "加速 +%d%% · 极速 +%d%%" % [VehicleChassis.ACCEL_PERCENT * level, VehicleChassis.SPEED_PERCENT * level]
		Upgrade.ARMOR:
			return "最大血量 +%d%%" % (VehicleChassis.VehicleCondition.ARMOR_PERCENT * level)
		Upgrade.BRAKES:
			return "制动力 +%d%%" % (VehicleChassis.BRAKE_PERCENT * level)
		_:
			var handling := "打滑修正" if _vehicle.condition.model == "flying_nimbus" else "转向响应"
			return "%s +%d%%" % [handling, VehicleChassis.STEERING_PERCENT * level]


func _update_offers() -> void:
	for i in PARTS.size():
		buttons[i].visible = PARTS[i] != Upgrade.ARMOR or _vehicle.condition.supports_armor()
		if not buttons[i].visible:
			continue
		var installed: int = _vehicle.upgrade_levels[PARTS[i]]
		var maxed := installed == VehicleChassis.MAX_UPGRADE_LEVEL
		var level := mini(installed + 1, VehicleChassis.MAX_UPGRADE_LEVEL)
		var cost := _vehicle.upgrade_price(PARTS[i], level)
		var title := "%s %d级   %s" % [NAMES[i], level, _effect(PARTS[i], level)]
		if _receipts.has(i):
			title = "%s 已装%d级" % [NAMES[i], installed]
			if not maxed:
				title += "  →  %d级" % level
		buttons[i].disabled = maxed or not wallet.can_afford(cost)
		var caption := "已满级" if maxed else "$%d" % wallet.purchase_price(cost)
		if buttons[i].text != title or _prices[i].text != caption:
			buttons[i].text = title
			_prices[i].text = caption
			if maxed:
				_prices[i].add_theme_color_override("font_color", buttons[i].get_theme_color("font_disabled_color"))
			else:
				_prices[i].remove_theme_color_override("font_color")
			buttons[i].accessibility_name = title + " " + caption


func _install(index: int) -> void:
	if get_tree().paused or not is_visible_in_tree() or not _service_bay():
		return
	var part: VehicleChassis.Upgrade = PARTS[index]
	var installed := _vehicle.upgrade_levels[part]
	if part == Upgrade.ARMOR and not _vehicle.condition.supports_armor():
		return
	var cost := _vehicle.upgrade_price(part, installed + 1)
	if installed >= VehicleChassis.MAX_UPGRADE_LEVEL or not wallet.can_afford(cost):
		_update_offers()
		return
	_vehicle.upgrade_levels[part] = installed + 1
	var paid := registry.commit_purchase(cost) if registry.tracks(_vehicle) else wallet.spend(cost)
	if not paid:
		_vehicle.upgrade_levels[part] = installed
	else:
		if _receipts.has(index):
			_receipts[index].kill()
		var receipt := create_tween().set_ignore_time_scale(true)
		_receipts[index] = receipt
		if not DisplayServer.accessibility_should_reduce_animation():
			buttons[index].modulate = Color(0.82, 1.10, 0.86)
			receipt.tween_property(buttons[index], "modulate", Color.WHITE, 0.18)
		receipt.tween_interval(0.65)
		receipt.tween_callback(func():
			_receipts.erase(index)
			if is_visible_in_tree() and is_instance_valid(_vehicle):
				_update_offers())
	_update_offers()


func _clear_receipts() -> void:
	for index: int in _receipts:
		_receipts[index].kill()
		buttons[index].modulate = Color.WHITE
	_receipts.clear()
