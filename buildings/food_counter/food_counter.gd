extends "res://buildings/shop_fittings/retail_counter.gd"

const Product := preload("res://buildings/food_counter/food_product.gd")
const Menu := preload("res://buildings/cuban_bakery/interior/bakery_menu.gd")

@export var greetings: PackedStringArray

@onready var menu: Menu = $OrderHUD/BakeryOrder
@onready var hint: Label = $OrderHUD/Hint
var _restore_touch := false
var _declined := false


func _ready() -> void:
	super()
	var clerk := bubbles.clerk
	menu.configure(clerk.get_meta(&"display_name", "药师" if browse_label == "购药" else "店员"), clerk.front_texture)
	for sprite in $Room.find_children("*", "Sprite2D", true, false):
		if sprite is Product:
			menu.stock.append(sprite)
	menu.ordered.connect(_buy)
	menu.dismissed.connect(_close_menu)


func trading() -> bool:
	return menu.visible


func _physics_process(delta: float) -> void:
	if menu.visible:
		vitals.advance(delta, false)
		return
	super(delta)
	robbery.advance(delta)
	var label := _context_label()
	hint.visible = not label.is_empty() and (not touch or not touch.visible)
	if hint.visible:
		hint.text = "E " + label


func _context_label() -> String:
	if _hands_allow_order() and _at_register():
		return robbery.interaction_label()
	return super()


func _interact() -> bool:
	if not _hands_allow_order() or not _at_register():
		return super()
	if till.robbed:
		return robbery.interact()
	return _open_menu()


func _open_menu() -> bool:
	if till.robbed or menu.visible or not _hands_allow_order() or not _at_register():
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
	menu.open(greetings, wallet)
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
		menu.speak("钱不够，再看看别的？")
		return
	var serving_scene: PackedScene = load(sample.scene_file_path)
	held_item = serving_scene.instantiate() as Product
	$Room.add_child(held_item)
	visitor.facing = CharacterRig.Facing.LEFT
	held_item.take_in_hand(visitor)
	_declined = false
	bubbles.thank_customer()
	_close_menu()


func _hands_allow_order() -> bool:
	return held_item == null
