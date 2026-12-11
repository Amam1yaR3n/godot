extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

const CounterRobbery := preload("res://buildings/food_counter/counter_robbery.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const Till := preload("res://buildings/food_counter/till_state.gd")

@export var register_area: Rect2
@export var cash_tier := Till.Tier.STANDARD
@export var browse_label := "点单"

var robbery := CounterRobbery.new()
var till: Till
var wallet: Wallet


func _ready() -> void:
	if not till:
		till = Till.new(cash_tier)
	super()
	robbery.setup(self, till)
	_set_register_footprint(robbery.register)


func trading() -> bool:
	return false


func _at_counter_cash() -> bool:
	var handover := robbery.handover
	if handover.piles.is_empty():
		return false
	var surface := handover.desk.to_global(handover.origin)
	var front := handover.desk.to_global(Vector2(handover.origin.x, 0))
	var nearest := Geometry2D.get_closest_point_to_segment(visitor.global_position, surface, front)
	return visitor.global_position.distance_squared_to(nearest) <= REGISTER_REACH * REGISTER_REACH


func _at_drawer() -> bool:
	return register_area.has_point(visitor.position) or _register_distance_squared() <= REGISTER_REACH * REGISTER_REACH


func _at_register() -> bool:
	return _at_drawer() or _at_counter_cash()


func _touch_action(action: StringName) -> void:
	if not robbery.action(action):
		super(action)


func _unhandled_input(event: InputEvent) -> void:
	if trading():
		return
	if robbery.handle_weapon_input(event):
		get_viewport().set_input_as_handled()
		return
	super(event)


func update_item_controls() -> void:
	if touch and robbery.game:
		touch.set_holding_item(held_item != null)
		touch.set_state(not held_item and not trading(), _context_label(), "", -1.0, robbery.game._equipped, robbery.game.ammo_label.text, not vitals.exhausted, false, "", robbery.can_reload())
	else:
		super()
