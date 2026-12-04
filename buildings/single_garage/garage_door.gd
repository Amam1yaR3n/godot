extends "res://buildings/auto_repair/roller_door.gd"

@export var interior: Rect2

@onready var roof: Sprite2D = $"../Roof"
var cutaway := false
var roof_tween: Tween


var registry: Node


func _access_allowed() -> bool:
	if not is_instance_valid(registry):
		registry = get_tree().get_first_node_in_group(&"garage_registry")
	return registry == null or registry.can_enter(get_parent().name)


func _physics_process(delta: float) -> void:
	super(delta)
	if not is_instance_valid(player):
		return
	# Keep the cutaway while the driver is standing beside the parked car.
	var bay := interior
	if cutaway:
		bay = bay.grow(3.0)
	var inside := bay.has_point(to_local(player.global_position))
	if inside == cutaway:
		return
	cutaway = inside
	if roof_tween:
		roof_tween.kill()
	roof_tween = create_tween()
	roof_tween.tween_property(roof, "self_modulate:a", 0.0 if inside else 1.0, 0.18)
