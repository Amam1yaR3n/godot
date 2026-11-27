extends Area2D

const Wallet := preload("res://characters/polo_man/wallet.gd")

var amount: int


func _on_body_entered(body: Node2D) -> void:
	if amount <= 0 or not body.is_in_group("player"):
		return
	var wallet := body.get_node("Wallet") as Wallet
	var collected := amount
	amount = 0
	wallet.collect(collected)
	queue_free()
