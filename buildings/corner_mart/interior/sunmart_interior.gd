extends CanvasLayer

signal exited

const REGISTER_REACH := 28.0

const PlayerRig := preload("res://characters/polo_man/player.gd")
const INDOOR_SHADOW := preload("res://shadows/indoor_person.png")
const WalkCamera := preload("res://world/follow_camera.gd")
const Direction := preload("res://characters/melee_range.gd")
const TouchControls := preload("res://ui/touch/touch_controls.gd")

const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const PlayerVitals := preload("res://characters/polo_man/vitals.gd")
const ActionPoses := preload("res://characters/polo_man/action_poses.gd")

## Positions directly below each ceiling lamp, in room pixels.
@export var ceiling_lamps: PackedVector2Array
@export var lamp_spread := Vector2(90, 62)
@export var lamp_color := Color(1.0, 0.93, 0.78)
@export var exit_point := Vector2(200, 248)
@export var customer_spot := Vector2(175, 171)
@export var exit_outward := Vector2.DOWN

var _register_footprint: Rect2
var held_item: WorldItem
var _dropped_items: Array[WorldItem] = []
var customer: CharacterRig
var _customer_seconds := 0.0
var _street_layer: int
var _street_mask: int
var _street_z: int

const DoorWarning := preload("res://buildings/jewelry/door_warning.gd")
var warning: DoorWarning

var vitals := PlayerVitals.new()
var touch: TouchControls
var walk_speed := 96.0
var run_multiplier := 1.75
@onready var bubbles := preload("res://ui/npc_bubbles/npc_bubbles.gd").new()
@onready var visitor: PlayerRig = $Room/Player
@onready var outfit: ActionPoses = $Room/Player/ActionPoses


func _ready() -> void:
	vitals.armor.equipped_changed.connect(outfit.wear_armor)
	if vitals.armor.equipped >= 0:
		outfit.wear_armor(vitals.armor.MODELS[vitals.armor.equipped].id)
	bubbles.listener = visitor
	bubbles.clerk = get_node_or_null("Room/Clerk")
	$Room.add_child(bubbles)
	get_viewport().size_changed.connect(_frame_room)
	_frame_room()
	if touch:
		touch.action_pressed.connect(_touch_action)
	_add_indoor_shadow(visitor)
	if bubbles.clerk:
		_add_indoor_shadow(bubbles.clerk)


func _add_indoor_shadow(actor: CharacterRig) -> void:
	actor.get_node("SunShadow").hide()
	actor.get_node("BodyOccluder").hide()
	var shadow := Sprite2D.new()
	shadow.name = &"IndoorShadow"
	shadow.texture = INDOOR_SHADOW
	shadow.scale = Vector2(2, 2)
	shadow.z_index = -1
	actor.add_child(shadow)
	_place_shadow(actor, shadow)


func shadow_slope(feet: Vector2) -> Vector2:
	# Adjacent lamps share the shadow. Crossing their midpoint is continuous.
	var slope := Vector2.ZERO
	var total := 0.0
	for lamp in ceiling_lamps:
		var away := feet - lamp
		var weight := exp(-2.4 * (away / lamp_spread).length_squared())
		slope += away * weight
		total += weight
	if total <= 0.000001:
		return Vector2.ZERO
	return (slope / total / 185.0).limit_length(0.21)


func _place_shadow(actor: CharacterRig, shadow: Sprite2D) -> void:
	shadow.position = (shadow_slope(actor.position) * 24.0 / actor.scale).round()


# Project the machine's width onto the floor between its visible base and the
# cabinet's sorting foot. Opening the drawer leaves that footprint in place.
func _set_register_footprint(machine: Sprite2D) -> void:
	var room: Node2D = $Room
	var cabinet: Node2D = machine
	while cabinet.get_parent() != room:
		cabinet = cabinet.get_parent()
	var bounds := machine.get_rect()
	var left := room.to_local(machine.to_global(Vector2(bounds.position.x, bounds.end.y)))
	var right := room.to_local(machine.to_global(bounds.end))
	_register_footprint = Rect2(left, Vector2.ZERO).expand(right)
	_register_footprint = _register_footprint.expand(Vector2(right.x, cabinet.position.y))


func _register_distance_squared() -> float:
	var closest := visitor.position.clamp(_register_footprint.position, _register_footprint.end)
	return visitor.position.distance_squared_to(closest)


func _nearest_dropped_item() -> WorldItem:
	var nearest: WorldItem
	var best := INF
	for item in _dropped_items:
		var distance := visitor.global_position.distance_squared_to(item.global_position)
		if distance < best and item.reachable(visitor):
			nearest = item
			best = distance
	return nearest


