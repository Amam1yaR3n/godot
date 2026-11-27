@tool
extends StaticBody2D

signal attachments_changed

enum Facing { FRONT, BACK, LEFT, RIGHT, STREET_ANGLE }

@export var facing: Facing = Facing.FRONT:
	set(value):
		facing = value
		if is_node_ready():
			_apply_pose()
@export var transformer := false:
	set(value):
		transformer = value
		if is_node_ready():
			_apply_pose()

## Three insulator necks per facing, projected by the same source that draws the pole.
@export_storage var attachment_points := PackedVector2Array()

func _ready() -> void:
	set_notify_transform(true)
	_apply_pose()

func _apply_pose() -> void:
	var frame := int(facing) + (5 if transformer else 0)
	$Art.frame = frame
	$SunShadow.frame = frame
	attachments_changed.emit()

func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED and is_node_ready():
		attachments_changed.emit()

func wire_anchor(strand: int) -> Vector2:
	return to_global(attachment_points[3 * int(facing) + strand])
