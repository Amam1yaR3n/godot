extends Node2D

const FACES := [CharacterRig.Facing.RIGHT, CharacterRig.Facing.FRONT, CharacterRig.Facing.FRONT,
		CharacterRig.Facing.FRONT, CharacterRig.Facing.LEFT, CharacterRig.Facing.BACK,
		CharacterRig.Facing.BACK, CharacterRig.Facing.BACK]

@onready var vehicle := get_parent().get_parent() as VehicleChassis
@onready var rider: CharacterRig = $Driver
var braced := false


func turn(heading: int) -> void:
	rider.facing = FACES[heading]
	$Foreground.frame = heading
	_balance(heading)


func roll(_phase: int, _steering := 0) -> void:
	var moving := vehicle.speed_ratio > 0.15
	if moving != braced:
		braced = moving
		_balance(vehicle.heading)


func _balance(heading: int) -> void:
	var sway := Vector2.from_angle(heading * TAU / 8.0)
	rider.body.rotation = sway.x * 0.065 if braced else 0.0
	for hand: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		var side := 1 if hand == CharacterRig.Hand.LEFT else -1
		var reach := 25 if braced else 21
		var ground := Vector2(4.0, side * reach).rotated(heading * TAU / 8.0)
		rider.pose_hand(hand, Vector2(ground.x, ground.y * 0.4 - 21).round(), 0.0, ground.y < -4)
