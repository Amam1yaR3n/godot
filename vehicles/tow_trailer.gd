@tool
extends CharacterBody2D

const DEPTH := Vector2(1.0, 0.6)
const SECTOR := TAU / 8.0
@export var ground_outline: PackedVector2Array
@export var tongue_base := Vector2(12.0, 8.0)
@export var hitch_height := 6.25
@export var wheel_radius := 5.0

var yaw := 0.0
var _phase := 0.0

func set_pose(axle: Vector2, angle: float, hitch: Vector2, painted_hitch: Vector2, travel: float) -> void:
	global_position = axle
	yaw = angle
	var direction := posmod(roundi(angle / SECTOR), 8)
	var artwork_angle := direction * SECTOR
	var points := PackedVector2Array()
	for pt in ground_outline:
		points.append(pt.rotated(artwork_angle) * DEPTH)
	$Footprint.polygon = points
	var left := Vector2(tongue_base.x, -tongue_base.y).rotated(artwork_angle) * DEPTH
	var right := tongue_base.rotated(artwork_angle) * DEPTH
	$Tongue.polygon = PackedVector2Array([left, right, hitch - axle])
	var eye := painted_hitch - axle - Vector2(0, hitch_height * 0.8)
	$Drawbar.points = PackedVector2Array([left - Vector2(0, hitch_height * 0.8), eye, right - Vector2(0, hitch_height * 0.8)])
	_phase = fposmod(_phase + travel, TAU * wheel_radius)
	$Sprite.frame_coords = Vector2i(floori(_phase / (TAU * wheel_radius) * 12), direction)
	$Shadow.frame = direction
