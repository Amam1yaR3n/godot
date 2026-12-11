extends "res://world/main_island/test_ridge_arms_shop.gd"

const LIVE_STATS := {
	Arsenal.PISTOL: "_pistol", Arsenal.REVOLVER: "_revolver", Arsenal.UZI: "_uzi",
	Arsenal.CARBINE: "_carbine", Arsenal.AK47: "_ak", Arsenal.SHOTGUN: "_shotgun",
	Arsenal.SNIPER: "_scoped",
}


func visit() -> void:
	await frames(3)
	game.player.global_position = Vector2(7275, -6826)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var door: StorefrontDoor
	for tick in 500:
		await physics_frame
		door = game._store_door()
		if door:
			break
	if not check(door != null, "Find Ridge Arms"):
		return
	game._show_shop(door)
	var shop := game._shop as Game.GunCounter
	shop.visitor.position = shop.counter_area.get_center()
	shop._interact()
	press(shop.dialogue.choices[1])
	var menu := shop.menu
	var inv := game.arsenal
	inv.wallet.collect(2000000)
	var functional := 0
	var cosmetic := 0
	for gun: Texture2D in Arsenal.GUNS:
		if gun != Arsenal.PISTOL:
			check(inv.buy_weapon(gun), "Buy test weapon")
		menu._select_weapon(gun)
		inv.loaded[gun] = 0
		var parts := Arsenal.parts_for(gun)
		for index in parts.size():
			var part: Dictionary = parts[index]
			var label: String = Arsenal.GUNS[gun].name + " " + part.name
			press(menu.rows[part.slot])
			press(menu.variant_buttons[Arsenal.options_for_slot(part.slot, parts).find(index)])
			var cash := inv.wallet.balance
			var first := inv.stats_for(gun, 1 << index)
			check(not inv.upgrade_part(gun, index, 2), label + " requires initial purchase")
			var purchase_price := inv.wallet.purchase_price(part.price)
			press(menu.confirm)
			check(inv.wallet.balance == cash - purchase_price and Arsenal.has_part(inv.paid_for(gun), index), label + " first purchase")
			check(game.get(LIVE_STATS[gun]) == first, label + " level I applied on street")
			if part.has("upgrades"):
				functional += 1
				check(not inv.upgrade_part(gun, index, 3), label + " cannot skip II")
				var previous := first
				for level in [2, 3]:
					var projected := inv.stats_for(gun, 1 << index, index, level)
					var price := inv.wallet.purchase_price(part.upgrades[level - 2].price)
					check(menu.next_level == level and menu.confirm.text.contains(str(price)), label + " price in catalogue")
					check(menu.info.text.begins_with(part.effects[level - 1]), label + " effect in catalogue")
					check(projected != previous, label + " gains a gameplay effect each time")
					cash = inv.wallet.balance
					press(menu.confirm)
					check(inv.wallet.balance == cash - price and inv.level_for(gun, index) == level, label + " exact payment and ownership")
					check(game.get(LIVE_STATS[gun]) == projected, label + " live stats match purchase preview")
					check(not inv.upgrade_part(gun, index, level), label + " cannot pay twice")
					previous = projected
			else:
				cosmetic += 1
				check(menu.info.text == "外观配件" and not inv.upgrade_part(gun, index, 2), label + " one-time cosmetic")
			cash = inv.wallet.balance
			check(menu.confirm.disabled, label + " at maximum")
			press(menu.secondary)
			press(menu.confirm)
			check(inv.fitted_for(gun) == 0, label + " restores factory")
			press(menu.secondary)
			press(menu.confirm)
			check(inv.wallet.balance == cash and game.get(LIVE_STATS[gun]) == inv.stats_for(gun, 1 << index), label + " refits highest level for free")
			press(menu.secondary)
			press(menu.confirm)
	check(functional == 112 and cosmetic == 15, "Catalogue counts")
	await frames(3)
	check(menu._safe_bounds().encloses(menu.confirm.get_global_rect()), "Last action stays inside the viewport")
	_check_conditions()
	_check_reload(Arsenal.UZI, Uzi.Part.LOOP, 0, 0.57)
	_check_reload(Arsenal.UZI, Uzi.Part.LOOP, 1, 0.98)
	_check_reload(Arsenal.AK47, Ak.Part.TAB, 0, 1.22)
	_check_reload(Arsenal.AK47, Ak.Part.TAB, 1, 0.78)
	var pull_loop := Arsenal.options_for_slot(Arsenal.SniperParts.Slot.MAGAZINE, Arsenal.SniperParts.PARTS)[2]
	_check_reload(Arsenal.SNIPER, pull_loop, 0, 1.10)
	_check_reload(Arsenal.SNIPER, pull_loop, 1, 1.85)
	_check_reload(Arsenal.SHOTGUN, ShellParts.Part.CANVAS, 0, 0.23 + 2 * 0.70 + 4 * 0.34 + 0.20)
	_check_reload(Arsenal.SHOTGUN, ShellParts.Part.LEATHER, 0, 0.23 + 0.29 + 5 * 0.70 + 0.20)
	_check_reload(Arsenal.REVOLVER, Rev.Part.STRIP, 0, 3 * 0.28)
	print("Completed purchases, upgrades and refits for ", functional, " functional parts and ", cosmetic, " finishes")


