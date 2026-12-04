@tool
extends "res://vehicles/hatchback/drivable_hatchback.gd"

const FULL := preload("res://vehicles/tipper_truck/rolling.png")
const EMPTY := preload("res://vehicles/tipper_truck/empty.png")
const UNLOAD := preload("res://vehicles/tipper_truck/unloading.png")
const UNLOAD_SHADOW := preload("res://vehicles/tipper_truck/unloading_shadow.png")
const SHADOW := preload("res://vehicles/tipper_truck/shadow.png")
const STAGE_TIME := 0.115
var loaded := true
var _occupied := false
var _clock := -1.0
@onready var loading_bay := global_position

func show_driver(occupied: bool) -> void:
	super(occupied)
	_occupied = occupied

func operation_label() -> String:
	if not _occupied or velocity.length() >= 1.0 or _clock >= 0:
		return ""
	if loaded:
		return "卸货"
	return "装货" if global_position.distance_to(loading_bay) <= 120 else ""

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("operate_vehicle") and operate():
		get_viewport().set_input_as_handled()

func operate() -> bool:
	if operation_label().is_empty():
		return false
	if loaded:
		_clock = 0
		set_physics_process(true)
		park()
		sprite.texture = UNLOAD
		$Sprite/SunShadow.texture = UNLOAD_SHADOW
		$Sprite/SunShadow.hframes = 12
		_show_stage(0)
	else:
		_set_load(true)
	return true

func _set_load(full: bool) -> void:
	loaded = full
	sprite.texture = FULL if full else EMPTY
	acceleration = 167.0 if full else 249.0
	deceleration = 169.0 if full else 262.0
	braking = 328.0 if full else 485.0
	reversal_deceleration = 147.0 if full else 218.0

func _show_stage(stage: int) -> void:
	sprite.frame_coords = Vector2i(stage,heading)
	$Sprite/SunShadow.frame_coords = sprite.frame_coords

func _physics_process(delta: float) -> void:
	super(delta)
	if _clock < 0:
		return
	set_physics_process(true)
	_clock += delta
	var stage := floori(_clock / STAGE_TIME)
	if stage < 12:
		_show_stage(stage)
		return
	_clock = -1
	$Sprite/SunShadow.texture = SHADOW
	$Sprite/SunShadow.hframes = 1
	$Sprite/SunShadow.frame = heading
	_set_load(false)
	sprite.frame_coords = Vector2i(0,heading)

func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	super(Vector2.ZERO if _clock >= 0 else movement, bounds, delta, full_speed)
