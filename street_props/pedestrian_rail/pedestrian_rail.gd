@tool
extends StaticBody2D

# Each letter points to a neighbouring post. Spacing is 28px east/west, 16px north/south.
const PORTS: Array[String] = ["EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N"]
const RAIL := preload("res://street_props/pedestrian_rail/rail.png")

@export_enum("直段 东西", "直段 南北", "转角 北东", "转角 东南", "转角 南西", "转角 西北", "端柱 接东", "端柱 接南", "端柱 接西", "端柱 接北") var piece := 0:
	set(value):
		piece = value
		if is_node_ready():
			_update_piece()


func _ready() -> void:
	_update_piece()


func _update_piece() -> void:
	var ports := PORTS[piece]
	$SunShadow.frame = piece
	var first := -8 if ports.contains("N") else 0
	var last := 7 if ports.contains("S") else 0
	var count := last - first + 1
	# A horizontal run needs just one sprite. Receding rails sort each row
	# against the character's feet, with the near-side post hiding its joints.
	while $Slices.get_child_count() < count:
		var slice := Sprite2D.new()
		slice.texture = RAIL
		slice.hframes = PORTS.size()
		slice.vframes = 16
		slice.centered = false
		slice.offset = Vector2(-16, -21)
		$Slices.add_child(slice)
	for slice: Sprite2D in $Slices.get_children():
		var index := slice.get_index()
		slice.visible = index < count
		if slice.visible:
			var depth := first + index
			slice.position.y = depth
			slice.frame_coords = Vector2i(piece, depth + 8)
	for contact: CollisionShape2D in [$West, $East, $North, $South]:
		contact.disabled = not ports.contains(String(contact.name).left(1))
		contact.visible = not contact.disabled
