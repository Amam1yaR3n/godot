extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

signal equip_requested(gun: Texture2D)

const Dialogue := preload("res://buildings/ridge_arms/workbench/shop_dialogue.gd")
const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Menu := preload("res://buildings/ridge_arms/workbench/catalogue.gd")
@export var counter_area := Rect2(126, 133, 111, 28)
@export var shelf_area := Rect2(277, 106, 63, 24)
var arsenal: Arsenal
var previous_touch := false
@onready var menu: Menu = $CounterHUD/Catalogue
@onready var dialogue: Dialogue = $CounterHUD/Dialogue
@onready var shade: ColorRect = $CounterHUD/Shade
@onready var hint: Label = $CounterHUD/Hint


func _ready() -> void:
	super()
	dialogue.armor = vitals.armor
	dialogue.workbench_requested.connect(_open_workbench)
	dialogue.equip_requested.connect(equip_requested.emit)
	dialogue.dismissed.connect(_close)
	menu.dismissed.connect(_return_to_counter)


func _context_label() -> String:
	if arsenal and not held_item:
		if counter_area.has_point(visitor.position):
			return "与店员交谈"
		if shelf_area.has_point(visitor.position):
			return "购买弹药"
	return super()


func _interact() -> bool:
	if dialogue.visible or menu.visible:
		return true
	var at_shelf := shelf_area.has_point(visitor.position)
	if not arsenal or held_item or not (at_shelf or counter_area.has_point(visitor.position)):
		return super()
	visitor.velocity = Vector2.ZERO
	visitor.advance_walk(0)
	visitor.facing = CharacterRig.Facing.BACK
	hint.hide()
	bubbles.hide()
	bubbles.set_physics_process(false)
	if touch:
		previous_touch = touch.visible
		touch._reset()
		touch.set_process_input(false)
		touch.hide()
	shade.color.a = 0.22
	shade.show()
	dialogue.open(arsenal, at_shelf)
	return true


func _physics_process(delta: float) -> void:
	if dialogue.visible or menu.visible:
		return
	super(delta)
	var caption := _context_label()
	hint.visible = not caption.is_empty() and (not touch or not touch.visible)
	if hint.visible:
		hint.text = "E " + caption


func _open_workbench() -> void:
	dialogue.hide()
	shade.color.a = 0.91
	menu.open(arsenal)


func _return_to_counter() -> void:
	menu.hide()
	shade.color.a = 0.22
	dialogue.open(arsenal)
	dialogue.choices[1].grab_focus()


func _close() -> void:
	dialogue.hide()
	shade.hide()
	bubbles.set_physics_process(true)
	if touch:
		touch.visible = previous_touch
		touch.set_process_input(true)
	update_item_controls()
