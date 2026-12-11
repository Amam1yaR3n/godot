extends "res://world/main_island/test_ridge_arms_shop.gd"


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
	if not check(door != null, "Find Ridge Arms for magazine purchases"):
		return
	game._show_shop(door)
	var shop := game._shop as Game.GunCounter
	shop.visitor.position = shop.counter_area.get_center()
	shop._interact()
	press(shop.dialogue.choices[1])
	var menu := shop.menu
	var inv := game.arsenal
	inv.wallet.balance = 500
	press(menu.rows[Arsenal.Slot.MAGAZINE])
	press(menu.confirm)
	check(inv.wallet.balance == 435 and game._pistol.capacity == 18 and is_equal_approx(game._pistol.reload, 0.86), "Level I costs 65")
	check(not inv.upgrade_quick_magazine(3), "Cannot skip level II")

	inv.wallet.collect(999)
	press(menu.rows[Arsenal.Slot.MAGAZINE])
	check(menu.confirm.disabled and not inv.upgrade_quick_magazine(2) and inv.wallet.balance == 1434 and inv.quick_magazine_level == 1, "One dollar short leaves level and cash intact")
	inv.wallet.collect(1)
	press(menu.rows[Arsenal.Slot.MAGAZINE])
	check(menu.confirm.text.contains("1435") and menu.stat_cells[4].text.contains("0.86 → 0.7"), "Preview level II cost and reload time")
	await capture("quick_magazine_ii")
	press(menu.confirm)
	check(menu.status.text == "已升至Ⅱ" and inv.wallet.balance == 0 and game._pistol.capacity == 18 and is_equal_approx(game._pistol.reload, 0.70), "Level II takes effect on the live pistol")
	inv.wallet.collect(3600)
	press(menu.rows[Arsenal.Slot.MAGAZINE])
	check(not inv.upgrade_quick_magazine(2) and menu.confirm.text.contains("3600"), "Repeated request cannot purchase another level")
	press(menu.confirm)
	check(menu.confirm.disabled and inv.wallet.balance == 0 and not inv.upgrade_quick_magazine(4), "No purchases after level III")
	check(inv.capacity(Arsenal.PISTOL) == 20 and game._pistol.capacity == 20 and is_equal_approx(game._pistol.reload, 0.54), "Capacity and street reload match level III")

	inv.wallet.collect(100)
	press(menu.variant_buttons[1])
	press(menu.confirm)
	check(game._pistol.capacity == 24 and is_equal_approx(game._pistol.reload, 1.38), "Other magazine keeps its own stats")
	press(menu.variant_buttons[0])
	check(menu.heading.text.contains("Ⅲ") and menu.confirm.text == "安装配件", "Refit previews highest purchased level")
	press(menu.confirm)
	check(inv.wallet.balance == 0 and inv.capacity(Arsenal.PISTOL) == 20, "Highest level refits for free")
	inv.loaded[Arsenal.PISTOL] = 20
	inv.reserve[Arsenal.Ammo.PISTOL] = 93
	press(menu.secondary)
	check(menu.confirm.disabled, "Full reserve blocks uninstalling level III")
	inv.reserve[Arsenal.Ammo.PISTOL] = 92
	press(menu.rows[Arsenal.Slot.MAGAZINE])
	press(menu.secondary)
	press(menu.confirm)
	check(inv.loaded[Arsenal.PISTOL] == 12 and inv.reserve[Arsenal.Ammo.PISTOL] == 100, "All eight displaced rounds return to reserve")
	press(menu.secondary)
	press(menu.confirm)
	back()
	back()
	game._show_street()
	inv.loaded[Arsenal.PISTOL] = 0
	game._start_reload()
	await frames(29)
	check(game._reload != null, "Reload still in progress before 0.54 seconds")
	await frames(8)
	check(not game._reload and inv.loaded[Arsenal.PISTOL] == 20 and inv.reserve[Arsenal.Ammo.PISTOL] == 80, "Timed street reload fills the level III magazine")
	inv.wallet.collect(200)
	check(inv.install(Arsenal.Part.LIGHT_SLIDE, true) and inv.install(Arsenal.Part.SLIM_GRIP, true), "Combine magazine with reload speed parts")
	check(is_equal_approx(game._pistol.reload, Arsenal.MIN_RELOAD) and inv.capacity(Arsenal.PISTOL) == 20, "Combined reload respects floor and keeps level III capacity")
