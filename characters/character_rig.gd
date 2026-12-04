@tool
class_name CharacterRig
extends CharacterBody2D

signal melee_hit
signal foot_planted(running: bool)

enum Facing { FRONT, BACK, RIGHT, LEFT }
enum Hand { LEFT, RIGHT }

@export var front_texture: Texture2D
@export var back_texture: Texture2D
@export var side_texture: Texture2D
# Gait sheet rows: front, back, right. The left side mirrors the right.
@export var walk_texture: Texture2D
@export var run_texture: Texture2D
@export_range(1.0, 256.0) var stride_length := 72.0
@export_range(1.0, 256.0) var run_stride_length := 90.0
@export var seated_texture: Texture2D
@export var hand_texture: Texture2D
@export var fall_parts_texture: Texture2D
@export var facing: Facing = Facing.FRONT:
	set(value):
		facing = value
		if is_node_ready():
			_apply_facing()

# Coordinates are in the character's local artwork pixels, relative to its feet.
@export var body_offset := Vector2(-40, -72)
@export var front_hand_offset := Vector2(26, -20)
@export var side_hand_offset := Vector2(-4, -20)
@export var aim_center := Vector2(0, -26)
@export var reach := 29.0

@onready var body: Sprite2D = $Body
@onready var hands: Array[Sprite2D] = [$Body/LeftHand, $Body/RightHand]
const ARM_SWING := [0.85, 1.0, 0.35, -0.4, -0.85, -1.0, -0.35, 0.4]
const EJECTION_TIME := 0.34
var resting_body_material: Material:
	set(value):
		resting_body_material = value
		if is_node_ready() and $HitFlashTimer.is_stopped():
			body.material = value

var interacting := false
var exposed_mount: PhysicsBody2D
var _ejection_left := 0.0
var _ejection_car: PhysicsBody2D
var _ejection_velocity := Vector2.ZERO

var _stride_phase := 0.0
var _seated := false
var _running := false
var _gait_frame := -1
var _posed: Array[bool] = [false, false]


func _ready() -> void:
	resting_body_material = body.material
	$BodyOccluder.visible = collision_layer != 0
	set_notify_transform(true)
	_update_light_anchor()
	refresh_artwork()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED and is_node_ready():
		_update_light_anchor()


func _update_light_anchor() -> void:
	var receiver := resting_body_material as ShaderMaterial
	if receiver:
		receiver.set_shader_parameter("feet_world_y", global_position.y)


func play_action_sound(stream: AudioStream, gain_db := 0.0) -> void:
	var sound := AudioStreamPlayer2D.new()
	sound.stream = stream
	sound.volume_db = gain_db
	sound.max_distance = 340.0
	add_child(sound)
	sound.finished.connect(sound.queue_free)
	sound.play()


func eject_from_vehicle(car: PhysicsBody2D, launch := Vector2.ZERO) -> void:
	play_action_sound(preload("res://characters/sounds/vehicle_ejection.wav"))
	_ejection_car = car
	car.add_collision_exception_with(self)
	_ejection_velocity = launch if not launch.is_zero_approx() else car.global_position.direction_to(global_position) * 125.0
	_ejection_left = EJECTION_TIME
	facing = preload("res://characters/melee_range.gd").facing(-_ejection_velocity)
	advance_walk(0)
	for hand: Hand in [Hand.LEFT, Hand.RIGHT]:
		var raised := hands[hand].position + Vector2(-5 if hand == Hand.LEFT else 5, -14)
		pose_hand(hand, raised, 0, false)


func exposed_to_attack() -> bool:
	return is_visible_in_tree() or (is_instance_valid(exposed_mount) and exposed_mount.is_visible_in_tree())


func ejecting() -> bool:
	return _ejection_left > 0


func advance_ejection(delta: float, bounds := Rect2()) -> void:
	var step := minf(_ejection_left, delta)
	var strength := _ejection_left / EJECTION_TIME
	var target := global_position + _ejection_velocity * strength * step
	if bounds.has_area():
		target = target.clamp(bounds.position, bounds.end)
	move_and_collide(target - global_position)
	_ejection_left -= step
	body.position.y = -roundf(8.0 * sin(PI * _ejection_left / EJECTION_TIME)) / global_scale.y
	if not ejecting():
		if is_instance_valid(_ejection_car):
			_ejection_car.remove_collision_exception_with(self)
		_ejection_car = null
		rest_hand(Hand.LEFT)
		rest_hand(Hand.RIGHT)


func flash_on_hit() -> void:
	body.material = preload("res://characters/hit_flash.tres")
	$HitFlashTimer.start()


func _end_hit_flash() -> void:
	body.material = resting_body_material


func refresh_artwork() -> void:
	body.offset = body_offset
	for hand in hands:
		hand.texture = hand_texture
	_apply_facing()


