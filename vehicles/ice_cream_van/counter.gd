@tool
extends "res://vehicles/hatchback/drivable_hatchback.gd"

const COUNTER := preload("res://vehicles/ice_cream_van/counter_open.png")
const COUNTER_SHADOW := preload("res://vehicles/ice_cream_van/counter_shadow.png")
const ROAD := preload("res://vehicles/ice_cream_van/rolling.png")
const ROAD_SHADOW := preload("res://vehicles/ice_cream_van/shadow.png")

func _ready() -> void:
	super()
	show_driver(false)

func show_driver(occupied: bool) -> void:
	super(occupied)
	sprite.hframes = 12 if occupied else 1
	sprite.texture = ROAD if occupied else COUNTER
	sprite.frame_coords = Vector2i(0, heading)
	$Sprite/SunShadow.directional_sheet = ROAD_SHADOW if occupied else COUNTER_SHADOW
	$Sprite/SunShadow.update_heading(heading)