func _check_conditions() -> void:
	var inv := game.arsenal
	game.arsenal.carry(Arsenal.SNIPER)
	game._equip(Arsenal.SNIPER)
	game._burst[Arsenal.SNIPER] = 1.0
	check(is_zero_approx(game._spread_angle()), "Scoped rifle retains zero spread after repeated shots")
	game._burst.erase(Arsenal.SNIPER)
	game.arsenal.carry(Arsenal.CARBINE)
	game._equip(Arsenal.CARBINE)
	check(inv.install(Carbine.Part.BEAD, true, Arsenal.CARBINE), "Fit short-burst sight")
	game._burst[Arsenal.CARBINE] = 1.0
	game._volley_shots[Arsenal.CARBINE] = 1
	check(is_equal_approx(rad_to_deg(game._spread_angle()), 2.2), "Level III sight applies to second shot")
	game._volley_shots[Arsenal.CARBINE] = 2
	check(is_equal_approx(rad_to_deg(game._spread_angle()), 3.7), "Third shot returns to ordinary spread")
	game._burst.erase(Arsenal.CARBINE)
	game._volley_shots.erase(Arsenal.CARBINE)
	var canvas_stats := inv.stats_for(Arsenal.SHOTGUN, 1 << ShellParts.Part.CANVAS)
	for index in 6:
		var t := ShellParts.insert_time(2, true, index, canvas_stats)
		check(is_equal_approx(t, 0.70 if index < 2 else 0.34), "Third shell activates level III canvas")
	var p := Arsenal.Part
	var mask := (1 << p.RACE_SIGHT) | (1 << p.MUZZLE_RING) | (1 << p.WALNUT_GRIP)
	var second := inv.stats_for(Arsenal.PISTOL, mask, p.RACE_SIGHT, 2)
	var third := inv.stats_for(Arsenal.PISTOL, mask)
	check(is_equal_approx(second.spread_deg, Arsenal.MIN_SPREAD_DEG) and is_equal_approx(third.spread_deg, second.spread_deg)
		and third.recovery > second.recovery, "Additional stability at the spread floor accelerates recovery")
	var reticle := game.aim_cursor
	reticle.set_glass(1, 0.0, 1.0, 4, 3)
	reticle.show_hit_result(true)
	check(reticle._background_copy.visible and not reticle.marker.visible and reticle._result_color == reticle.KILL_COLOR, "Thin glass III preserves result color at the outer corners")
	reticle.set_glass(2, 0.25, 1.0, 4, 3)
	check(reticle.glass_state == 6 and not reticle._background_copy.visible, "Eight cooldown segments")
	reticle.set_glass(2, 0.0, 1.0, 4, 3)
	check(is_equal_approx(reticle._flash_left, 0.15), "Ready transition flashes once")
	reticle.set_glass(3, 0.0, 1.0, 9, 3)
	check(reticle.glass_state == 9, "Final reticle tracks full extended magazine")
	reticle.set_glass(0, 0.0, 1.0, 0)


func _check_reload(gun: Texture2D, part: int, rounds: int, expected_seconds: float) -> void:
	var inv := game.arsenal
	game.arsenal.carry(gun)
	game._equip(gun)
	if not Arsenal.has_part(inv.fitted_for(gun), part):
		check(inv.install(part, true, gun), "Refit reload part")
	inv.loaded[gun] = rounds
	inv.reserve[Arsenal.GUNS[gun].ammo] = 30
	game._start_reload()
	if not check(game._reload != null, "Reload starts"):
		return
	# Drive the actual animation, transfers and callbacks at fixed time steps.
	var ticks := 0
	while game._reload and ticks < 720:
		game._reload.custom_step(1.0 / 120.0)
		ticks += 1
	check(absf(ticks / 120.0 - expected_seconds) < 0.04 and inv.loaded[gun] == inv.capacity(gun),
		"%s, %d rounds: reload took %.3fs, expected %.3fs" % [Arsenal.GUNS[gun].name, rounds, ticks / 120.0, expected_seconds])
	check(inv.reserve[Arsenal.GUNS[gun].ammo] == 30 - inv.capacity(gun) + rounds, "Conserve ammunition on reload")
