extends RefCounted

const SWING := preload("res://buildings/city_bank/interior/vault_swing.png")
const STOCK := preload("res://buildings/city_bank/interior/vault_cash.png")
const STOCK_X := [338,410,558,484]
const NOTES := preload("res://buildings/city_bank/interior/vault_cash_bundle.png")
var bundle: Sprite2D
var room
var address := Vector2.INF
var service
var piles: Array[Sprite2D] = []

func setup(bank, delivery, door_address: Vector2) -> void:
	room = bank
	service = delivery
	address = door_address
	if room.single_entrance.is_empty():
		_setup_city(bank)
	bundle = Sprite2D.new()
	bundle.texture = NOTES
	bundle.z_index = 2
	bundle.hide()
	bank.get_node("Room").add_child(bundle)
	refresh()

func _setup_city(bank) -> void:
	var door := bank.get_node("Room/LockedVaultDoor") as Sprite2D
	var closed_height := door.texture.get_height()
	door.texture = SWING
	door.hframes = 9
	door.offset.y -= SWING.get_height() - closed_height
	for x: int in STOCK_X:
		var pile := Sprite2D.new()
		pile.texture = STOCK
		pile.hframes = 6
		pile.centered = false
		pile.offset = Vector2(-29,-44)
		pile.position = Vector2(x,34)
		bank.get_node("Room").add_child(pile)
		piles.append(pile)

func transfer(case_art: Sprite2D, fraction: float) -> void:
	bundle.visible = is_instance_valid(case_art) and case_art.is_inside_tree() and fraction >= 0 and fraction < 1
	if bundle.visible:
		var start := case_art.to_global(Vector2(0,13))
		var destination: Vector2
		if piles.is_empty():
			destination = room.racks.back().position + Vector2(0,-22)
		else:
			destination = piles[3].position + Vector2(-12,-11 - piles[3].frame * 3)
		bundle.position = start.lerp(destination,fraction)
		bundle.position.y -= sin(fraction*PI)*6

func operating() -> bool:
	return service and service.bank == room and service.phase in [service.Phase.UNLOCK, service.Phase.ENTER_VAULT,
			service.Phase.DEPOSIT, service.Phase.EXIT_VAULT, service.Phase.LOCK, service.Phase.INTERRUPTED]

func refresh() -> void:
	if piles.is_empty():
		room._refresh_rack(room.racks.back())
		if operating():
			room.vault_progress = service.open_fraction
			room.vault_open = service.open_fraction > 0
			room.get_node("Room/VaultLeaf").frame = roundi(service.open_fraction*8)
			room.get_node("Room/Solids/VaultDoor").set_deferred("disabled", service.open_fraction == 1)
		return
	for i in piles.size():
		var amount: int = service.stock[i]
		piles[i].frame = clampi(ceili(amount / 5000.0),0,5)
	var fraction: float = service.open_fraction if service.bank == room else 0.0
	var frame := roundi(fraction * 8)
	room.get_node("Room/LockedVaultDoor").frame = frame
	var solid := room.get_node("Room/Solids/LockedVaultDoor") as CollisionPolygon2D
	var passable := fraction == 1.0
	if solid.disabled != passable:
		solid.set_deferred("disabled", passable)

func nearby() -> int:
	for i in piles.size():
		if service.stock[i] > 0 and room.visitor.position.distance_to(piles[i].position) < 30:
			return i
	return -1

func collect() -> bool:
	var i := nearby()
	if i < 0 or not room.visitor.inventory:
		return false
	var amount: int = room.cash_per_tap(service.stock[i])
	var wallet = room.visitor.inventory.wallet
	if amount <= 0 or amount > wallet.MAX_AMOUNT - wallet.balance:
		return false
	service.stock[i] -= amount
	if service.collecting_mission_vault(room):
		if not service.game.vehicle_registry.set_elias_stage(service.Elias.Stage.INTEL_UNREAD, wallet.balance + amount):
			service.stock[i] += amount
			return false
	refresh()
	wallet.collect(amount)
	service.collected_vault_cash(room)
	room.robbery.begin_incident(true)
	return true
