extends StorefrontDoor

@onready var barrier: CollisionShape2D = $Shutter/Barrier
@onready var interior: Area2D = $Interior
@onready var apron: Area2D = $Approach
@onready var floor_shape: CollisionShape2D = $Interior/Floor
var _held_open := false
var _exposed := false
var _fade: Tween


func _ready() -> void:
	super()
	apron.body_entered.connect(_occupancy_changed)
	apron.body_exited.connect(_occupancy_changed)
	interior.body_entered.connect(_occupancy_changed)
	interior.body_exited.connect(_occupancy_changed)


func _occupancy_changed(_body: Node2D) -> void:
	var occupied := false
	for body in interior.get_overlapping_bodies():
		if body is CharacterBody2D:
			occupied = true
			break
	var wants_open := occupied
	if not occupied:
		for body in apron.get_overlapping_bodies():
			if body is VehicleChassis or body.get_parent() is VehicleChassis:
				wants_open = true
				break
	if wants_open != _held_open:
		_held_open = wants_open
		if opened != wants_open:
			super.toggle()
	if occupied == _exposed:
		return
	_exposed = occupied
	if _fade:
		_fade.kill()
	_fade = create_tween().set_parallel(true)
	for cover: Sprite2D in [$"../BayCover", $"../RearRoof", leaf]:
		_fade.tween_property(cover, "self_modulate:a", 0.0 if occupied else 1.0, 0.15)


func toggle() -> void:
	if _held_open:
		return
	super()


func _physics_process(delta: float) -> void:
	super(delta)
	barrier.disabled = progress >= 0.8


func contains_vehicle(car: VehicleChassis) -> bool:
	if not barrier.disabled:
		return false
	var bounds := floor_shape.shape.get_rect()
	var world_to_floor := floor_shape.global_transform.affine_inverse()
	for path in [^"Footprint", ^"Trailer/Footprint", ^"Trailer/Tongue"]:
		var part := car.get_node_or_null(path) as CollisionPolygon2D
		if part:
			var to_floor := world_to_floor * part.global_transform
			for point in part.polygon:
				if not bounds.has_point(to_floor * point):
					return false
	return true
