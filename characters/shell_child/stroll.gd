extends Node

const Combat := preload("res://characters/npc_combat.gd")

@onready var child := get_parent() as CharacterRig
@onready var combat: Combat = child.get_node("Combat")
@onready var start_x := child.position.x
var going_right := true
var pause := 2.5


func _physics_process(delta: float) -> void:
	if combat.busy():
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
	combat.advance_gait(absf(child.position.x - old_x), delta)
	if collision or is_equal_approx(child.position.x, target):
		combat.advance_gait(0.0, delta)
		child.facing = CharacterRig.Facing.FRONT
		going_right = not going_right
		pause = 2.5
