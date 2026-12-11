extends RefCounted

signal reopened(address: Vector2)

const Routes := preload("res://vehicles/cash_truck/delivery_routes.gd")
const CITY_PALLETS := [35000, 25000, 35000, 0]
const BUNDLE_VALUE := 6250
const BUNDLES_PER_RACK := 4
const TELLER_BASE := 2000
const SAFE_BASE := 5000
# Number of vault racks and separate safes at each address. City uses pallets.
const FITTINGS := {
	Routes.CITY: Vector2i(0, 6), Routes.BAY: Vector2i(2, 1),
	Routes.BLUFF: Vector2i(1, 1), Routes.MEADOW: Vector2i(1, 1), Routes.HIGHWAY: Vector2i(2, 2),
}

var stock: Array[int] = []
var branch_cash: Dictionary[Vector2, int] = {}
var safe_bonus: Dictionary[Vector2, int] = {}
var pending: Dictionary[Vector2, int] = {}
var reopening: Dictionary[Vector2, float] = {}
var credits_today: Dictionary[Vector2, int] = {}
var now := 0.0


func _init() -> void:
	stock.assign(CITY_PALLETS)


static func vault_base(address: Vector2) -> int:
	if address == Routes.CITY:
		return CITY_PALLETS[0] + CITY_PALLETS[1] + CITY_PALLETS[2]
	return FITTINGS[address].x * BUNDLE_VALUE * BUNDLES_PER_RACK


func vault_extra(address: Vector2) -> int:
	return stock[3] if address == Routes.CITY else branch_cash.get(address, 0)


func safe_value(address: Vector2) -> int:
	return SAFE_BASE + safe_bonus.get(address, 0)


func estimate(address: Vector2) -> Vector2i:
	var total := vault_base(address) + vault_extra(address) + TELLER_BASE + safe_value(address) * int(FITTINGS[address].y)
	# Stable for the same balance, with independent margins on each side.
	var seed_value := absi(hash([address, total]))
	var low := total * (0.80 + (seed_value % 16) * 0.01)
	var high := total * (1.05 + ((seed_value >> 8) % 16) * 0.01)
	var cap := 2 * (vault_base(address) + SAFE_BASE * int(FITTINGS[address].y)) + TELLER_BASE
	return Vector2i(floori(low / 1000.0) * 1000, mini(ceili(high / 1000.0) * 1000, cap))


func close(address: Vector2) -> void:
	if not reopening.has(address):
		reopening[address] = now + 2.0
		pending.erase(address)


func _reopen_due(at: float, include_boundary := true) -> void:
	if reopening.is_empty():
		return
	for address: Vector2 in reopening.keys():
		if at < reopening[address] or (not include_boundary and at == reopening[address]):
			continue
		reopening.erase(address)
		if address == Routes.CITY:
			stock.assign(CITY_PALLETS)
		else:
			branch_cash.erase(address)
		safe_bonus.erase(address)
		reopened.emit(address)


# Calendar slots at 06:00 and 18:00. A delivery also uses one of the same
# two daily credits. Excess cases wait for the next settlement.
func advance(at: float) -> void:
	var first := floori((now - 0.25) * 2) + 1
	var last := floori((at - 0.25) * 2)
	for slot in range(first, last + 1):
		var moment := 0.25 + slot * 0.5
		if floori(moment) != floori(now):
			credits_today.clear()
		now = moment
		_reopen_due(moment, false)
		for address: Vector2 in Routes.DOORS:
			if not reopening.has(address) and (pending.get(address, 0) > 0 or randf() < 0.5):
				_credit(address, true)
		_reopen_due(moment)
	if floori(at) != floori(now):
		credits_today.clear()
	now = at
	_reopen_due(at)


func deposit_capacity(address: Vector2) -> int:
	if reopening.has(address):
		return 0
	return vault_base(address) - vault_extra(address) - int(pending.get(address, 0))


func deposit(address: Vector2, amount: int) -> int:
	var accepted := mini(amount, deposit_capacity(address))
	if accepted <= 0:
		return 0
	pending[address] = pending.get(address, 0) + accepted
	_credit(address, false)
	return accepted


func _credit(address: Vector2, scheduled: bool) -> void:
	if credits_today.get(address, 0) >= 2:
		return
	var base := vault_base(address)
	var incoming: int = pending.get(address, 0)
	if scheduled:
		incoming += roundi(base * randf_range(0.05, 0.12))
	var extra := mini(base, vault_extra(address) + incoming)
	if address == Routes.CITY:
		stock[3] = extra
	else:
		branch_cash[address] = extra
	safe_bonus[address] = mini(SAFE_BASE, safe_bonus.get(address, 0) + randi_range(250, 500))
	pending.erase(address)
	credits_today[address] = credits_today.get(address, 0) + 1


func snapshot() -> Dictionary:
	return {"time": now, "stock": stock.duplicate(), "branches": branch_cash.duplicate(),
		"safes": safe_bonus.duplicate(), "pending": pending.duplicate(),
		"reopening": reopening.duplicate(), "credits": credits_today.duplicate()}


func restore(data: Dictionary, starting_time: float) -> void:
	now = data.get("time", starting_time)
	stock.assign(data.get("stock", CITY_PALLETS))
	branch_cash.assign(data.get("branches", {}))
	safe_bonus.assign(data.get("safes", {}))
	pending.assign(data.get("pending", {}))
	reopening.assign(data.get("reopening", {}))
	credits_today.assign(data.get("credits", {}))
