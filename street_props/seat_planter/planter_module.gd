@tool
extends StaticBody2D

# The names specify which neighbouring cells the planting channel connects to.
const PORTS: Array[String] = ["EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N"]
@export_enum("Straight E–W", "Straight N–S", "Corner N–E", "Corner E–S", "Corner S–W", "Corner W–N", "End E", "End S", "End W", "End N") var piece := 0:
	set(value):
		piece = value
		if is_node_ready():
			_apply_piece()


func _ready() -> void:
	_apply_piece()


func _apply_piece() -> void:
	$Art.frame = piece
	# Only exterior faces offer seats. The four anchors point out to the pavement.
	for anchor in $Seats.get_children():
		var exposed := not PORTS[piece].contains(str(anchor.name))
		if exposed and not anchor.is_in_group(&"planter_seats"):
			anchor.add_to_group(&"planter_seats")
		elif not exposed and anchor.is_in_group(&"planter_seats"):
			anchor.remove_from_group(&"planter_seats")
