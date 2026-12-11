@tool
extends Sprite2D

# Numbered placements keep the same stock when the scenery chunk is reloaded.
func _ready() -> void:
	var placement := get_parent().get_parent()
	frame = maxi(0, String(placement.name).to_int() - 1) % hframes
