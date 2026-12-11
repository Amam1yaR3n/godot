extends "res://buildings/shop_fittings/counter_cash_stock.gd"

const REFILL_SECONDS := 300.0
const CASH_PER_TAP := 100
enum Tier { SMALL, STANDARD, BUSY, HIGH_TURNOVER }
const CASH_RANGES := {
	Tier.SMALL: Vector2i(150, 300),
	Tier.STANDARD: Vector2i(300, 600),
	Tier.BUSY: Vector2i(500, 850),
	Tier.HIGH_TURNOVER: Vector2i(800, 1200),
}

var camera_broken := false
var robbed := false
var report_sequence := 0
var drawer_open := false
var away_seconds := 0.0


func _init(tier: Tier = Tier.STANDARD) -> void:
	bundle_value = CASH_PER_TAP
	var bounds: Vector2i = CASH_RANGES[tier]
	cash = randi_range(bounds.x, bounds.y)


func take_cash() -> int:
	var amount := mini(reserve, CASH_PER_TAP)
	cash -= amount
	return amount
