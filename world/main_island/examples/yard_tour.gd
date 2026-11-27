extends Node

@export_enum("停车", "洗晒", "维修", "聚餐", "园艺", "水上活动", "儿童活动") var example := 0

@onready var game := get_parent()


func _ready() -> void:
	await get_tree().physics_frame
	visit(example)


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
			var step := 1 if event.keycode == KEY_PAGEDOWN else -1
			if visit(wrapi(example + step, 0, get_child_count())):
				get_viewport().set_input_as_handled()


func visit(index: int) -> bool:
	if game._driving or game._seated or game._held_item:
		return false
	var player: CharacterBody2D = game.player
	var stop := get_child(index) as Marker2D
	var pose := player.global_transform
	# Keep a clear standing spot if a pedestrian is passing the marked gate.
	for offset in [Vector2.ZERO, Vector2.RIGHT*22, Vector2.LEFT*22, Vector2.DOWN*22, Vector2.UP*22]:
		pose.origin = stop.global_position + offset
		if player.test_move(pose, Vector2.ZERO, null, 0.1, true):
			continue
		player.global_position = pose.origin
		player.reset_physics_interpolation()
		game.camera.reset_smoothing()
		game.camera.force_update_scroll()
		example = index
		return true
	return false
