extends "res://buildings/corner_mart/interior/sunmart_interior.gd"

const ROOM_SIZE := Vector2(1088, 512)
const Security := preload("res://buildings/city_bank/interior/bank_security.gd")
@export_range(3, 4) var robbery_stars := 3
@export var side_wall_alarm := false
@export var camera_path := NodePath("Room/VaultWest297/Camera")
@export var alarm_path := NodePath("Room/VaultEast530/Alarm")
@export var single_entrance: StringName
@export var room_size := ROOM_SIZE
var proof_job := false
var safes := preload("res://buildings/city_bank/interior/bank_safes.gd").new()
var delivery_vault := preload("res://buildings/city_bank/interior/vault_delivery.gd").new()
var robbery := Security.new()
var visit := Security.Visit.new()
@export var register_area := Rect2(452, 290, 56, 30)

const Banking := preload("res://ui/banking/bank_service.gd")
var _atms: Array[Node] = []

const BASE_CASH_PER_TAP := 1000
const WEST := Vector2(432, 502)
const EAST := Vector2(624, 502)
var entrance_name: StringName = &"WestEntrance"
var exit_name: StringName = &"WestEntrance"
var _entry_progress := Vector2.ZERO


func _ready() -> void:
	if single_entrance.is_empty():
		exit_point = EAST if entrance_name == &"EastEntrance" else WEST
	else:
		entrance_name = single_entrance
	exit_name = entrance_name
	visitor.position = exit_point - Vector2(0, 35)
	super()
	_atms = $Room.find_children("*ATM*", "Sprite2D", false, false)
	robbery.setup(self, visit)
	safes.setup(self)
	if robbery.game:
		robbery.game.bank_delivery.enter_bank(self, robbery.game._shop_door.bank_address)
	_update_entrances(1.0)


# Reflected light fills the rooms; the strongest light comes from the upper left.
func shadow_slope(_feet: Vector2) -> Vector2:
	return Vector2(0.30, 0.22)


func _place_shadow(actor: CharacterRig, shadow: Sprite2D) -> void:
	# Keep the soft contact pool under the body while biasing it toward the cast.
	shadow.position = (shadow_slope(actor.position) * 8.0 / actor.scale).round()


func _frame_room() -> void:
	var zoom := WalkCamera.WALK_ZOOM
	var screen := get_viewport().get_visible_rect().size
	var half := screen / (2.0 * zoom)
	var bounds := Rect2(Vector2(-20, -72), room_size + Vector2(40, 92))
	var distance := (bounds.size * 0.5 - half).max(Vector2.ZERO)
	var center := visitor.position.clamp(bounds.get_center() - distance, bounds.get_center() + distance)
	transform = Transform2D(0, Vector2.ONE * zoom, 0, (screen * 0.5 - center * zoom).round())


func _update_entrances(delta: float) -> void:
	_entry_progress.x = _advance_entry($Room/WestLeaf, $Room/WestLeafShadow, WEST, _entry_progress.x, delta)
	_entry_progress.y = _advance_entry($Room/EastLeaf, $Room/EastLeafShadow, EAST, _entry_progress.y, delta)


func _advance_entry(leaf: Sprite2D, shadow: Sprite2D, threshold: Vector2, progress: float, delta: float) -> float:
	var distance := visitor.position - threshold
	var nearby := absf(distance.x) < 49 and absf(distance.y) < 52
	if threshold == WEST and delivery_vault.service and delivery_vault.service.bank == self:
		nearby = nearby or delivery_vault.service.crew_at_lobby_door
	var next := move_toward(progress, 1.0 if nearby else 0.0, 4.0 * delta)
	if next != progress:
		leaf.frame = roundi(smoothstep(0, 1, next) * 6.0)
		shadow.frame = leaf.frame
	return next


