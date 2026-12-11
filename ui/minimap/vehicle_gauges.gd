extends Control

const SYMBOLS := preload("res://ui/minimap/vehicle_symbols.png")
const CAR := Rect2(0, 0, 22, 18)
const PUMP := Rect2(22, 0, 22, 18)
const SYMBOL_SIZE := Vector2(11, 9)
const GOOD := Color("#a2c09a")
const LOW := Color("#e3b867")
const CRITICAL := Color("#ee8276")
const STEPS := 20

var _health := -1
var _fuel := -1


func track(vehicle: VehicleChassis) -> void:
	var health := -1
	var fuel := -1
	if vehicle:
		var condition := vehicle.condition
		# Cycles have an indestructible frame and no damage pool.
		health = ceili(STEPS * float(condition.health) / condition.max_health) if condition.max_health > 0 else STEPS
		if vehicle.combustion_engine:
			fuel = ceili(STEPS * vehicle.fuel_fraction)
	if health == _health and fuel == _fuel:
		return
	_health = health
	_fuel = fuel
	visible = health >= 0
	queue_redraw()


func _draw() -> void:
	_gauge(Vector2(8, 8), _health, CAR)
	if _fuel >= 0:
		_gauge(Vector2(26, 8), _fuel, PUMP)


func _gauge(center: Vector2, value: int, symbol: Rect2) -> void:
	var ink := GOOD
	if value <= STEPS * 0.15:
		ink = CRITICAL
	elif value <= STEPS * 0.50:
		ink = LOW
	var dial := Rect2(center - Vector2(8, 8), Vector2(16, 16))
	draw_texture_rect_region(SYMBOLS, dial, Rect2(0, 18, 32, 32))
	if value > 0:
		var frame := Rect2((value % 8) * 32, 18 + floori(value / 8.0) * 32, 32, 32)
		draw_texture_rect_region(SYMBOLS, dial, frame, ink)
	draw_texture_rect_region(SYMBOLS, Rect2(center - SYMBOL_SIZE * 0.5, SYMBOL_SIZE), symbol, ink)
