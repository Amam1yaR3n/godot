extends RefCounted
## Carried jewellery is valued at collection and paid only at the contact.
signal common_value_changed(amount: int)
const Treasures := preload("res://buildings/jewelry/treasures.gd")
const COMMON := "普通珠宝"

var bag: Dictionary = {}
var shops: Dictionary = {}


func visit(address: Vector2, refill: float) -> Dictionary:
	var record: Dictionary = shops.get_or_add(address, {"stock": {}, "away": 0.0, "refill": refill, "pressure": 0.0})
	return record


func advance(delta: float, occupied: Vector2) -> void:
	if shops.is_empty():
		return
	for address: Vector2 in shops.keys():
		if address == occupied:
			continue
		var record: Dictionary = shops[address]
		record.away += delta
		if record.away >= record.refill:
			shops.erase(address)


func put(label: String, price: int, icon: String) -> void:
	var treasure := Treasures.PIECES.has(icon)
	var lot: Dictionary = bag.get_or_add(label if treasure else COMMON, {"quantity": 0, "value": 0, "icon": icon})
	lot.quantity += 1
	lot.value += price
	if not treasure:
		common_value_changed.emit(lot.value)


func clear() -> void:
	bag.clear()
	common_value_changed.emit(0)


func value() -> int:
	var total := 0
	for lot: Dictionary in bag.values():
		total += int(lot.value)
	return total


func sell(wallet: Node, stars: int) -> bool:
	if stars > 0 or bag.is_empty():
		return false
	var proceeds := value()
	clear()
	wallet.collect(proceeds)
	return true