func _physics_process(delta: float) -> void:
	if single_entrance.is_empty():
		exit_name = &"WestEntrance" if absf(visitor.position.x - WEST.x) < absf(visitor.position.x - EAST.x) else &"EastEntrance"
		exit_point = WEST if exit_name == &"WestEntrance" else EAST
	super(delta)
	robbery.advance(delta)
	_update_entrances(delta)
	_frame_room()


func owns_report(place: Vector2) -> bool:
	if not robbery.game or not place.is_finite():
		return false
	if not single_entrance.is_empty():
		return place == robbery.game._shop_door.global_position
	var front: Node = robbery.game._shop_door.get_parent()
	return place == front.get_node("WestEntrance").global_position or place == front.get_node("EastEntrance").global_position


func receive_customer(actor: CharacterRig, seconds: float) -> void:
	super(actor, seconds)
	var person: Security.Combat = actor.get_node("Combat")
	robbery.fund_customer(person)
	person.process_mode = Node.PROCESS_MODE_INHERIT
	robbery.people.append(person)


func release_customer() -> float:
	robbery.people.erase(customer.get_node("Combat"))
	return super()


func _advance_customer(delta: float) -> void:
	if customer and not customer.get_node("Combat").busy():
		super(delta)


func _touch_action(key: StringName) -> void:
	if not robbery.action(key):
		super(key)


func _unhandled_input(event: InputEvent) -> void:
	if robbery.handle_weapon_input(event):
		get_viewport().set_input_as_handled()
	else:
		super(event)


func update_item_controls() -> void:
	if touch and robbery.game:
		touch.set_holding_item(held_item != null)
		touch.set_state(not held_item, _context_label(), "", -1.0, robbery.game._equipped,
				robbery.game.ammo_label.text, not vitals.exhausted, true, "", robbery.can_reload())
	else:
		super()


static func cash_per_tap(remaining: int, share_divisor: int = 8) -> int:
	# Each press takes a base bundle plus a share of the remaining cash.
	@warning_ignore("integer_division")
	return mini(remaining, BASE_CASH_PER_TAP + remaining / share_divisor)


func _bank_service() -> String:
	if held_item or not robbery.game:
		return ""
	if register_area.has_point(visitor.position) and not robbery.incident and not bubbles.clerk.get_node("Combat").fallen():
		return "与柜员交谈"
	for machine: Sprite2D in _atms:
		var offset := visitor.position - machine.position
		if absf(offset.x) <= 24 and offset.y >= 0 and offset.y <= 29:
			return "使用 ATM"
	return ""


func _at_counter_cash() -> bool:
	return not held_item and register_area.has_point(visitor.position) and not robbery.handover.piles.is_empty()


func _context_label() -> String:
	if _at_counter_cash():
		return "拿取钞捆"
	if not held_item and DroppedCashCase.nearby(visitor):
		return "拿一捆现金"
	if not held_item and (delivery_vault.nearby() >= 0 or safes.cash_in_reach()):
		return "连点搜刮"
	if not held_item and robbery.lamp_in_reach():
		return "破坏警报器"
	var service := _bank_service()
	return super() if service.is_empty() else service


func _interact() -> bool:
	if _at_counter_cash() and visitor.inventory:
		robbery.begin_incident()
		visitor.inventory.wallet.collect(robbery.handover.collect())
		return true
	if not held_item:
		var dropped := DroppedCashCase.nearby(visitor)
		if dropped and visitor.inventory:
			if not dropped.reported:
				robbery.begin_incident()
				dropped.reported = true
			visitor.inventory.wallet.collect(dropped.take_cash_batch())
			return true
		if delivery_vault.collect():
			return true
		var safe := safes.cash_in_reach()
		if safe:
			return safes.collect(safe)
	if not held_item and robbery.lamp_in_reach():
		robbery.disable_lamp()
		return true
	var service := _bank_service()
	if not service.is_empty():
		Banking.new().open(self, robbery.game.arsenal.wallet, service == "与柜员交谈", touch)
		return true
	return super()
