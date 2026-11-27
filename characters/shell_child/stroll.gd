extends Node

@onready var child := get_parent() as CharacterRig
@onready var start_x := child.position.x
var going_right := true
var pause := 2.5


func _physics_process(delta: float) -> void:
	if child.get_node("Combat").busy():
		return
	if pause > 0.0:
		pause -= delta
		return
	var target := start_x + 32.0 if going_right else start_x
	var step := move_toward(child.position.x, target, 14.0 * delta) - child.position.x
	var old_x := child.position.x
	var direction := CharacterRig.Facing.RIGHT if going_right else CharacterRig.Facing.LEFT
	if child.facing != direction:
		child.facing = direction
	var collision := child.move_and_collide(Vector2(step, 0))
	child.advance_walk(absf(child.position.x - old_x))
	if collision or is_equal_approx(child.position.x, target):
		child.advance_walk(0.0)
		child.facing = CharacterRig.Facing.FRONT
		going_right = not going_right
		pause = 2.5
