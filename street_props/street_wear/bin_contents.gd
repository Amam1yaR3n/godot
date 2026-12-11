extends Sprite2D
## Choose a repeatable resting state once, before the prop can be pushed.
@export var variants: Array[Texture2D]
@export var filled_offset := Vector2.ZERO

func _ready() -> void:
	var address := Vector2i(global_position.round())
	var slot := posmod(hash(address), variants.size() + 2)
	if slot < variants.size():
		texture = variants[slot]
		offset += filled_offset
