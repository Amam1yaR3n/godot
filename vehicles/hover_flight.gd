@tool
extends VehicleChassis

@export var flight_phases := 8
@export var atlas_columns := 16
@export var bank_levels := 2

var phase := 0.0
var bank := 0.0
var airspeed := 0.0
var flying := false
var pose := 0
@onready var sensor: VisibleOnScreenNotifier2D = $VisibilitySensor
@onready var ground_shadow: Sprite2D = $Sprite/SunShadow
@onready var front_edge: Sprite2D = $Sprite/DriverView/Foreground
@onready var wind := $FlightWind


func _ready() -> void:
	super()
	set_process(false)
	if not Engine.is_editor_hint():
		sensor.screen_entered.connect(func(): set_process(not condition.wrecked))
		sensor.screen_exited.connect(set_process.bind(false))


func drive(movement: Vector2, bounds: Rect2, delta: float, full_speed := false) -> void:
	if condition.wrecked or delta <= 0.0:
		return
	_begin_contact_step(delta)
	var input := movement.limit_length(1.0)
	var target := input * (drive_speed if full_speed else drive_speed * cruise_speed_ratio)
	var rate := acceleration * power if target.length_squared() > velocity.length_squared() else deceleration * brake_multiplier()
	var turn := 0.0
	if velocity.length_squared() > 100.0 and not input.is_zero_approx():
		turn = clampf(velocity.angle_to(input) / deg_to_rad(46), -1.0, 1.0) * smoothstep(20, 115, velocity.length())
		rate *= 1.0 + steering_bonus() * absf(turn)
	bank = move_toward(bank, turn, delta * 4.5)
	velocity = velocity.move_toward(target, rate * delta * _traction())
	if not velocity.is_zero_approx():
		_set_travel_angle(velocity.angle())
	_advance_zoom_speed(velocity.length(), target.length(), rate * delta)
	var start := global_position
	_advance_chassis(bounds, delta, 0)
	airspeed = clampf(global_position.distance_to(start) / (drive_speed * delta), 0.0, 1.0)
	flying = airspeed > (0.10 if flying else 0.20)
	if player_driven:
		wind.set_speed(airspeed)


func _process(delta: float) -> void:
	phase = fposmod(phase + delta * lerpf(0.54, 1.30, airspeed), 1.0)
	var step := floori(phase * flight_phases)
	var mode := 1 + bank_levels + roundi(bank * bank_levels) if flying else 0
	var next := mode * flight_phases + step
	if next == pose:
		return
	pose = next
	for layer: Sprite2D in [sprite, ground_shadow, front_edge]:
		var region := layer.region_rect
		region.position = Vector2((pose % atlas_columns) * region.size.x, (pose / atlas_columns) * region.size.y)
		layer.region_rect = region
	_position_rider(mode, step)


func _position_rider(_mode: int, _step: int) -> void:
	pass


func park() -> void:
	super()
	airspeed = 0.0
	flying = false
	bank = 0.0


func wheel_contacts() -> PackedVector2Array:
	return PackedVector2Array()
