extends RefCounted

# cash includes both the reserve and the bundles already on the counter.
var cash: int
var bundles: Array[int] = []
var reserve: int:
	get: return cash - table_cash
var table_cash := 0
var bundle_value := 100


func place_bundle() -> void:
	var amount := mini(reserve, bundle_value)
	if amount > 0:
		bundles.append(amount)
		table_cash += amount


func collect_bundle() -> int:
	var amount: int = bundles.pop_back()
	table_cash -= amount
	cash -= amount
	return amount
