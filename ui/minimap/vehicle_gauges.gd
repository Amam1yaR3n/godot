extends Control

const SYMBOLS := preload("res://ui/minimap/vehicle_symbols.png")
const CAR := Rect2(0, 0, 22, 18)
const PUMP := Rect2(22, 0, 22, 18)
const SYMBOL_SIZE := Vector2(11, 9)
const GOOD := Color("#44cc53")
const LOW := Color("#ffcc40")
const CRITICAL := Color("#f0524c")
const FACE := Color("#202635")
const TRACK := Color("#323a4a")
const STEPS := 1000

var _health := -1
var _fuel := -1


func track(vehicle: VehicleChassis) -> void:
	var health := -1
	var fuel := -1
	if vehicle:
		var condition := vehicle.condition
		# Cycles have an indestructible frame and no damage pool.
		health = roundi(STEPS * float(condition.health) / condition.max_health) if condition.max_health > 0 else STEPS
		if vehicle.combustion_engine:
			fuel = roundi(STEPS * vehicle.fuel_fraction)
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
	draw_circle(center, 8.0, FACE, true, -1, true)
	draw_arc(center, 7.0, 0, TAU, 48, TRACK, 1.5, true)
	if value > 0:
		draw_arc(center, 7.0, -PI / 2, -PI / 2 + TAU * value / STEPS, 48, ink, 1.5, true)
	draw_texture_rect_region(SYMBOLS, Rect2(center - SYMBOL_SIZE * 0.5, SYMBOL_SIZE), symbol, ink)
