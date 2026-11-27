@tool
extends Node

const PELICAN := preload("res://street_props/tidal_details/Pelican.tscn")
@export var piling_paths: Array[NodePath]
@export var crown_height := 26
@export var occupied := 2
@export var layout_seed := 7049

func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = layout_seed
	var free := piling_paths.duplicate()
	for i in mini(occupied, free.size()):
		var parent_pile := get_node(free.pop_at(rng.randi_range(0, free.size()-1)))
		var bird := PELICAN.instantiate() as Sprite2D
		parent_pile.add_child(bird)
		bird.position = Vector2(0, -crown_height)
		if rng.randf() < 0.5:
			bird.scale.x = -1.0
