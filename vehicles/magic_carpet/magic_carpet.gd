@tool
extends "res://vehicles/hover_flight.gd"

@onready var rider: CharacterRig = $Sprite/DriverView/Driver


func _position_rider(_mode: int, step: int) -> void:
	# The standing rig and the woven centre rise on the same baked phase.
	rider.position.y = -roundf(1.6 * (15.0 + 1.55 * sin(TAU * step / flight_phases)))
