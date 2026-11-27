@tool
extends StaticBody2D

# Directions lead to the next piece on the 32 × 20 world-pixel grid.
const PORTS = ["EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N"]
const ART = preload("res://street_props/yard_wall/wall.png")

@export_enum("直段 东西", "直段 南北", "转角 北东", "转角 东南", "转角 南西", "转角 西北", "端头 接东", "端头 接南", "端头 接西", "端头 接北") var piece := 0:
	set(value):
		piece = value
		if is_node_ready():
			apply_piece()


func _ready() -> void:
	apply_piece()


func apply_piece() -> void:
	var ports: String = PORTS[piece]
	$SunShadow.frame = piece
	$Pier.disabled = ports.length() != 1
	$Pier.visible = not $Pier.disabled
	for shape in [$North, $East, $South, $West]:
		shape.disabled = not ports.contains(String(shape.name).left(1))
		# The footprint's shadow caster follows the active arms of this piece.
		shape.visible = not shape.disabled

	# Sorting each occupied depth against the player's feet keeps the return
	# wall behind a character on its near side and in front on its far side.
	var half_depth := 4 if ports.length() == 1 else 3
	var first := -10 if "N" in ports else -half_depth
	var last := 9 if "S" in ports else half_depth-1
	var count := last-first+1
	while $Slices.get_child_count() < count:
		var slice := Sprite2D.new()
		slice.texture = ART
		slice.hframes = PORTS.size()
		slice.vframes = 20
		slice.centered = false
		slice.offset = Vector2(-16,-20)
		$Slices.add_child(slice)
	for slice: Sprite2D in $Slices.get_children():
		var index := slice.get_index()
		slice.visible = index < count
		if slice.visible:
			var depth := first+index
			slice.position.y = depth
			slice.frame_coords = Vector2i(piece, depth+10)
