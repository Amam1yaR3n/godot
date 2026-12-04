extends Node

# At walking speed the approach from silence to the water's edge takes eight seconds.
const FULL_VOLUME_DISTANCE := 24.0
const AUDIBLE_DISTANCE := 792.0

# CC0 Freesound excerpts, with the EQ and stereo placement of the shore audition.
const GULL_A := preload("res://world/main_island/ambience/gull_a.wav") # nigelcoop, 73497
const GULL_B := preload("res://world/main_island/ambience/gull_b.wav") # TheKingOfGeeks360, 861350

# Start windows on rising swells in the 28-second shore_waves loop.
const SWELL_WINDOWS := [
	Vector2(1.80, 2.10), Vector2(5.80, 6.50), Vector2(13.75, 14.05),
	Vector2(15.30, 15.52), Vector2(17.80, 18.12), Vector2(21.25, 21.60),
]

@onready var player: Node2D = $"../Objects/PoloMan"
@onready var shore: Polygon2D = $"../City/Terrain/Ground/WetSand"
@onready var waves: AudioStreamPlayer = $Waves
@onready var gulls: AudioStreamPlayer = $Gulls
@onready var gull_near_gain := gulls.volume_linear
@onready var shore_gain := waves.volume_linear
@onready var coastline := shore.polygon

var gull_wait := randf_range(1.5, 3.0)
var primary_calls_left := randi_range(3, 5)
var last_position := Vector2.INF
var target_gain := 0.0
var gain := 0.0


func _ready() -> void:
	waves.volume_linear = 0.0
	waves.play()
	waves.stream_paused = true


func _physics_process(delta: float) -> void:
	var position_on_map := shore.to_local(player.global_position)
	if position_on_map.distance_squared_to(last_position) >= 64.0:
		last_position = position_on_map
		var distance := _distance_to_waterline(position_on_map)
		target_gain = 1.0 - smoothstep(FULL_VOLUME_DISTANCE, AUDIBLE_DISTANCE, distance)

	if gain != target_gain:
		# Smooth changes between distance samples, including a fast vehicle or teleport.
		gain = lerpf(gain, target_gain, 1.0 - exp(-delta / 0.22))
		if absf(target_gain - gain) < 0.0001:
			gain = target_gain
		waves.volume_linear = shore_gain * gain
		waves.stream_paused = gain == 0.0
	_update_gulls(delta)


func _update_gulls(delta: float) -> void:
	# Use the inner part of the surf fade. A departing call can trail a little
	# farther inland than the point where a new one can start.
	var proximity := smoothstep(0.65, 0.98, gain)
	if gulls.playing:
		gulls.volume_linear = gull_near_gain * proximity
		if proximity == 0.0:
			gulls.stop()
		return
	if target_gain < 0.78 or proximity == 0.0:
		return
	gull_wait -= delta
	if gull_wait > 0.0 or not _on_swell():
		return
	if primary_calls_left > 0:
		gulls.stream = GULL_A
		primary_calls_left -= 1
	else:
		gulls.stream = GULL_B
		primary_calls_left = randi_range(3, 5)
	gulls.volume_linear = gull_near_gain * proximity
	gulls.play()
	gull_wait = randf_range(10.0, 18.0)


func _on_swell() -> bool:
	var time := waves.get_playback_position()
	for window: Vector2 in SWELL_WINDOWS:
		if time >= window.x and time <= window.y:
			return true
	return false


func _distance_to_waterline(point: Vector2) -> float:
	var nearest_squared := AUDIBLE_DISTANCE * AUDIBLE_DISTANCE
	var previous := coastline[-1]
	for vertex: Vector2 in coastline:
		var closest := Geometry2D.get_closest_point_to_segment(point, previous, vertex)
		nearest_squared = minf(nearest_squared, point.distance_squared_to(closest))
		previous = vertex
	return sqrt(nearest_squared)
