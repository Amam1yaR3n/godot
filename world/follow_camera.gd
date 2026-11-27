extends Camera2D

# At the target window size each step adds one screen pixel per art pixel.
const ZOOM_STEP := 0.25
const MIN_WALK_ZOOM := 0.5
const MAX_ZOOM := 1.25
const ZOOM_RESPONSE := 10.0

var _walking_zoom := 0.75
var _target_zoom := _walking_zoom
var _driving := false
var _zoom_velocity := 0.0


func _ready() -> void:
	zoom = Vector2.ONE * _walking_zoom
	set_process(false)


func set_driving(driving: bool) -> void:
	_driving = driving
	_set_target(_walking_zoom - ZOOM_STEP if driving else _walking_zoom)


func _unhandled_input(event: InputEvent) -> void:
	var step: float
	if event.is_action_pressed("camera_zoom_in"):
		step = ZOOM_STEP
	elif event.is_action_pressed("camera_zoom_out"):
		step = -ZOOM_STEP
	else:
		return
	var minimum := MIN_WALK_ZOOM - ZOOM_STEP if _driving else MIN_WALK_ZOOM
	_set_target(clampf(_target_zoom + step, minimum, MAX_ZOOM))
	if not _driving:
		_walking_zoom = _target_zoom
	get_viewport().set_input_as_handled()


func target_zoom() -> float:
	return _target_zoom


func _set_target(value: float) -> void:
	if value == _target_zoom:
		return
	_target_zoom = value
	set_process(true)


func _process(delta: float) -> void:
	# A critically damped spring keeps its velocity when another scroll changes the target.
	var error := zoom.x - _target_zoom
	var slope := _zoom_velocity + ZOOM_RESPONSE * error
	var decay := exp(-ZOOM_RESPONSE * delta)
	var next_error := (error + slope * delta) * decay
	_zoom_velocity = (_zoom_velocity - ZOOM_RESPONSE * slope * delta) * decay
	if absf(next_error) < 0.0001 and absf(_zoom_velocity) < 0.001:
		zoom = Vector2.ONE * _target_zoom
		_zoom_velocity = 0.0
		set_process(false)
	else:
		zoom = Vector2.ONE * (_target_zoom + next_error)
