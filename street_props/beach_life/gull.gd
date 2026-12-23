extends Node2D

@onready var art: Sprite2D = $Art
@onready var shade: Polygon2D = $Shade
@onready var player := get_tree().get_first_node_in_group(&"player") as Node2D
var idle := 0.0
var hop := 1.0
var start_x := 0.0
var end_x := 0.0
var was_near := false

func _ready() -> void:
	idle = fmod(absi(hash(global_position)) * 0.01, 7.0)
	AmbientTick.gate(self)

func _process(delta: float) -> void:
	var near_player := is_instance_valid(player) and art.global_position.distance_squared_to(player.global_position) < 48.0 * 48.0
	if hop >= 1.0 and (idle >= 9.0 or (near_player and not was_near)):
		start_x = art.position.x
		var direction := -1.0 if start_x > 0.0 else 1.0
		if near_player and absf(start_x) < 24.0:
			direction = -1.0 if player.global_position.x > art.global_position.x else 1.0
		end_x = clampf(start_x + direction * 26.0, -34.0, 34.0)
		art.flip_h = end_x < start_x
		idle = 0.0
		hop = 0.0
	was_near = near_player
	if hop < 1.0:
		hop = minf(hop + delta / 0.8, 1.0)
		art.position = Vector2(lerpf(start_x,end_x,hop), -14.0*sin(hop*PI)).round()
		shade.position.x = art.position.x
		art.frame = 3 if hop < 0.2 else 4 if hop < 0.62 else 5
	else:
		idle += delta
		art.frame = [1,2,1,0][floori(idle*3.0)%4] if idle > 3.0 and idle < 5.2 else 0
