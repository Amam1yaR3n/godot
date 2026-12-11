extends "res://buildings/food_counter/food_product.gd"

const Catalog := preload("res://characters/polo_man/medicine_catalog.gd")
@export var medicine_id := "treatment"


func configure(id: String) -> void:
	medicine_id = id
	var dose: Catalog.Dose = Catalog.stock[id]
	item_name = dose.title
	price = dose.price
	texture = Catalog.icon(id)


func stat_lines() -> PackedStringArray:
	return Catalog.stock[medicine_id].lines()


func benefit_stats() -> PackedInt32Array:
	return Catalog.stock[medicine_id].recovery_stats()


func apply_effect(vitals: PlayerVitals) -> void:
	vitals.use_medicine(medicine_id)