func _apply_facing() -> void:
	# The atlas orders the two side views left, right.
	const SHADOW_COLUMNS := [0, 1, 3, 2]
	$SunShadow.frame_coords = Vector2i(SHADOW_COLUMNS[facing], 3)
	var sheet := run_texture if _running and run_texture else walk_texture
	if _seated and seated_texture:
		body.texture = seated_texture
		body.hframes = 3
		body.vframes = 1
		body.frame = mini(int(facing), 2)
	elif _gait_frame >= 0 and sheet:
		body.texture = sheet
		body.hframes = ARM_SWING.size()
		body.vframes = 3
		var row := 2 if facing == Facing.LEFT else int(facing)
		body.frame_coords = Vector2i(_gait_frame, row)
	else:
		body.hframes = 1
		body.vframes = 1
		match facing:
			Facing.FRONT: body.texture = front_texture
			Facing.BACK: body.texture = back_texture
			_: body.texture = side_texture
	body.flip_h = facing == Facing.LEFT
	for which: Hand in [Hand.LEFT, Hand.RIGHT]:
		if not _posed[which]:
			rest_hand(which)


func set_seated(active: bool) -> void:
	advance_walk(0.0)
	_seated = active
	body.position = Vector2.ZERO
	if active:
		# The physics origin remains at the clear standing spot beyond the wall.
		match facing:
			Facing.FRONT: body.position = Vector2(0, -4)
			Facing.BACK: body.position = Vector2(0, 18)
			Facing.RIGHT: body.position = Vector2(-14, 4)
			Facing.LEFT: body.position = Vector2(14, 4)
	_apply_facing()


# Supply actual ground displacement in world pixels on each movement tick.
func advance_walk(distance: float, running := false) -> void:
	var next_frame := -1
	if distance > 0.0:
		var stride := run_stride_length if running else stride_length
		var next_phase := _stride_phase + distance / stride
		# Weight settles onto alternating feet at frames 1 and 5 of the eight-frame gait.
		const WEIGHT_TRANSFER_PHASE := 1.0 / 8.0
		if floori((next_phase - WEIGHT_TRANSFER_PHASE) * 2.0) > floori((_stride_phase - WEIGHT_TRANSFER_PHASE) * 2.0):
			foot_planted.emit(running)
		_stride_phase = fposmod(next_phase, 1.0)
		next_frame = floori(_stride_phase * ARM_SWING.size())
	else:
		_stride_phase = 0.0
		running = false
	if next_frame != _gait_frame or running != _running:
		_running = running
		_gait_frame = next_frame
		_apply_facing()


func grip(which: Hand) -> Marker2D:
	return hands[which].get_node("Grip") as Marker2D


# Place either hand independently. The item rotates about its grip, behind the fingers.
func pose_hand(which: Hand, at: Vector2, angle: float, behind_body: bool) -> void:
	var hand := hands[which]
	_posed[which] = true
	hand.position = at
	hand.show_behind_parent = behind_body
	hand.flip_h = false
	grip(which).rotation = angle


# Player input and NPC controllers both supply a target in world coordinates.
func aim_hand_at(which: Hand, world_target: Vector2, pullback := 0.0) -> void:
	var direction := (to_local(world_target) - aim_center).normalized()
	if direction.is_zero_approx():
		direction = Vector2.RIGHT.rotated(grip(which).rotation)
	pose_hand(which, (aim_center + direction * (reach - pullback)).round(), direction.angle(), direction.y < 0)


func rest_hand(which: Hand) -> void:
	var hand := hands[which]
	var profile := facing == Facing.LEFT or facing == Facing.RIGHT
	_posed[which] = false
	hand.flip_h = facing == Facing.LEFT
	var near_hand := Hand.RIGHT if facing == Facing.RIGHT else Hand.LEFT
	hand.show_behind_parent = profile and which != near_hand
	if profile:
		hand.position = side_hand_offset
		if facing == Facing.LEFT:
			hand.position.x *= -1
	else:
		hand.position = front_hand_offset
		var hand_on_right := Hand.LEFT if facing == Facing.FRONT else Hand.RIGHT
		if which != hand_on_right:
			hand.position.x *= -1
	if _seated:
		if profile:
			hand.position = Vector2(-6 if facing == Facing.LEFT else 6, -24)
		else:
			hand.position = Vector2(signf(hand.position.x) * 16, -23)
	elif _gait_frame >= 0:
		var swing: float = ARM_SWING[_gait_frame]
		if _running:
			swing *= 1.25
		if which == Hand.LEFT:
			swing = -swing
		if profile:
			var forward := -1 if facing == Facing.LEFT else 1
			hand.position += Vector2(roundf(7 * swing) * forward, -roundf(2 * absf(swing)))
		else:
			var forward := -1 if facing == Facing.BACK else 1
			hand.position.y += roundf(5 * swing) * forward
	grip(which).transform = Transform2D.IDENTITY
