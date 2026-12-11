class_name DroppedCashCase
extends Sprite2D

const ART := preload("res://vehicles/cash_truck/cash_case.png")
const BUNDLE := 1000
const REACH := 24.0
var amount := 0
var reported := false


func _ready() -> void:
	texture = ART
	hframes = 3
	frame = 1
	scale = Vector2(0.5, 0.5)
	offset = Vector2(0, -8)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_to_group(&"dropped_cash_cases")


static func nearby(player: Node2D) -> DroppedCashCase:
	var nearest: DroppedCashCase
	var distance := REACH * REACH
	for item: DroppedCashCase in player.get_tree().get_nodes_in_group(&"dropped_cash_cases"):
		if item.amount <= 0 or item.get_canvas() != player.get_canvas():
			continue
		var gap := player.global_position.distance_squared_to(item.global_position)
		if gap <= distance:
			nearest = item
			distance = gap
	return nearest


func take_cash_batch() -> int:
	var paid := mini(BUNDLE, amount)
	amount -= paid
	if amount == 0:
		queue_free()
	return paid
