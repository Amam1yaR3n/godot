extends Node

signal balance_changed(balance: int)
signal bank_changed(balance: int)
signal membership_changed(total_spent: int)

signal medicines_changed

const Medicine := preload("res://characters/polo_man/medicine_catalog.gd")
const Vitals := preload("res://characters/polo_man/vitals.gd")
var delivery: Dictionary = {}
var medicines := PackedStringArray(["", ""])

enum Charge { PURCHASE, FEE }

const THRESHOLDS := [0, 100_000, 500_000, 5_000_000]
const PRICE_PERCENT := [100, 95, 90, 80]
const DAILY_BASIS_POINTS := [0, 5, 10, 20]
const MAX_AMOUNT := 9223372036854775807

var balance := 10_000_000
var bank_balance := 0
var persist_transfer: Callable
var total_spent := 0
var membership_tier: int:
	get:
		for tier in range(THRESHOLDS.size() - 1, 0, -1):
			if total_spent >= THRESHOLDS[tier]:
				return tier
		return 0

# Between balance/rate changes the principal and rate are constant. Only
# midnight needs work on the clock tick; interest uses elapsed game days.
var _now := 0.0
var _interest_since := 0.0
var _accrued := 0.0


func membership_snapshot() -> Dictionary:
	return {"spent": total_spent, "since": _interest_since, "accrued": _accrued}


func restore_membership(data: Dictionary, game_day: float) -> void:
	total_spent = maxi(0, data.get("spent", 0))
	_now = game_day
	_interest_since = clampf(data.get("since", game_day), floorf(game_day), game_day)
	_accrued = maxf(0.0, data.get("accrued", 0.0))


func _accrue_until(at: float) -> void:
	_accrued += (at - _interest_since) * bank_balance * int(DAILY_BASIS_POINTS[membership_tier]) / 10000.0
	_interest_since = at


func advance_game_time(at: float) -> void:
	if at <= _now:
		return
	var midnight := floori(_now) + 1
	_now = at
	var previous_bank := bank_balance
	while midnight <= at:
		_accrue_until(midnight)
		# The wallet holds whole dollars. Carry sub-dollar interest to the next payout.
		var whole := floori(_accrued + 0.000000001)
		bank_balance += mini(whole, MAX_AMOUNT - bank_balance)
		_accrued = maxf(0.0, _accrued - whole)
		midnight += 1
	if previous_bank != bank_balance:
		bank_changed.emit(bank_balance)


@warning_ignore("integer_division")
func purchase_price(base_price: int) -> int:
	if base_price <= 0:
		return base_price
	var percent: int = PRICE_PERCENT[membership_tier]
	# Round to the nearest dollar without overflowing large integer prices.
	return (base_price / 100) * percent + ((base_price % 100) * percent + 50) / 100


func collect(amount: int) -> void:
	if amount > 0 and amount <= MAX_AMOUNT - balance:
		balance += amount
		balance_changed.emit(balance)


func can_afford(base_price: int) -> bool:
	return can_pay(purchase_price(base_price))


func can_pay(price: int) -> bool:
	return price >= 0 and (balance >= price or bank_balance >= price)


func spend(base_price: int, persist_purchase := Callable(), charge := Charge.PURCHASE) -> bool:
	var price := purchase_price(base_price) if charge == Charge.PURCHASE else base_price
	return _pay(price, price if charge == Charge.PURCHASE else 0, persist_purchase)


# Basket prices are discounted per unit. Only the merchandise earns membership credit.
func pay_delivery(subtotal: int, fee: int) -> bool:
	if subtotal <= 0 or fee <= 0 or subtotal > MAX_AMOUNT - fee:
		return false
	return _pay(subtotal + fee, subtotal, Callable())


func _pay(price: int, purchase_credit: int, persist_purchase: Callable) -> bool:
	if price <= 0 or not can_pay(price):
		return false
	var use_cash := balance >= price
	var cash := balance - price if use_cash else balance
	var bank := bank_balance if use_cash else bank_balance - price
	_accrue_until(_now)
	var previous_spent := total_spent
	if purchase_credit > 0:
		total_spent += mini(purchase_credit, MAX_AMOUNT - total_spent)
	var persist := persist_purchase if persist_purchase.is_valid() else persist_transfer
	if persist.is_valid() and not persist.call(cash, bank):
		total_spent = previous_spent
		return false
	balance = cash
	bank_balance = bank
	if use_cash:
		balance_changed.emit(balance)
	else:
		bank_changed.emit(bank_balance)
	if purchase_credit > 0:
		membership_changed.emit(total_spent)
	return true


func transfer(amount: int, depositing: bool) -> String:
	if amount <= 0:
		return "请输入大于零的整数"
	var source := balance if depositing else bank_balance
	var destination := bank_balance if depositing else balance
	if amount > source:
		return "随身现金不足" if depositing else "账户存款不足"
	if amount > MAX_AMOUNT - destination:
		return "余额已达上限"
	_accrue_until(_now)
	var change := amount if depositing else -amount
	if persist_transfer.is_valid() and not persist_transfer.call(balance - change, bank_balance + change):
		return "保存失败，请重试"
	balance -= change
	bank_balance += change
	balance_changed.emit(balance)
	bank_changed.emit(bank_balance)
	return ""


func lose_half_cash() -> void:
	if balance > 0:
		@warning_ignore("integer_division")
		balance = balance / 2
		balance_changed.emit(balance)


func restore_medicines(saved: Variant) -> void:
	medicines = PackedStringArray(["", ""])
	if saved is PackedStringArray or saved is Array:
		for i in mini(saved.size(), 2):
			if saved[i] is String and Medicine.stock.has(saved[i]):
				medicines[i] = saved[i]
	medicines_changed.emit()


func buy_medicine(id: String, slot: int) -> bool:
	if not Medicine.stock.has(id) or slot < 0 or slot >= medicines.size():
		return false
	var previous := medicines[slot]
	medicines[slot] = id
	if not spend(Medicine.stock[id].price):
		medicines[slot] = previous
		return false
	medicines_changed.emit()
	return true


func use_medicine(slot: int, vitals: Vitals) -> bool:
	if slot < 0 or slot >= medicines.size() or vitals.health <= 0:
		return false
	var id := medicines[slot]
	if not Medicine.stock.has(id):
		return false
	medicines[slot] = ""
	if persist_transfer.is_valid() and not persist_transfer.call(balance, bank_balance):
		medicines[slot] = id
		return false
	vitals.use_medicine(id)
	medicines_changed.emit()
	return true
