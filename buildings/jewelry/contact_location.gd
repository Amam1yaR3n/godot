extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

signal conversation_started

const NPCCombat := preload("res://characters/npc_combat.gd")
const ContactSheet := preload("res://buildings/jewelry/contact.gd")
const StolenGoods := preload("res://buildings/jewelry/stolen_goods.gd")
const OPEN_SOUND := preload("res://buildings/doors/wood_door_open.wav")
const CLOSE_SOUND := preload("res://buildings/doors/wood_door_close.wav")
@export var specialty: ContactSheet.Specialty
## World-space hinge-to-latch offsets shared with the native drawing script.
@export var booth_bounds: Rect2
@export var counter_reach: Rect2
@export var latch_poses: PackedVector2Array

var registry: ContactSheet.Registry
var ledger: StolenGoods
var wallet: Node
var wanted: Node
var _customer_was_targetable := false
var _sale: ContactSheet
var _open := false
var _travel := 0.0
@onready var leaf: Sprite2D = $Room/ServiceDoor
@onready var barrier: CollisionPolygon2D = $Room/Solids/DoorLeaf
@onready var contact: CharacterRig = $Room/Contact
@onready var contact_name: String = contact.get_meta(&"display_name")
@onready var hint: Label = $Hints/Action


func _ready() -> void:
	super()
	bubbles.set_physics_process(false)
	for actor: CharacterRig in [bubbles.clerk, contact]:
		if not actor:
			continue
		var combat: NPCCombat = actor.get_node("Combat")
		combat.process_mode = Node.PROCESS_MODE_DISABLED
		combat.remove_from_group(&"npc_combat")
	_add_indoor_shadow(contact)
	_update_cutaway()


func receive_customer(actor: CharacterRig, seconds: float) -> void:
	super(actor, seconds)
	var combat: NPCCombat = actor.get_node("Combat")
	_customer_was_targetable = combat.is_in_group(&"npc_combat")
	if _customer_was_targetable:
		combat.remove_from_group(&"npc_combat")


func release_customer() -> float:
	if _customer_was_targetable:
		customer.get_node("Combat").add_to_group(&"npc_combat")
		_customer_was_targetable = false
	return super()


func _inside() -> bool:
	return booth_bounds.has_point(visitor.position)


func _near_door() -> bool:
	var relative := visitor.position - leaf.position
	var nearest := Geometry2D.get_closest_point_to_segment(relative, Vector2.ZERO, latch_poses[0])
	return relative.distance_squared_to(nearest) <= 18.0 ** 2


func _at_contact() -> bool:
	return _inside() and counter_reach.has_point(visitor.position)


func _context_label() -> String:
	if _near_door():
		return "关门" if _open else "开门"
	if _at_contact() and not held_item:
		return "与%s交谈" % contact_name
	return super()


func _interact() -> bool:
	if _near_door():
		_open = not _open
		$Swing.stream = OPEN_SOUND if _open else CLOSE_SOUND
		$Swing.play()
		return true
	if not held_item and _at_contact() and ledger and registry:
		if not is_instance_valid(_sale):
			_sale = ContactSheet.new()
			_sale.specialty = specialty
			_sale.registry = registry
			_sale.portrait = contact.front_texture
			_sale.contact_name = contact_name
			_sale.ledger = ledger
			_sale.wallet = wallet
			_sale.wanted = wanted
			visitor.velocity = Vector2.ZERO
			visitor.advance_walk(0)
			visitor.facing = CharacterRig.Facing.BACK
			hint.hide()
			if touch:
				var visible_before := touch.visible
				touch._reset()
				touch.hide()
				touch.set_process_input(false)
				_sale.tree_exiting.connect(func():
					touch.visible = visible_before
					touch.set_process_input(true))
			add_child(_sale)
			conversation_started.emit()
		return true
	return super()


func _advance_door(delta: float) -> void:
	var target := 1.0 if _open else 0.0
	if _travel == target:
		return
	var next := move_toward(_travel, target, delta / 0.35)
	var pose := roundi(next * (latch_poses.size() - 1))
	if pose != leaf.frame:
		var tip: Vector2 = latch_poses[pose]
		var across := tip.orthogonal().normalized() * 1.5
		for actor: CharacterRig in [visitor, customer]:
			if not is_instance_valid(actor):
				continue
			var offset := actor.position - leaf.position
			if offset.distance_to(Geometry2D.get_closest_point_to_segment(offset, Vector2.ZERO, tip)) < 7:
				return
		barrier.polygon = PackedVector2Array([across, tip + across, tip - across, -across])
		leaf.frame = pose
	_travel = next


func _update_cutaway() -> void:
	var inside := _inside()
	$Room/Ceiling.visible = not inside
	contact.visible = inside
	$Room/HandoffTable.visible = inside


func _physics_process(delta: float) -> void:
	_advance_door(delta)
	super(delta)
	if contact.visible != _inside():
		_update_cutaway()
	var label := _context_label()
	hint.visible = not label.is_empty() and (not touch or not touch.visible)
	if hint.visible:
		hint.text = "E " + label
