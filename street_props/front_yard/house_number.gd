@tool
extends StaticBody2D

@export_range(0, 99) var house_number: int = 24:
	set(value):
		house_number = clampi(value, 0, 99)
		if is_node_ready():
			_show_number()

func _ready() -> void:
	_show_number()

func _show_number() -> void:
	$Tens.visible = house_number >= 10
	$Tens.frame = floori(house_number / 10.0)
	$Ones.frame = house_number % 10
	$Ones.position.x = 1 if $Tens.visible else -1
