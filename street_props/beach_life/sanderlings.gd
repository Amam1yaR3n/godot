extends Node2D

const Tide := preload("res://world/main_island/beach_tide.gd")
const PLUMAGE := preload("res://street_props/beach_life/sanderling.png")
@export var inland := Vector2.UP
@onready var tide: Tide = get_tree().get_first_node_in_group(&"beach_tide")
var birds: Array[Sprite2D] = []

func _ready() -> void:
	for i in range(2 + absi(hash(global_position)) % 2):
		var bird := Sprite2D.new()
		bird.texture = PLUMAGE
		bird.hframes = 7
		bird.offset = Vector2(0, -7)
		add_child(bird)
		birds.append(bird)
	if tide == null:
		pose_flock(0.0, 0.0)
		set_process(false)
	else:
		AmbientTick.gate(self)

func _process(_delta: float) -> void:
	pose_flock(tide.phase, tide.level)

func pose_flock(phase: float, level: float) -> void:
	var tangent := Vector2(inland.y, -inland.x)
	for i in birds.size():
		var bird := birds[i]
		var lane := (i - (birds.size()-1)*0.5) * 37.0
		var run := smoothstep(0.08+i*0.035, 0.91, level)
		var path := inland * (31.0 + i*2.0) + tangent * (15.0 - 4.0*i)
		bird.position = (tangent * lane + inland * (i%2)*6.0 + path * run).round()
		if level < 0.15 + 0.035*i:
			bird.frame = [0,5,6,5][floori(phase*7.0+i)%4]
		elif run > 0.0 and run < 1.0:
			bird.flip_h = path.x * cos(phase) < 0.0
			bird.frame = 1 + floori(phase*14.0 + i) % 4
		else:
			bird.frame = 0
