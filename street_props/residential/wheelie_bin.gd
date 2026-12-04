extends Node

const HINGE := preload("res://street_props/residential/bin_hinge.png")
const TIP_SPEED := 87.0
var impact_state := {}
var roll_velocity := Vector2.ZERO
@onready var body := get_parent() as StaticBody2D


func _ready() -> void:
	set_physics_process(false)


func vehicle_push(incoming: Vector2, normal: Vector2, mass: float) -> float:
	var closing := -(incoming - roll_velocity).dot(normal)
	if closing <= 0.0:
		return 0.0
	impact_state.position = body.position
	var strength := closing * sqrt(mass)
	if strength >= TIP_SPEED:
		var direction := body.to_local(body.global_position + incoming).normalized()
		impact_state.throw_offset = direction * clampf(strength * 0.18, 16.0, 44.0)
		_topple(impact_state.throw_offset, true)
	else:
		roll_velocity -= normal * maxf(16.0, closing * 1.20)
		set_physics_process(true)
	return minf(closing * 0.16, 12.0)


func _physics_process(delta: float) -> void:
	var hit := body.move_and_collide(roll_velocity * delta)
	impact_state.position = body.position
	if hit:
		roll_velocity = roll_velocity.slide(hit.get_normal())
	roll_velocity = roll_velocity.move_toward(Vector2.ZERO, 108.0 * delta)
	if roll_velocity.is_zero_approx():
		set_physics_process(false)


func restore_impact(state: Dictionary) -> void:
	impact_state = state
	body.position = state.position
	if state.has("throw_offset"):
		_topple(state.throw_offset, false)


func _topple(travel: Vector2, animate: bool) -> void:
	set_physics_process(false)
	roll_velocity = Vector2.ZERO
	body.collision_layer = 0
	body.collision_mask = 0
	body.get_node("SunShadow").hide()
	body.get_node("Art").hide()
	var bin := Sprite2D.new()
	bin.name = &"TippedBin"
	bin.texture = HINGE
	bin.hframes = 4
	bin.vframes = 9
	bin.centered = false
	bin.offset = Vector2(-34, -49)
	var shade := bin.duplicate(0) as Sprite2D
	shade.name = &"TippedShadow"
	shade.modulate = Color(0.18, 0.16, 0.14, 0.22)
	shade.z_as_relative = false
	shade.z_index = 1
	shade.hide()
	body.add_child(shade)
	body.add_child(bin)
	var orientation: int = body.facing
	var side := -1.0 if travel.x < 0 else 1.0
	var angle := Vector2.UP.angle_to(Vector2(side * maxf(absf(travel.x), travel.length() * 0.75), travel.y * 0.55))
	var pose := func(t: float):
		var drop := minf(t / 0.50, 1.0)
		var settle := clampf((t - 0.50) / 0.50, 0.0, 1.0)
		var bounce := sin(settle * PI * 2.0) * (1.0 - settle)
		bin.position = (travel * (1.0 - (1.0 - t) ** 2) + Vector2.UP * absf(bounce) * 2.0).round()
		bin.rotation = angle * (drop * drop - 0.09 * bounce)
		# The lid lags behind the body, swings through contact, and settles on its hinge.
		var opening := smoothstep(0.20, 0.66, t) * 8.0 - smoothstep(0.67, 0.88, t) * 2.0 + smoothstep(0.88, 1.0, t)
		bin.frame_coords = Vector2i(orientation, roundi(opening))
		if drop >= 1.0:
			shade.show()
			shade.frame = bin.frame
			shade.position = bin.position + Vector2(1, 1 + 2.0 * absf(bounce))
			shade.rotation = bin.rotation
			bin.z_as_relative = false
			bin.z_index = 1
	if animate:
		create_tween().tween_method(pose, 0.0, 1.0, 0.75)
		pose.call(0.0)
	else:
		pose.call(1.0)
