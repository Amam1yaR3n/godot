@tool
extends VehicleChassis

signal rear_breached
const SHIPMENT := 25000
const PICKUP_AMOUNT := 5000
const BREACH_RANGE := 38.0
const PICKUP_RANGE := 23.0

@onready var bundles: Sprite2D = $Sprite/CashBundles
var cargo_cash := 0
var rear_open := false
var robbery_reported := false

func _ready() -> void:
	super()
	add_to_group(&"cash_transports")

func _apply_heading() -> void:
	super()
	$RearDoor.position = Vector2(-63, 0).rotated(heading * SECTOR) * GROUND_PROJECTION
	if bundles:
		var center := Vector2(-55, 0).rotated(heading * SECTOR) * GROUND_PROJECTION + Vector2.UP * 16
		bundles.position = (center / sprite.scale).round()
		bundles.frame_coords.y = heading

func nearest_rear_point(at: Vector2) -> Vector2:
	var rear: Vector2 = $RearDoor.global_position
	var side := Vector2(0, 16).rotated(heading * SECTOR) * GROUND_PROJECTION
	return Geometry2D.get_closest_point_to_segment(at, rear - side, rear + side)

func rear_in_reach(at: Vector2) -> bool:
	if not stored_garage.is_empty():
		return false
	var local := (to_local(at) / GROUND_PROJECTION).rotated(-heading * SECTOR)
	return local.x <= -57 and at.distance_to(nearest_rear_point(at)) <= PICKUP_RANGE

func breach() -> void:
	if rear_open:
		return
	rear_open = true
	refresh_hold()
	rear_breached.emit()

func report_robbery(victims: Array = []) -> void:
	if not robbery_reported:
		robbery_reported = true
		get_tree().call_group(&"wanted_reports", &"report_cash_truck_robbery", global_position, victims)

func take_cash_batch() -> int:
	if not rear_open or cargo_cash <= 0:
		return 0
	var amount := mini(cargo_cash, PICKUP_AMOUNT)
	cargo_cash -= amount
	refresh_hold()
	return amount

func unload_case(capacity: int) -> int:
	var amount := mini(cargo_cash, capacity)
	cargo_cash -= amount
	if rear_open:
		refresh_hold()
	return amount

func refresh_hold() -> void:
	if not rear_open:
		return
	if sprite.texture.resource_path != "res://vehicles/cash_truck/rear_empty.png":
		sprite.texture = load("res://vehicles/cash_truck/rear_empty.png")
		var wheels := sprite.material.duplicate() as ShaderMaterial
		for key in ["wheel_map", "wheel_tiles"]:
			wheels.set_shader_parameter(key, load("res://vehicles/cash_truck/rear_empty_" + key + ".png"))
		sprite.material = wheels
	bundles.visible = cargo_cash > 0
	if bundles.visible:
		bundles.frame_coords = Vector2i(clampi(ceili(float(cargo_cash)/PICKUP_AMOUNT), 1, bundles.hframes)-1, heading)
