extends Node2D

@export var pedaling: Texture2D
@export var seat: Vector3
@export var wheel_grips: Vector3
@export_range(0.0, 0.65) var forward_lean := 0.0
@export var driver_scale := 0.36
@onready var rig: CharacterRig = $Driver
@onready var foreground: Sprite2D = $Foreground

func _ready() -> void:
	rig.scale = Vector2.ONE * driver_scale
	rig.collision_layer = 0
	rig.collision_mask = 0
	rig.get_node("Feet").disabled = true
	rig.set_seated(true)
	rig.body.position = Vector2.ZERO
	rig.get_node("ContactShadow").hide()
	rig.get_node("SunShadow").hide()

func project(point: Vector3, heading: int) -> Vector2:
	var ground := Vector2(point.x, point.y).rotated((heading - 2) * TAU / 8.0)
	return Vector2(ground.x, 0.6 * ground.y - 0.8 * point.z).round()

func turn(heading: int) -> void:
	var cross := Vector3(wheel_grips.x, 0, 0)
	var center := Vector3(seat.x, wheel_grips.y, wheel_grips.z)
	_pose(heading, cos(heading * TAU / 8.0) * forward_lean, center + cross, center - cross)


func _pose(heading: int, tilt: float, left_grip: Vector3, right_grip: Vector3) -> void:
	rig.position = project(seat, heading)
	const FACES := [CharacterRig.Facing.RIGHT, CharacterRig.Facing.FRONT, CharacterRig.Facing.FRONT,
		CharacterRig.Facing.FRONT, CharacterRig.Facing.LEFT, CharacterRig.Facing.BACK,
		CharacterRig.Facing.BACK, CharacterRig.Facing.BACK]
	rig.facing = FACES[heading]
	rig.body.rotation = tilt
	for hand: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		var target := left_grip if hand == CharacterRig.Hand.LEFT else right_grip
		rig.pose_hand(hand, rig.body.to_local(to_global(project(target, heading))).round(), 0, heading >= 5)
	foreground.frame_coords.y = heading
	roll(foreground.frame_coords.x)

func roll(phase: int, _steering := 0) -> void:
	foreground.frame_coords.x = phase
	if pedaling:
		rig.body.texture = pedaling
		rig.body.hframes = 12
		rig.body.vframes = 3
		rig.body.frame_coords = Vector2i(phase, mini(int(rig.facing),2))
