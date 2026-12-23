extends Camera2D

const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const WALK_ZOOM := 0.75
const SCOPED_ZOOM := 0.5
const SCOPED_AIM_FRACTION := 0.52
const MAX_SCOPED_LEAD := 148.0
const PARKED_ZOOM := 0.68
const FAST_ZOOM := 0.58
const FAST_SPEED := 388.0
const DRIVE_LOOK_SECONDS := 0.23
const MAX_DRIVE_LEAD := 72.0
const AIM_FRACTION := 0.24
const MAX_AIM_LEAD := 28.0
const RESPONSE := 7.0

var vehicle: VehicleChassis
var scoped := false
var scoped_zoom := SCOPED_ZOOM
var scoped_lead := MAX_SCOPED_LEAD
var enter_time := 1.0
var leave_time := 1.0
var settle_time := 1.0
var micro_lead := 1.0
var touch_scope_pressure := -1.0
var _last_aim := Vector2.ZERO
var aim_lead_scale := 1.0
var aim_displacement := Vector2.ZERO
var _pan_velocity := Vector2.ZERO
var _zoom_velocity := 0.0
@onready var _anchor := position
@onready var _subject := get_parent() as Node2D


func _ready() -> void:
	zoom = Vector2.ONE * WALK_ZOOM


func target_zoom() -> float:
	if not vehicle:
		return scoped_zoom if scoped else WALK_ZOOM
	# Absolute road speed keeps a slow bicycle tighter than a fast sports car.
	var speed := smoothstep(0.0, FAST_SPEED, vehicle.zoom_speed())
	if AppearanceBudget.limited:
		return lerpf(0.87, 0.80, speed)
	return lerpf(PARKED_ZOOM, FAST_ZOOM, speed)


func impact_kick(direction: Vector2, strength: float) -> void:
	if vehicle:
		# An impulse changes the spring's velocity while keeping position continuous.
		var impulse := -direction * lerpf(10.0, 40.0, strength)
		_pan_velocity += _subject.global_transform.affine_inverse().basis_xform(impulse)


func _process(delta: float) -> void:
	var lead := (aim_displacement * AIM_FRACTION).limit_length(MAX_AIM_LEAD) * aim_lead_scale
	var pan_rate := RESPONSE
	if vehicle:
		lead = (vehicle.velocity * DRIVE_LOOK_SECONDS).limit_length(MAX_DRIVE_LEAD)
	elif scoped:
		var desired := (aim_displacement * SCOPED_AIM_FRACTION).limit_length(scoped_lead)
		if touch_scope_pressure >= 0.0:
			desired = aim_displacement.normalized() * scoped_lead * touch_scope_pressure
		var amplitude := desired.length() / scoped_lead
		lead = desired * lerpf(micro_lead,1.0,smoothstep(0.25,1.0,amplitude))
		if _last_aim.dot(aim_displacement.normalized()) > 0.9999:
			pan_rate /= settle_time
	_last_aim = aim_displacement.normalized() if scoped else Vector2.ZERO
	# Move the follow point, so Camera2D still applies its world limits.
	var goal := _anchor + _subject.global_transform.affine_inverse().basis_xform(lead)
	var lens := target_zoom()

	# Exact critically damped springs preserve velocity when the target changes mid-motion.
	var decay := exp(-pan_rate * delta)
	var error := position - goal
	var slope := _pan_velocity + pan_rate * error
	var next_position := goal + (error + slope * delta) * decay
	_pan_velocity = (_pan_velocity - pan_rate * slope * delta) * decay
	if next_position.distance_squared_to(goal) < 0.000001 and _pan_velocity.length_squared() < 0.0001:
		next_position = goal
		_pan_velocity = Vector2.ZERO
	if position != next_position:
		position = next_position

	var zoom_rate := RESPONSE if vehicle else RESPONSE / (enter_time if scoped else leave_time)
	var zoom_decay := exp(-zoom_rate * delta)
	var zoom_error := zoom.x - lens
	var zoom_slope := _zoom_velocity + zoom_rate * zoom_error
	var next_zoom := lens + (zoom_error + zoom_slope * delta) * zoom_decay
	_zoom_velocity = (_zoom_velocity - zoom_rate * zoom_slope * delta) * zoom_decay
	if absf(next_zoom - lens) < 0.00001 and absf(_zoom_velocity) < 0.0001:
		next_zoom = lens
		_zoom_velocity = 0.0
	if zoom.x != next_zoom:
		zoom = Vector2.ONE * next_zoom
