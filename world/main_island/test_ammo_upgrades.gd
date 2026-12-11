extends "res://world/main_island/test_ridge_arms_shop.gd"

const Resident := preload("res://characters/crowd/Resident.tscn")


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
	var talk := shop.dialogue
	press(talk.choices[2])
	var inv := game.arsenal
	inv.wallet.balance = 500
	inv.ammo_upgrade_path = "user://test_ammo_%s_%s.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]
	var pistol := Arsenal.Ammo.PISTOL
	press(talk.choices[pistol])
	check(talk.choices.back().disabled and not inv.upgrade_ammo(pistol, 1) and inv.wallet.balance == 500, "Insufficient cash cannot purchase level I")
	back()
	inv.wallet.collect(190000)
	var gatling := Arsenal.Ammo.GATLING
	var before_unlock := inv.wallet.balance
	check(talk.choices.size() == inv.reserve.size() and not inv.buy_ammo(gatling) and not inv.upgrade_ammo(gatling, 1)
			and inv.wallet.balance == before_unlock, "Locked Gatling has no shop entry or purchasable upgrade")
	for gun in [Arsenal.REVOLVER, Arsenal.UZI, Arsenal.CARBINE, Arsenal.SHOTGUN]:
		check(inv.buy_weapon(gun), "Buy weapon for ammunition test")
	for kind in inv.reserve.size():
		press(talk.choices[kind])
		check(inv.ammo_level(kind) == 0 and not inv.upgrade_ammo(kind, 2), "Each category starts at ordinary and cannot skip I")
		press(talk.choices[0])
		var loaded := inv.loaded.duplicate()
		var reserves := inv.reserve.duplicate()
		var balance := inv.wallet.balance
		var sample_gun: Texture2D = [Arsenal.PISTOL, Arsenal.REVOLVER, Arsenal.UZI, Arsenal.CARBINE, Arsenal.SHOTGUN][kind]
		var factory: int = Arsenal.SHOT_DAMAGE[sample_gun]
		var fees := [4500, 9000, 18000] if kind == Arsenal.Ammo.RIFLE else [3000, 6000, 12000]
		for level in [1, 2, 3]:
			var fee := inv.wallet.purchase_price(fees[level - 1])
			check(talk.choices.size() == 1 and talk.choices[0].text.contains("$%d" % fee), "Upgrade independently at full stock")
			check(talk.armor_stats.text.contains("→ +%d%%" % (20 * level)), "Show next damage bonus before purchase")
			press(talk.choices[0])
			balance -= fee
			check(inv.wallet.balance == balance and inv.ammo_level(kind) == level, "Exact fee and level")
			check(inv.hit_damage(sample_gun, factory) == roundi(factory * (1.0 + 0.2 * level)), "Each tier replaces the prior damage multiplier")
			check(not inv.upgrade_ammo(kind, level) and inv.wallet.balance == balance, "Repeated purchase rejected")
			check(inv.reserve == reserves and inv.loaded == loaded, "Upgrade preserves loaded and reserve counts")
			if kind == pistol and level == 1:
				await capture("ammo_upgrade_counter")
		check(talk.choices.is_empty() and talk.armor_stats.text.contains("已满级") and not inv.upgrade_ammo(kind, 4), "No fourth tier")
		inv.reserve[kind] -= int(Arsenal.AMMO[kind].box)
		back()
		check(talk.choices[kind].text.contains("Ⅲ"), "Level visible on ammo list")
		press(talk.choices[kind])
		press(talk.choices[0])
		check(inv.wallet.balance == balance - inv.wallet.purchase_price(Arsenal.AMMO[kind].price) and inv.reserve[kind] == reserves[kind], "Level III refills at ordinary price")
		back()
	for gun in [Arsenal.AK47, Arsenal.SNIPER]:
		check(inv.buy_weapon(gun), "New weapon uses already-upgraded rifle rounds")
	game.vehicle_registry.claim_reward_gatling()
	back()
	press(talk.choices[2])
	check(inv.hit_damage(Arsenal.GATLING, 16) == 16, "Rifle upgrades do not boost the Gatling")
	if not check(talk.choices.size() == Arsenal.AMMO.size() and talk.choices[gatling].text == "加特林子弹", "Claim reveals Gatling ammunition even while stored"):
		return
	inv.loaded[Arsenal.GATLING] = 0
	press(talk.choices[gatling])
	var before_refill := inv.wallet.balance
	var reserves_before := inv.reserve.duplicate()
	var refill_fee := inv.wallet.purchase_price(260)
	if not check(talk.choices.size() == 2 and talk.choices[0].text == "补满  $%d" % refill_fee, "Empty Gatling offers refill and upgrade"):
		return
	var persist := inv.wallet.persist_transfer
	inv.wallet.persist_transfer = func(_cash: int, _bank: int) -> bool: return false
	check(not inv.buy_ammo(gatling) and inv.loaded[Arsenal.GATLING] == 0 and inv.wallet.balance == before_refill, "Failed payment leaves belt empty and balance intact")
	inv.wallet.persist_transfer = persist
	press(talk.choices[0])
	check(inv.loaded[Arsenal.GATLING] == Arsenal.GATLING_CAPACITY and inv.reserve == reserves_before
		and inv.wallet.balance == before_refill - refill_fee and not inv.buy_ammo(gatling), "Counter refills only the belt and charges once")
	var saved := ConfigFile.new()
	check(saved.load(game.vehicle_registry.save_path) == OK and saved.get_value("interaction", "rewards").gatling_ammo == Arsenal.GATLING_CAPACITY
		and saved.get_value("estate", "balance") == inv.wallet.balance, "Payment persists belt and cash together")
	inv.loaded[Arsenal.GATLING] -= 1
	back()
	press(talk.choices[gatling])
	check(talk.choices[0].text == "补满  $1", "One missing round costs one dollar")
	press(talk.choices[0])
	check(inv.wallet.balance == before_refill - refill_fee - 1 and inv.loaded[Arsenal.GATLING] == Arsenal.GATLING_CAPACITY, "Partial refill restores exactly one round")
	var rounds := inv.loaded[Arsenal.GATLING]
	for level in [1, 2, 3]:
		var fee := inv.wallet.purchase_price([4500, 9000, 18000][level - 1])
		var balance := inv.wallet.balance
		check(talk.choices.size() == 1 and talk.choices[0].text.contains("$%d" % fee), "Gatling offers only its next upgrade")
		press(talk.choices[0])
		check(inv.ammo_level(gatling) == level and inv.wallet.balance == balance - fee and inv.loaded[Arsenal.GATLING] == rounds, "Gatling upgrade charges once and preserves rounds")
		check(inv.hit_damage(Arsenal.GATLING, 16) == [19, 22, 26][level - 1], "Gatling tier damage")
	check(talk.choices.is_empty() and talk.armor_stats.text.contains("已满级"), "Gatling upgrades stop at tier III")
	back()
	var fresh := Arsenal.new()
	fresh.ammo_upgrade_path = inv.ammo_upgrade_path
	check(fresh.load_ammo_upgrades() == OK, "Read permanent upgrades into a fresh inventory")
	for kind in Arsenal.Ammo.values():
		check(fresh.ammo_level(kind) == 3, "Level survives restarting the inventory")
	check(DirAccess.remove_absolute(inv.ammo_upgrade_path) == OK, "Remove isolated test save")
	check(inv.install(Arsenal.Part.HEAVY_SLIDE, true) and inv.upgrade_part(Arsenal.PISTOL, Arsenal.Part.HEAVY_SLIDE, 2)
		and inv.upgrade_part(Arsenal.PISTOL, Arsenal.Part.HEAVY_SLIDE, 3), "Equip level III slide")
	back()
	back()
	game._show_street()
	_check_live_damage()


