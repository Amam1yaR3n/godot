extends SceneTree

const Vitals := preload("res://characters/polo_man/vitals.gd")
const Product := preload("res://buildings/food_counter/food_product.gd")
const Burger := preload("res://characters/items/everyday/double_onion_burger.tscn")
const Rum := preload("res://buildings/marlin_liquors/interior/AmberRum.tscn")
const Espresso := preload("res://characters/items/everyday/cuban_espresso.tscn")
const StrongCigar := preload("res://buildings/shop_fittings/retail/StrongCigar.tscn")
const SportsDrink := preload("res://buildings/shop_fittings/retail/SportsDrink.tscn")
const ClubSpecial := preload("res://buildings/ibis_club/interior/ClubSpecial.tscn")
const Feast := preload("res://buildings/tide_terrace/interior/ChefsFeast.tscn")

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func use(scene: PackedScene, vitals: Vitals) -> void:
	var serving: Product = scene.instantiate()
	serving.apply_effect(vitals)
	serving.free()


func _initialize() -> void:
	var vitals := Vitals.new()
	vitals.health = 80
	use(Burger, vitals)
	use(Rum, vitals)
	use(StrongCigar, vitals)
	check(vitals.health == 80 and vitals.stamina == 100 and vitals.focus == 100, "Capacity changes never refill")
	check(vitals.extra_health == 18 and vitals.stamina_cap == 115 and vitals.focus_cap == 135, "Combine all three slots")
	vitals.advance(840, false)
	use(Espresso, vitals)
	check(vitals.extra_health == 10 and vitals.stamina_cap == 105, "Coffee replaces rum and clamps once")
	vitals.advance(59, false)
	check(vitals.focus_cap == 135, "Older slots retain the last second")
	vitals.advance(0.2, false, 1, 1)
	check(vitals.extra_health == 0 and vitals.focus_cap == 100 and vitals.stamina_cap == 110, "Simultaneous expiry in bullet time preserves the new drink")
	vitals.focus = 10
	vitals.advance(1, false)
	check(is_equal_approx(vitals.focus, 14.8), "Coffee boosts only natural focus recovery")
	vitals.advance(838, false)
	vitals.focus = 10
	vitals.advance(2, false)
	check(is_equal_approx(vitals.focus, 18.8) and vitals.stamina_cap == 100, "Recovery rate changes at exact expiry")
	use(Feast, vitals)
	vitals.restore(100, 100)
	vitals.focus = 110
	use(Burger, vitals)
	check(vitals.health == 120 and vitals.stamina == 105 and vitals.focus == 100, "Replacement clips against final caps without a transient drop to base")
	vitals.advance(899, false)
	use(Burger, vitals)
	vitals.advance(899, false)
	check(vitals.extra_health == 20, "Reusing the same item renews exactly once")
	vitals.advance(1, false)
	check(vitals.health == 100 and vitals.stamina == 100 and vitals.extra_health == 0, "No leftover time or overfill")
	use(SportsDrink, vitals)
	vitals.stamina = 10
	vitals.advance(1, false)
	check(is_equal_approx(vitals.stamina, 30.8), "Sports drink scales natural stamina regeneration")
	use(ClubSpecial, vitals)
	vitals.stamina = 0
	vitals.exhausted = true
	vitals.focus = 0
	vitals.advance(1, false)
	check(is_equal_approx(vitals.stamina, vitals.EXHAUSTED_RECOVERY * 1.35) and vitals.focus == 5, "Premium drink replaces both recovery modifiers and respects exhaustion")
	vitals.advance(1, false, 1, 5)
	check(vitals.seconds_left(Vitals.Buff.Slot.DRINK) == 894, "The HUD countdown uses unscaled play time")
	if not failed:
		print("Consumable slots, recovery, real-time expiry and replacement verified")
	quit(int(failed))