func _discard_item() -> void:
	if not held_item:
		return
	if held_item.get_parent() != $Room:
		held_item.reparent($Room, false)
	held_item.finish_use(visitor, false)
	_dropped_items.append(held_item)
	held_item = null
	update_item_controls()


func _context_label() -> String:
	if not held_item:
		var item := _nearest_dropped_item()
		return "拿起" + item.item_name if item else ""
	if not held_item.shows_clock and not held_item.consuming:
		return held_item.use_label
	return ""


func _interact() -> bool:
	if not held_item:
		var item := _nearest_dropped_item()
		if not item:
			return false
		_dropped_items.erase(item)
		held_item = item
		item.take_in_hand(visitor)
		update_item_controls()
		return true
	if held_item.shows_clock:
		return false
	held_item.consuming = true
	return true


func _touch_action(action: StringName) -> void:
	if action == &"discard_item":
		_discard_item()
	elif action == &"interact_vehicle":
		_interact()


func _unhandled_input(event: InputEvent) -> void:
	if held_item and event.is_action_pressed("discard_item"):
		_discard_item()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("interact_vehicle") and _interact():
		get_viewport().set_input_as_handled()


func update_item_controls() -> void:
	if touch:
		touch.set_holding_item(held_item != null)
		touch.set_state(false, _context_label(), "", -1.0, null, "", not vitals.exhausted)


func _frame_room() -> void:
	var zoom := WalkCamera.WALK_ZOOM
	var origin := (get_viewport().get_visible_rect().size - Vector2(400, 259) * zoom) * 0.5
	transform = Transform2D(0, Vector2.ONE * zoom, 0, origin.round())


func receive_customer(actor: CharacterRig, seconds: float) -> void:
	customer = actor
	_customer_seconds = seconds
	_street_layer = actor.collision_layer
	_street_mask = actor.collision_mask
	_street_z = actor.z_index
	actor.position = customer_spot
	actor.facing = CharacterRig.Facing.BACK
	actor.advance_walk(0.0)
	actor.collision_layer = visitor.collision_mask
	actor.collision_mask = visitor.collision_mask
	actor.z_index = visitor.z_index
	actor.get_node("Combat").process_mode = Node.PROCESS_MODE_DISABLED
	_add_indoor_shadow(actor)
	$Room.add_child(actor)


func release_customer() -> float:
	$Room.remove_child(customer)
	customer.get_node("IndoorShadow").free()
	customer.collision_layer = _street_layer
	customer.collision_mask = _street_mask
	customer.z_index = _street_z
	customer.get_node("Combat").process_mode = Node.PROCESS_MODE_INHERIT
	customer.get_node("SunShadow").show()
	customer.get_node("BodyOccluder").show()
	customer.show()
	customer = null
	return maxf(0.0, _customer_seconds)


func _advance_customer(delta: float) -> void:
	if not customer or not customer.visible:
		return
	_customer_seconds -= delta
	if _customer_seconds > 0.0:
		return
	var start := customer.position
	var step := (exit_point - start).limit_length(26.0 * delta)
	customer.move_and_collide(step)
	var moved := customer.position - start
	customer.advance_walk(moved.length())
	if not moved.is_zero_approx():
		customer.facing = Direction.walking_facing(moved, customer.facing)
		_place_shadow(customer, customer.get_node("IndoorShadow"))
	if customer.position.distance_squared_to(exit_point) < 1.0:
		customer.hide()
		customer.collision_layer = 0


func _physics_process(delta: float) -> void:
	_advance_customer(delta)
	var direction := Vector2.ZERO
	var running := false
	if touch and touch.move_finger >= 0:
		direction = touch.movement
		running = touch.sprint_requested
	elif get_window().has_focus():
		direction = Input.get_vector("move_left", "move_right", "move_up", "move_down")
		running = Input.is_action_pressed("sprint")
	running = running and not vitals.exhausted
	var previous := visitor.position
	visitor.velocity = direction * walk_speed * (run_multiplier if running else 1.0)
	visitor.move_and_slide()
	if not direction.is_zero_approx():
		var facing := Direction.facing(direction)
		if facing != visitor.facing:
			visitor.facing = facing
	var distance := visitor.position.distance_to(previous)
	visitor.advance_walk(distance, running)
	if distance > 0.0:
		_place_shadow(visitor, visitor.get_node("IndoorShadow"))
	vitals.advance(delta, running and not direction.is_zero_approx() and distance > 0.001)
	outfit.update_breathing_pose(vitals)
	if held_item and held_item.advance_hold(visitor, delta):
		held_item.finish_use(visitor, true, vitals)
		held_item = null
	update_item_controls()
	if (visitor.position - exit_point).dot(exit_outward) >= 0 and direction.dot(exit_outward) > 0 and exited.has_connections():
		set_physics_process(false)
		exited.emit()
