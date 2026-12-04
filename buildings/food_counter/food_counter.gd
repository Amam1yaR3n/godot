extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

const Product := preload("res://buildings/food_counter/food_product.gd")
const Menu := preload("res://buildings/cuban_bakery/interior/bakery_menu.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const Till := preload("res://buildings/food_counter/till_state.gd")
const LOOT_REACH := 28.0

@export var register_area: Rect2
@export var cash_tier := Till.Tier.STANDARD
@export var browse_label := "点单"
@export var greetings: PackedStringArray

@onready var menu: Menu = $OrderHUD/BakeryOrder
@onready var hint: Label = $OrderHUD/Hint
const CounterRobbery := preload("res://buildings/food_counter/counter_robbery.gd")
var robbery := CounterRobbery.new()
var till: Till
var wallet: Wallet
var _restore_touch := false
var _declined := false


func _ready() -> void:
	if not till:
		till = Till.new(cash_tier)
	super()
	for sprite in $Room.find_children("*", "Sprite2D", true, false):
		if sprite is Product:
			menu.stock.append(sprite)
	menu.ordered.connect(_buy)
	menu.dismissed.connect(_close_menu)
	robbery.setup(self, till)


func _at_register() -> bool:
	return register_area.has_point(visitor.position)


func _in_register_interaction_range() -> bool:
	if _at_register():
		return true
	if not till.robbed:
		return false
	var machine := ($Room as Node2D).to_local(robbery.register.global_position)
	return visitor.position.distance_squared_to(machine) <= LOOT_REACH * LOOT_REACH


func _physics_process(delta: float) -> void:
	if menu.visible:
		return
	super(delta)
	robbery.advance(delta)
	var label := _context_label()
	hint.visible = not label.is_empty() and (not touch or not touch.visible)
	if hint.visible:
		hint.text = "E " + label


func _context_label() -> String:
	if not held_item and _in_register_interaction_range():
		return robbery.interaction_label()
	return super()


func _interact() -> bool:
	if held_item or not _in_register_interaction_range():
		return super()
	if till.robbed:
		return robbery.interact()
	return _open_menu()


func _open_menu() -> bool:
	if till.robbed or menu.visible or held_item or not _at_register():
		return false
	robbery.aim_cursor(false)
	visitor.velocity = Vector2.ZERO
	visitor.advance_walk(0)
	visitor.facing = CharacterRig.Facing.BACK
	hint.hide()
	if touch:
		_restore_touch = touch.visible
		touch._reset()
		touch.set_process_input(false)
		touch.hide()
	menu.open(greetings)
	return true


func _close_menu() -> void:
	menu.hide()
	if _declined:
		bubbles.decline_sale()
		_declined = false
	if touch:
		touch.visible = _restore_touch
		touch.set_process_input(true)
	update_item_controls()


func _buy(sample: Product) -> void:
	if not menu.visible or held_item or not wallet or not menu.stock.has(sample):
		return
	if not wallet.spend(sample.price):
		_declined = true
		menu.line.text = "钱不够，再看看别的？"
		return
	var serving_scene: PackedScene = load(sample.scene_file_path)
	held_item = serving_scene.instantiate() as Product
	$Room.add_child(held_item)
	visitor.facing = CharacterRig.Facing.LEFT
	held_item.take_in_hand(visitor)
	_declined = false
	bubbles.thank_customer()
	_close_menu()


func _touch_action(action: StringName) -> void:
	if not robbery.action(action):
		super(action)


func _unhandled_input(event: InputEvent) -> void:
	if menu.visible:
		return
	if robbery.handle_weapon_input(event):
		get_viewport().set_input_as_handled()
		return
	super(event)


func update_item_controls() -> void:
	if touch and robbery.game:
		touch.set_holding_item(held_item != null)
		touch.set_state(not held_item and not menu.visible, _context_label(), "", -1.0, robbery.game._equipped, robbery.game.ammo_label.text, not vitals.exhausted)
	else:
		super()
