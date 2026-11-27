extends Node

# Combustion pulses per second in the two CRF250 loops.
const IDLE_HZ := 18.5
const RIDE_HZ := 31.0
const FULL_HZ := 40.0

@onready var idle: AudioStreamPlayer = $Idle
@onready var ride: AudioStreamPlayer = $Ride
var revs := 0.0
var pull := 0.0
var fade := 0.0
var previous_speed := 0.0


func start() -> void:
	revs = 0.0
	pull = 0.0
	fade = 0.0
	previous_speed = 0.0
	update_mix(0.0, 0.0, 0.0)
	idle.play()
	ride.play()


func update_mix(speed: float, throttle: float, delta: float) -> void:
	# Open the exhaust during acceleration, then let it settle under steady throttle.
	var acceleration := (speed - previous_speed) / maxf(delta, 0.001)
	previous_speed = speed
	var load_target := clampf(acceleration * 0.75, 0.0, 1.0) if throttle > 0.0 else 0.0
	var load_time := 0.10 if load_target > pull else 0.80
	pull = lerpf(pull, load_target, 1.0 - exp(-delta / load_time))

	var target := clampf(0.75 * speed + 0.25 * throttle + 0.12 * pull, 0.0, 1.0)
	var rev_time := 0.20 if target > revs else 0.42
	revs = lerpf(revs, target, 1.0 - exp(-delta / rev_time))
	var pulse_hz := lerpf(IDLE_HZ, FULL_HZ, revs)
	idle.pitch_scale = pulse_hz / IDLE_HZ
	ride.pitch_scale = pulse_hz / RIDE_HZ

	var angle := smoothstep(0.04, 0.62, revs) * PI / 2.0
	fade = move_toward(fade, 1.0, delta / 0.22)
	# A sustained high pitch carries further in the mix than a brief throttle opening.
	var cruise_db := -37.5 + 2.0 * smoothstep(0.0, 0.50, revs) - 1.5 * smoothstep(0.70, 1.0, revs)
	var gain := db_to_linear(lerpf(cruise_db, -23.0, pull)) * fade
	idle.volume_linear = gain * maxf(0.0, cos(angle))
	ride.volume_linear = gain * sin(angle)


func stop() -> void:
	idle.stop()
	ride.stop()
