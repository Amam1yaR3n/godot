extends "res://characters/items/loot_pickup.gd"


func _ready() -> void:
	$Artwork.texture = Arsenal.GATLING
	$Artwork.scale = Vector2(0.5, 0.5)


func _on_body_entered(body: Node2D) -> void:
	var player := body as Player
	if player and player.inventory and player.get_canvas() == get_canvas():
		if player.inventory.collect_gatling():
			queue_free()
