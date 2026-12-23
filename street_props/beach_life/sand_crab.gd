extends Node2D

@onready var crab: Sprite2D = $Art
var elapsed := 0.0
var direction := 1.0

func _ready() -> void:
	var seed_value := absi(hash(global_position))
	elapsed = fmod(seed_value * 0.01, 11.0)
	direction = -1.0 if seed_value % 2 else 1.0
	AmbientTick.gate(self)

func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, 11.0)
	crab.visible = elapsed < 8.6
	if not crab.visible:
		return
	var outward := smoothstep(1.2, 3.0, elapsed)
	var homeward := smoothstep(6.7, 8.0, elapsed)
	var distance_from_hole := outward - homeward
	crab.position = Vector2(direction * 31.0, 3.0) * distance_from_hole
	crab.position = crab.position.round()
	if elapsed < 0.8 or elapsed >= 8.0:
		crab.frame = 4
	elif (elapsed > 1.2 and elapsed < 3.0) or elapsed > 6.7:
		crab.frame = floori(elapsed * 12.0) % 4
	else:
		crab.frame = 0
