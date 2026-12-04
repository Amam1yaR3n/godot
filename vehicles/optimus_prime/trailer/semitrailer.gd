@tool
extends "res://vehicles/tow_trailer.gd"

const Towing = preload("res://vehicles/towing.gd")

@onready var body: Sprite2D = $Sprite
@onready var tractor := get_parent() as Towing
var last_offset := Vector2i.MAX
var last_heading := -1


func set_pose(axle: Vector2, angle: float, hitch: Vector2, painted_hitch: Vector2, travel: float) -> void:
	super(axle, angle, hitch, painted_hitch, travel)
	var to_hitch := -Vector2.from_angle(tractor.heading * SECTOR) * tractor.hitch_distance * DEPTH
	var to_axle := to_hitch - Vector2.from_angle(body.frame_coords.y * SECTOR) * tractor.drawbar_length * DEPTH
	# The physics axle follows a continuous arc. Pin the two eight-way drawings
	# at the painted fifth wheel, on their shared native pixel grid.
	var native_offset := Vector2i((to_axle / body.scale).round())
	var visual_offset := painted_hitch - to_hitch - axle + Vector2(native_offset) * body.scale
	body.position = visual_offset
	$Shadow.position = visual_offset
	var footprint: CollisionPolygon2D = $Footprint
	footprint.polygon = Transform2D(0, visual_offset) * footprint.polygon

	if native_offset != last_offset or tractor.heading != last_heading:
		last_offset = native_offset
		last_heading = tractor.heading
		var frame_delta := (tractor.sprite.get_rect().size - body.get_rect().size) * 0.5
		var material := body.material as ShaderMaterial
		material.set_shader_parameter("tractor_offset", native_offset + Vector2i(frame_delta))
		material.set_shader_parameter("tractor_heading", last_heading)
