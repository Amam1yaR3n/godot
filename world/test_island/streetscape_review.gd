extends "res://world/main_island/island_game.gd"

const STOPS := [
	Vector2(664, -300),     # Clinic hedges and gate piers.
	Vector2(888, -348),     # Groundcover and staked trees.
	Vector2(1019, -574),    # Avenue lamp spacing and mature narrow crowns.
	Vector2(1240, -332),    # Concrete trough under the sheriff's office window.
	Vector2(1191, -214),    # Gravel walk, bench and low lights.
	Vector2(1210, -141),    # Mulched planting bed and drinking fountain.
	Vector2(1467, -185),    # Windward shrubs and low salt scrub.
	Vector2(1006, 98),      # Dune grass on dry sand.
	Vector2(926, -25),      # Fine grass at the water tower.
	Vector2(651, -18),      # Reflective posts and the curbside cabinet.
	Vector2(-428, 728),     # Chapel flower borders.
	Vector2(-775, 1051),    # Budding and resting flowers at the nursery.
	Vector2(-1687, 1066),   # Brick bed by the post office.
	Vector2(-1293, -544),   # Window boxes, courtyard lights and communal mail.
	Vector2(-1092, -628),   # Timber gate, worn grass and picnic tables.
	Vector2(486, -193),     # Bus boarding and waiting area.
	Vector2(754, 126),      # Accessible beach entry.
	Vector2(1223, -65),     # Mown lawn and stone seating.
	Vector2(-1169, 1106),   # Laundry gate and guyed pole.
]
var stop := 0


func _ready() -> void:
	$City/PlayerStart.position = STOPS[0]
	super()


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	match event.keycode:
		KEY_HOME:
			var clock := $StreetEvening
			clock.apply_hour(12.0 if clock.hour < 6.0 or clock.hour > 18.0 else 22.0)
		KEY_PAGEDOWN, KEY_PAGEUP:
			if _driving or _seated:
				return
			var step := 1 if event.keycode == KEY_PAGEDOWN else -1
			stop = wrapi(stop + step, 0, STOPS.size())
			player.global_position = STOPS[stop]
			player.velocity = Vector2.ZERO
			camera.reset_smoothing()
		_:
			return
	get_viewport().set_input_as_handled()
