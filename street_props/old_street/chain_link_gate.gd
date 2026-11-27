@tool
extends Node2D

enum Facing { FRONT, BACK, LEFT, RIGHT }
const LATCH_OFFSETS = [Vector2(48,0),Vector2(-48,0),Vector2(0,28.8),Vector2(0,-28.8)]
const INWARD = [Facing.RIGHT, Facing.LEFT, Facing.FRONT, Facing.BACK]

@export var facing: Facing = Facing.FRONT:
	set(value):
		facing = value
		if is_node_ready(): _apply_pose()
@export var open := false:
	set(value):
		open = value
		if is_node_ready(): _apply_pose()
## Turn off a post when the adjacent fence panel already provides that support.
@export_flags("Hinge", "Latch") var own_posts := 3:
	set(value):
		own_posts = value
		if is_node_ready(): _apply_pose()

func _ready() -> void:
	_apply_pose()

func _apply_pose() -> void:
	$Leaf.facing = INWARD[facing] if open else facing
	$LatchPost.position = LATCH_OFFSETS[facing]
	for i in 2:
		var post: StaticBody2D = $HingePost if i == 0 else $LatchPost
		post.visible = bool(own_posts & (1 << i))
		post.get_node("Foot").set_deferred("disabled", not post.visible)
