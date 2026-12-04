extends "res://vehicles/driver_view.gd"

# Map-space attachment points. Convert to the double-density rig after posing.
const PIVOT := Vector3(0,0,18.25)
const SITTING := Vector3(.25,-2,20.0)
const LEFT_GRIP := Vector3(1.4,12.7,21.65)
const RIGHT_GRIP := Vector3(-1.25,6.1,20.75)
var left_grip := LEFT_GRIP * 2
var right_grip := RIGHT_GRIP * 2
var roll_angle := 0.0
var lean := 0.075


func set_flight_pose(mode: int, wave: float) -> void:
	var flying := mode > 0
	roll_angle = (mode-2) * .34 if flying else .035 * sin(wave)
	var pitch := (-.085 if flying else 0.0) + .027 * sin(wave)
	var orientation := Basis(Vector3.RIGHT, pitch) * Basis(Vector3.UP, roll_angle)
	# Art coordinates are X across, Y forward, Z up. Godot's UP is the Y axis.
	var origin := PIVOT + Vector3(0,0,1.55 * sin(wave))
	seat = 2.0 * (origin + orientation * (SITTING-PIVOT))
	left_grip = 2.0 * (origin + orientation * (LEFT_GRIP-PIVOT))
	right_grip = 2.0 * (origin + orientation * (RIGHT_GRIP-PIVOT))
	lean = 0.14 if flying else 0.075


func turn(heading: int) -> void:
	var yaw := heading * TAU / 8
	_pose(heading, cos(yaw)*lean + sin(yaw)*roll_angle*.55, left_grip, right_grip)
