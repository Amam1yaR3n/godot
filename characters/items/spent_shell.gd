extends Node2D

const FRAMES := preload("res://characters/items/spent_shell.png")
const CELL := 7
const FLIGHT := 0.44
const BOUNCE := 0.16
const RELEASE_HEIGHT := 14.0

var _start: Vector2
var _drift: Vector2
var _age := 0.0
var _height := RELEASE_HEIGHT
var _initial_turns: float
var _spin: float


func eject(origin: Vector2, forward: Vector2) -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_start = origin + Vector2.DOWN * RELEASE_HEIGHT
	_drift = (forward * 0.32 - forward.orthogonal()).normalized() * randf_range(21.0, 26.0)
	_initial_turns = -forward.angle() / TAU
	_spin = -1.0 if _drift.x > 0.0 else 1.0
	global_position = _start


func _process(delta: float) -> void:
	var was_airborne := _age < FLIGHT
	_age += delta
	var just_landed := was_airborne and _age >= FLIGHT
	var flight := clampf(_age / FLIGHT, 0.0, 1.0)
	var bounce := clampf((_age - FLIGHT) / BOUNCE, 0.0, 1.0)
	global_position = (_start + _drift * (flight + 0.16 * bounce)).round()
	_height = RELEASE_HEIGHT * (1.0 - flight) + 80.0 * flight * (1.0 - flight)
	if not just_landed:
		_height += 12.0 * bounce * (1.0 - bounce)
	if _age >= 2.0:
		queue_free()
		return
	modulate.a = 1.0 - smoothstep(1.6, 2.0, _age)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(-2, 0, 4, 1), Color("#48393c55"))
	var turns := _initial_turns + _spin * 2.3 * minf(_age, FLIGHT + BOUNCE)
	var frame := posmod(roundi(turns * 8.0), 8)
	var region := Rect2(frame * CELL, 0, CELL, CELL)
	draw_texture_rect_region(FRAMES, Rect2(-3, -3 - roundf(_height), CELL, CELL), region)