func _check_live_damage() -> void:
	game.get_node("Pedestrians").set_physics_process(false)
	game.player.global_position = Vector2(-2000, -2000)
	var npc := Resident.instantiate()
	npc.position = game.player.global_position + Vector2(45, 0)
	game.get_node("Objects").add_child(npc)
	var combat := npc.get_node("Combat") as Game.NpcCombat
	combat.max_health = 2000
	combat.health = combat.max_health
	var expected := {Arsenal.PISTOL: 53, Arsenal.REVOLVER: 51, Arsenal.UZI: 24, Arsenal.CARBINE: 42,
		Arsenal.AK47: 46, Arsenal.SNIPER: 160, Arsenal.SHOTGUN: 14 * game.PELLET_ANGLES.size(), Arsenal.GATLING: 26}
	for gun: Texture2D in expected:
		game.arsenal.carry(gun)
		game._equip(gun)
		if gun == Arsenal.GATLING:
			game._gatling_elapsed = game.GATLING_WARMUP
		var before := combat.health
		game._try_fire(npc.to_global(npc.aim_center))
		check(before - combat.health == expected[gun], "%s level III live hit: expected %d, got %s" % [
			gun.resource_path, expected[gun], before - combat.health])
	print("Checked all 18 ammo upgrades, disk reload, ordinary refill prices and eight live weapons")
