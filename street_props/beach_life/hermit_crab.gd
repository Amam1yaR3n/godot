extends Node2D

@onready var art: Sprite2D = $Art
@onready var player := get_tree().get_first_node_in_group(&"player") as Node2D
var travel := 0.0
var hidden_for := 0.0

func _ready() -> void:
	travel = fmod(absi(hash(global_position)) * 0.01, 12.0)
	AmbientTick.gate(self)

func _process(delta: float) -> void:
	if is_instance_valid(player) and art.global_position.distance_squared_to(player.global_position) < 42.0 * 42.0:
		hidden_for = 1.4
	if hidden_for > 0.0:
		hidden_for = maxf(0.0, hidden_for - delta)
		art.frame = 0 if hidden_for > 0.4 else 1
		return
	travel = fmod(travel + delta, 12.0)
	var distance := smoothstep(1.0, 4.0, travel) - smoothstep(7.0, 10.0, travel)
	art.position = (Vector2(24, -4) * distance).round()
	art.flip_h = travel >= 6.0
	if (travel > 1.0 and travel < 4.0) or (travel > 7.0 and travel < 10.0):
		art.frame = 2 + floori(travel * 6.0) % 3
	else:
		art.frame = 1
