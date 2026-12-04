@tool
extends "res://vehicles/hover_flight.gd"


func _position_rider(mode: int, step: int) -> void:
	driver_view.set_flight_pose(mode, TAU * step / flight_phases)
	if driver_view.visible:
		driver_view.turn(heading)
