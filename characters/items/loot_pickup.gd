extends Area2D

const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Player := preload("res://characters/polo_man/player.gd")

var amount: int
var ammo_kind := -1


func set_ammo(kind: int, rounds: int) -> void:
	ammo_kind = kind
	amount = rounds
	$Artwork.texture = Arsenal.AMMO_PREVIEWS[kind]
	$Artwork.scale = Vector2(0.125, 0.125)


func _on_body_entered(body: Node2D) -> void:
	var player := body as Player
	if amount <= 0 or not player or not player.inventory or player.get_canvas() != get_canvas():
		return
	if ammo_kind >= 0:
		amount -= player.inventory.collect_ammo(ammo_kind, amount)
	else:
		var collected := amount
		amount = 0
		player.inventory.wallet.collect(collected)
	if amount == 0:
		queue_free()
