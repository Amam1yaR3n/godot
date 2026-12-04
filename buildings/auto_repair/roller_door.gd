extends StaticBody2D

# Local projected ground rectangle covering the bay and its driveway.
@export var approach: Rect2
@export_range(0.1, 4.0, 0.1) var travel_seconds := 0.8

@onready var threshold: Area2D = $Threshold
@onready var barrier: CollisionShape2D = $Barrier
@onready var slats := get_node_or_null("Slats") as Sprite2D

var player: Node2D
var opening := 0.0
var requested_open := false


func _access_allowed() -> bool:
	return true


func _player_requests_open(zone: Rect2, point: Vector2) -> bool:
	return zone.has_point(point)


func _physics_process(delta: float) -> void:
	var allowed := _access_allowed()
	if not allowed and opening == 0.0:
		return
	if not is_instance_valid(player):
		player = get_tree().get_first_node_in_group(&"player") as Node2D
	# A wider departure boundary prevents cycling at the edge of the approach.
	var zone := approach.grow(16.0) if requested_open else approach
	requested_open = allowed and is_instance_valid(player) and _player_requests_open(zone, to_local(player.global_position))
	if not requested_open:
		for body in threshold.get_overlapping_bodies():
			if body is CharacterBody2D:
				requested_open = true
				break
	var target := 1.0 if requested_open else 0.0
	if opening == target:
		return
	opening = move_toward(opening, target, delta / travel_seconds)
	barrier.disabled = opening >= 0.8
	barrier.visible = not barrier.disabled
	if slats:
		var size := slats.texture.get_size()
		var rolled := roundi(opening * size.y)
		slats.visible = rolled < size.y
		slats.region_rect = Rect2(0, rolled, size.x, size.y - rolled)
