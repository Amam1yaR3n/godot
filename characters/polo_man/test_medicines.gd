extends SceneTree

const Vitals := preload("res://characters/polo_man/vitals.gd")
const Catalog := preload("res://characters/polo_man/medicine_catalog.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _initialize() -> void:
	var v := Vitals.new()
	v.set_extra_capacity(68, 20)
	v.health = 1
	v.stamina = 0
	v.focus = 0
	v.use_medicine("combined")
	check(is_equal_approx(v.health, 76.6) and v.stamina == 48 and v.focus == 35, "Compound dose uses effective caps")
	v.use_medicine("critical")
	v.use_medicine("critical")
	v.set_extra_capacity(20, 0)
	v.use_medicine("shield")
	v.health = 30
	v.armor.equipped = v.armor.Model.P30
	v.armor.remaining[v.armor.equipped] = v.armor.MODELS[v.armor.equipped].capacity
	v.take_damage(100, v.armor.Guns.PISTOL)
	check(is_equal_approx(v.health, 17.5), "Armor then one-shot mitigation preserves fatal protection")
	v.take_damage(200)
	check(is_equal_approx(v.health, 24), "Overlapping windows rescue once to 20% of the cap at impact")
	v.take_damage(200)
	v.advance(60, false)
	check(v.health == 0, "Spent protection and regeneration cannot revive")
	v.restore(10, 0)
	v.use_medicine("critical")
	v.advance(10, false)
	v.take_damage(200)
	check(v.health == 0, "Protection expires at ten seconds")
	v = Vitals.new()
	v.take_damage(95)
	v.advance(7.9, false)
	check(v.health == 5, "Eight-second delay")
	v.take_damage(1)
	v.advance(9.5, false)
	check(is_equal_approx(v.health, 5.5), "Damage restarts the delay and a partial tick regenerates")
	v.take_damage(0)
	v.advance(1, false)
	check(is_equal_approx(v.health, 6.5), "No lost health preserves timer")
	v.use_medicine("aftercare")
	v.advance(1, false)
	check(is_equal_approx(v.health, 34.5), "Nursing scales natural regeneration")
	v.advance(90, false)
	check(v.health == 50, "Regeneration stops at half")
	v.use_medicine("rapid_kit")
	v.advance(2, false)
	check(v.health == 100, "Medication can exceed the natural ceiling")
	v.use_medicine("endurance")
	v.advance(15, false)
	v.use_medicine("dual_tonic")
	v.stamina = 0
	v.advance(1, false)
	check(is_equal_approx(v.stamina, 22.4), "Stronger recovery takes precedence")
	v.advance(9, false)
	v.stamina = 0
	v.advance(1, false)
	check(is_equal_approx(v.stamina, 20), "Unexpired weaker effect resumes")
	v.use_medicine("mobility")
	v.stamina = 100
	v.focus = 100
	v.advance(1, true, 1)
	check(is_equal_approx(v.stamina, 93) and is_equal_approx(v.focus, 90.625), "Different drain effects coexist")
	v.use_medicine("relay")
	v.stamina = 10
	v.advance(0.25, false)
	check(is_equal_approx(v.stamina, 12.08), "Short recovery delay and faster stamina regeneration")
	v.use_medicine("guard_kit")
	v.use_medicine("shield")
	v.health = 100
	v.take_damage(20)
	v.take_damage(20)
	check(is_equal_approx(v.health, 73), "One-shot reduction used once, sustained reduction survives")
	var w := Wallet.new()
	w.balance = 100
	check(w.buy_medicine("treatment", 0) and w.buy_medicine("treatment", 1), "Two independent copies")
	w.persist_transfer = func(_cash, _bank): return false
	check(not w.buy_medicine("pocket_focus", 1) and w.balance == 72 and w.medicines[1] == "treatment", "Failed save rolls back replacement")
	check(not w.use_medicine(1, v) and w.medicines[1] == "treatment", "Failed save keeps dose")
	w.free()
	var tiers := Vector3i.ZERO
	var counts := Vector3i.ZERO
	for id: String in Catalog.stock:
		var dose: Catalog.Dose = Catalog.stock[id]
		check(dose.recovery[dose.recovery.min_axis_index()] >= 0 and dose.recovery[dose.recovery.max_axis_index()] in range(1, 76), id + " per-meter ceiling")
		tiers[0 if dose.price < 58 else (1 if dose.price < 135 else 2)] += 1
		var marked := dose.recovery_stats()
		for i in 3:
			check(marked.has(i) == (dose.recovery[i] > 0), id + " marks only meters restored by this dose")
			if dose.outlets & (1 << i):
				counts[i] += 1
	check(tiers == Vector3i(6,8,11) and counts == Vector3i(14,12,12), "Tiers and specialized stock: " + str(counts))
	if not failed:
		print("Medicine balance, fatal protection, natural recovery and checkout verified")
	quit(int(failed))
