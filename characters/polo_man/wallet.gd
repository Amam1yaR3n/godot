extends Node

signal balance_changed(balance: int)

var balance := 500


func collect(amount: int) -> void:
	if amount > 0:
		balance += amount
		balance_changed.emit(balance)
