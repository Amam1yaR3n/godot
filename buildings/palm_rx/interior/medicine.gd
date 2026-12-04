extends "res://buildings/food_counter/food_product.gd"

enum Kind { TREATMENT, ADRENALINE }

@export var kind := Kind.TREATMENT


func apply_effect(vitals: PlayerVitals) -> void:
	match kind:
		Kind.TREATMENT:
			vitals.start_treatment(35.0)
		Kind.ADRENALINE:
			vitals.exhausted = false
			vitals.restore(0.0, 50.0)
