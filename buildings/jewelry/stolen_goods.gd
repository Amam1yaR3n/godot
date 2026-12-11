extends RefCounted
## Carried jewellery is valued at collection and paid only at the contact.
signal common_value_changed(amount: int)
signal rare_collected(item_name: String, icon: String)
const Treasures := preload("res://buildings/jewelry/treasures.gd")
const Registry := preload("res://vehicles/vehicle_registry.gd")
const TREASURE_PRICE := 5_000
const SHOP_NAMES := {
	"MagpieInterior": "喜鹊二手银饰店", "MorrowInterior": "莫罗二手首饰铺",
	"OrlaInterior": "欧拉社区金饰店", "NacreInterior": "珠母贝珠宝店", "TavenInterior": "塔文古董珠宝与名表店",
}
const COMMON := "普通珠宝"

var treasure_tips := {}
var bag: Dictionary = {}
var shops: Dictionary = {}


static func tip_price(registry: Registry) -> int:
	return TREASURE_PRICE if registry.ines_stage == Registry.Ines.Stage.FREE_TIP_CLAIMED else 0


func buy_treasure_tip(registry: Registry) -> String:
	if registry.ines_stage < Registry.Ines.Stage.INTEL_UNREAD:
		return "先把第二单的珠宝带回来。"
	if registry.has_pending_intel(Registry.Specialty.JEWELRY):
		return Registry.PENDING_INTEL
	var price := tip_price(registry)
	if not registry.wallet.can_pay(price):
		return "情报费不足。"
	var available := []
	for id: String in Treasures.PIECES:
		if not treasure_tips.has(Treasures.PIECES[id].shop):
			available.append(id)
	if available.is_empty():
		return "手上这几条线索都给你了。"
	var id: String = available.pick_random()
	var piece: Dictionary = Treasures.PIECES[id]
	treasure_tips[piece.shop] = id
	var committed := registry.set_ines_stage(Registry.Ines.Stage.FREE_TIP_CLAIMED) if price == 0 else registry.pay_intel_fee(price)
	if not committed:
		treasure_tips.erase(piece.shop)
		return "情报未购入，存档失败。"
	return "%s在%s。" % [piece.name, SHOP_NAMES[piece.shop]]


func place_tipped_treasure(shop: String, record: Dictionary) -> void:
	if not treasure_tips.has(shop):
		return
	var id: String = treasure_tips[shop]
	record.rare_item = id
	record.stock.erase(Treasures.PIECES[id].case)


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


func put(label: String, price: int, icon: String, for_ines := false) -> void:
	var treasure := Treasures.PIECES.has(icon)
	var lot: Dictionary = bag.get_or_add(label if treasure else COMMON, {"quantity": 0, "value": 0, "icon": icon})
	if for_ines:
		lot.ines_delivery = true
	lot.quantity += 1
	lot.value += price
	if treasure:
		rare_collected.emit(label, icon)
	else:
		common_value_changed.emit(lot.value)


func clear() -> void:
	bag.clear()
	common_value_changed.emit(0)


func value() -> int:
	var total := 0
	for lot: Dictionary in bag.values():
		total += int(lot.value)
	return total


func has_delivery() -> bool:
	return bag.values().any(func(lot: Dictionary): return lot.get("ines_delivery", false))


func sell(wallet: Node, stars: int, registry: Registry = null) -> bool:
	if stars > 0 or bag.is_empty():
		return false
	var proceeds := value()
	if proceeds <= 0 or proceeds > wallet.MAX_AMOUNT - wallet.balance:
		return false
	if registry and Registry.Ines.jewelry_job(registry.ines_stage):
		var delivery := has_delivery()
		var lots := bag.duplicate()
		bag.clear()
		var balance: int = wallet.balance + proceeds
		var committed := registry.set_ines_stage(Registry.Ines.Stage.INTEL_UNREAD, balance) if delivery else registry.save(balance)
		if not committed:
			bag.merge(lots)
			return false
	clear()
	wallet.collect(proceeds)
	return true
