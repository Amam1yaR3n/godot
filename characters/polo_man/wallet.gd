extends Node

signal balance_changed(balance: int)

var balance := 500


func collect(amount: int) -> void:
	if amount > 0:
		balance += amount
		balance_changed.emit(balance)


func spend(amount: int) -> bool:
	if amount <= 0 or amount > balance:
		return false
	balance -= amount
	balance_changed.emit(balance)
	return true
