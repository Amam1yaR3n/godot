extends "res://buildings/city_bank/interior/bank_interior.gd"

const Funds := preload("res://buildings/city_bank/bank_funds.gd")
const BUNDLE_VALUE := Funds.BUNDLE_VALUE
const BUNDLES_PER_RACK := Funds.BUNDLES_PER_RACK
var vault_open := false
var vault_progress := 0.0
@export var rack_paths: Array[NodePath] = [^"Room/WestRack", ^"Room/EastRack"]
var racks: Array[Sprite2D] = []


func _ready() -> void:
	for path in rack_paths:
		racks.append(get_node(path))
	super()
	for rack in racks:
		_refresh_rack(rack)


func _update_entrances(delta: float) -> void:
	var offset := visitor.position - exit_point
	var near_entry := absf(offset.x) < 53 and absf(offset.y) < 58
	near_entry = near_entry or _customer_at_entry() or (delivery_vault.service and delivery_vault.service.bank == self and delivery_vault.service.crew_at_lobby_door)
	if is_instance_valid(customer) and customer.visible:
		near_entry = near_entry or customer.position.distance_to(exit_point) < 54
	_entry_progress.x = move_toward(_entry_progress.x, float(near_entry), delta * 4.0)
	$Room/EntryLeaves.frame = roundi(smoothstep(0, 1, _entry_progress.x) * 6)


func _customer_at_entry() -> bool:
	return false


func _physics_process(delta: float) -> void:
	super(delta)
	if delivery_vault.operating():
		return
	var next := move_toward(vault_progress, float(vault_open), delta * 1.8)
	if next != vault_progress:
		vault_progress = next
		$Room/VaultLeaf.frame = roundi(smoothstep(0, 1, next) * 8)
		$Room/Solids/VaultDoor.set_deferred("disabled", next >= 1.0)


func _at_vault() -> bool:
	var offset: Vector2 = visitor.position - ($Room/VaultLeaf.position - Vector2(0, 3))
	return not proof_job and not delivery_vault.operating() and absf(offset.x) < 29 and absf(offset.y) >= 15 and absf(offset.y) <= 38


func _delivered_cash(rack: Sprite2D) -> int:
	if rack == racks.back() and delivery_vault.service:
		return delivery_vault.service.branch_cash.get(delivery_vault.address,0)
	return 0


func _rack_in_reach() -> Sprite2D:
	if proof_job:
		return null
	for rack in racks:
		var gap := visitor.position - rack.position
		if absf(gap.x) <= 28 and gap.y >= -2 and gap.y <= 26 and (visit.rack_bundles.get(rack.name, BUNDLES_PER_RACK) > 0 or _delivered_cash(rack) > 0):
			return rack
	return null


func _refresh_rack(rack: Sprite2D) -> void:
	var count: int = visit.rack_bundles.get(rack.name, BUNDLES_PER_RACK) + ceili(_delivered_cash(rack)/float(BUNDLE_VALUE))
	for i in BUNDLES_PER_RACK:
		rack.get_node("Notes%d" % i).visible = i < count


func _context_label() -> String:
	if not held_item:
		if _at_vault():
			return "关闭金库" if vault_open else "开启金库"
		if _rack_in_reach():
			return "拿取钞捆"
	return super()


func _interact() -> bool:
	if not held_item:
		if _at_vault():
			vault_open = not vault_open
			return true
		var rack := _rack_in_reach()
		if rack and visitor.inventory:
			var amount := mini(_delivered_cash(rack), BUNDLE_VALUE)
			if amount > 0:
				delivery_vault.service.branch_cash[delivery_vault.address] -= amount
			else:
				visit.rack_bundles[rack.name] = visit.rack_bundles.get(rack.name, BUNDLES_PER_RACK) - 1
				amount = BUNDLE_VALUE
			var before: int = visitor.inventory.wallet.balance
			visitor.inventory.wallet.collect(amount)
			if visitor.inventory.wallet.balance > before and delivery_vault.service:
				delivery_vault.service.collected_vault_cash(self)
			_refresh_rack(rack)
			robbery.begin_incident()
			return true
	return super()
