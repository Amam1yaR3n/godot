class_name AmbientTick
## Turns an ambient creature's _process off while the player is far away, then
## wakes it before the creature can come into view. The player is never more
## than half a screen from the camera, so WAKE_RADIUS covers every visible pose.

const WAKE_RADIUS := 960.0
const RECHECK_SECONDS := 0.25


static func gate(node: Node2D) -> void:
	var timer := Timer.new()
	timer.wait_time = RECHECK_SECONDS
	timer.autostart = true
	node.add_child(timer)
	timer.timeout.connect(_refresh.bind(node, timer))
	_refresh(node, timer)


static func _refresh(node: Node2D, timer: Timer) -> void:
	if not is_instance_valid(node) or node.is_queued_for_deletion():
		return
	var player := node.get_tree().get_first_node_in_group(&"player") as Node2D
	if player == null:
		node.set_process(true)
		return
	node.set_process(node.global_position.distance_squared_to(player.global_position) <= WAKE_RADIUS * WAKE_RADIUS)
