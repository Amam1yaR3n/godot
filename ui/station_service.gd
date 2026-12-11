extends "res://ui/touch/service_buttons.gd"

const Wallet := preload("res://characters/polo_man/wallet.gd")
const FULL_TANK_PRICE := 60

@onready var refuel: Button = $Refuel
@onready var repair: Button = $Repair
@onready var _fuel_amount: Label = $Refuel/Price
@onready var _repair_amount: Label = $Repair/Price

var wallet: Wallet
var _vehicle: VehicleChassis
var _quoted_fuel := -1
var _quoted_repair := -1
var _scan_in := 0.0


func _ready() -> void:
	buttons.assign([refuel, repair])


func track(vehicle: VehicleChassis, delta := 0.0) -> void:
	if not vehicle:
		_vehicle = null
		_scan_in = 0.0
		hide()
		return
	if vehicle == _vehicle:
		_scan_in -= delta
		if _scan_in > 0.0:
			if visible:
				_update_offers()
			return
	_vehicle = vehicle
	_scan_in = 0.10
	_refresh()


func _in_forecourt() -> bool:
	if not is_instance_valid(_vehicle) or not _vehicle.player_driven or _vehicle.condition.wrecked:
		return false
	for slab: Sprite2D in get_tree().get_nodes_in_group(&"fuel_forecourts"):
		var point := slab.to_local(_vehicle.global_position)
		if slab.get_rect().has_point(point) and slab.is_pixel_opaque(point):
			return true
	return false


func _refresh() -> void:
	visible = _in_forecourt()
	if visible:
		_update_offers()


func _fuel_price() -> int:
	if not _vehicle.combustion_engine:
		return 0
	# Charge for the missing fraction, rounded up to the wallet's whole dollars.
	return FULL_TANK_PRICE - floori(clampf(_vehicle.fuel_fraction, 0.0, 1.0) * FULL_TANK_PRICE)


func _update_offers() -> void:
	refuel.visible = _vehicle.combustion_engine
	var fuel_cost := _fuel_price()
	var repair_cost := _vehicle.condition.repair_price()
	var fuel_quote := wallet.purchase_price(fuel_cost)
	var repair_quote := wallet.purchase_price(repair_cost)
	if fuel_quote != _quoted_fuel:
		_quoted_fuel = fuel_quote
		_set_quote(refuel, _fuel_amount, "加油" if fuel_cost > 0 else "油已满", fuel_quote)
	if repair_quote != _quoted_repair:
		_quoted_repair = repair_quote
		_set_quote(repair, _repair_amount, "维修" if repair_cost > 0 else "车况完好", repair_quote)
	refuel.disabled = fuel_cost == 0 or not wallet.can_pay(fuel_quote)
	repair.disabled = repair_cost == 0 or not wallet.can_pay(repair_quote)


func _set_quote(button: Button, amount: Label, caption: String, price: int) -> void:
	button.text = caption
	amount.text = "$%d" % price
	button.accessibility_name = caption + " " + amount.text


func _refuel() -> void:
	var base := _fuel_price() if _in_forecourt() else 0
	if wallet.purchase_price(base) == _quoted_fuel and wallet.spend(base):
		_vehicle.fuel_fraction = 1.0
	_refresh()


func _repair() -> void:
	var base := _vehicle.condition.repair_price() if _in_forecourt() else 0
	if wallet.purchase_price(base) == _quoted_repair and wallet.spend(base):
		_vehicle.condition.repair()
	_refresh()
