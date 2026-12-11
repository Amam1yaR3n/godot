extends SceneTree

const Game := preload("res://world/main_island/island_game.gd")
const ART := "res://buildings/ridge_arms/workbench/art/"
const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const Rev := Arsenal.RevolverParts
const Uzi := Arsenal.UziParts
const ShellParts := Arsenal.ShotgunParts
const Ak := Arsenal.AkParts
const Carbine := Arsenal.CarbineParts
const Menu := preload("res://buildings/ridge_arms/workbench/catalogue.gd")
var game: Game
var failed := false

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, detail: String) -> bool:
	if not ok:
		push_error(detail)
		failed = true
	return ok

func frames(n: int) -> void:
	for tick in n:
		await physics_frame

func motion(direction: Vector2) -> void:
	game.touch.move_finger = -1 if direction.is_zero_approx() else 0
	game.touch.movement = direction * 0.84

func reach(actor: CharacterRig, target: Vector2) -> void:
	for tick in 250:
		if actor.position.distance_to(target) < 2:
			break
		motion(actor.position.direction_to(target))
		await physics_frame
	motion(Vector2.ZERO)
	check(actor.position.distance_to(target) < 2, "Walk to %s, reached %s" % [target, actor.position])

func cross(direction: Vector2, entering: bool) -> void:
	motion(direction)
	for tick in 200:
		await physics_frame
		if (game._shop != null) == entering and not paused:
			break
	motion(Vector2.ZERO)
	check((game._shop != null) == entering and not paused, "Threshold direction %s" % direction)

func press_key(code: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	for down in [true, false]:
		event.pressed = down
		root.push_input(event, true)


func visit() -> void:
	await frames(3)
	var starting_weapons := [Arsenal.PISTOL]
	check(game._equipped == Arsenal.PISTOL and game.arsenal.owned.keys() == starting_weapons, "Spawn with the starter pistol equipped")
	check(game.touch._weapons == starting_weapons and game.arsenal.fitted == 0, "Touch loadout includes the factory pistol")
	press_key(KEY_2)
	check(game._equipped == Arsenal.PISTOL, "An empty long slot leaves the pistol equipped")
	game.player.global_position = Vector2(7238 + 37, -6866 + 22 + 18)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var door: StorefrontDoor
	for frame in 500:
		await physics_frame
		door = game._store_door()
		if door != null:
			break
	if not check(door != null and door.get_parent().name == &"RidgeArms1", "Find Ridge Road door at %s" % game.player.global_position):
		return
	if pistol_capture():
		await capture_facings("pistol_factory_facings")
		game.touch.aim_direction = Vector2.ZERO
	if not door.opened:
		var key := InputEventAction.new()
		key.action = &"interact_vehicle"
		key.pressed = true
		game._unhandled_input(key)
	await frames(25)
	if not check(door.opened and door.progress == 1.0 and game._shop == null, "Open door from pavement"):
		return
	await cross(Vector2.UP, true)
	if not check(game._shop != null and game._shop.scene_file_path.ends_with("RidgeArmsInterior.tscn"), "Enter Ridge Arms through main game"):
		return
	var shop := game._shop as Game.GunCounter
	var inv := game.arsenal
	var legacy_parts := [Arsenal.Part.OPTIC, Arsenal.Part.MAGAZINE, Arsenal.Part.SUPPRESSOR, Arsenal.Part.TRIGGER, Arsenal.Part.SLIDE]
	var original_set := (1 << legacy_parts.size()) - 1
	var visitor := shop.visitor
	await reach(visitor, Vector2(210, 147))
	var key := InputEventAction.new()
	key.action = &"interact_vehicle"
	key.pressed = true
	root.push_input(key, true)
	var menu := shop.menu
	var talk := shop.dialogue
	if not check(talk.visible and not menu.visible, "Counter E opens conversation"):
		return
	check(inv.owned.keys() == starting_weapons and game._equipped == game.PISTOL, "Starting weapons at the counter")
	game._equip(game.AK47)
	check(game._equipped == game.PISTOL and game.touch._weapons == starting_weapons, "Locked keyboard and touch weapons")
	check(talk.choices.map(func(b): return b.text) == ["买枪","改装","买子弹","买防弹衣","买爆炸物"], "Counter offers explosives fifth")
	await capture("counter_conversation")
	press(talk.choices[1])
	check(menu.visible and not talk.visible and not menu.switch_gun.visible and not inv.install(Rev.Part.SNUB,true,Arsenal.REVOLVER), "Unowned revolver is locked")
	if pistol_capture() or density_capture():
		press(menu.secondary)
		check(menu.preview.parts == 0, "Factory pistol on the mat")
		check(is_equal_approx(menu.preview.pitch, 0.5), "Reference window pistol native pitch")
		await capture("pistol_factory_counter")
		press(menu.secondary)
	if pistol_capture():
		await capture_pistol_catalogue(menu)
	var starting_cash := inv.wallet.balance
	inv.wallet.balance = 0
	menu.rows[0].pressed.emit()
	check(menu.confirm.disabled and not inv.install(0, true) and inv.purchased_parts == 0, "Insufficient cash leaves parts unchanged")
	inv.wallet.collect(starting_cash)
	for i in legacy_parts:
		menu.rows[i].pressed.emit()
		check(not Arsenal.has_part(inv.fitted,i) and Arsenal.has_part(menu.preview.parts,i), "Preview is free")
		var balance := inv.wallet.balance
		if balance < int(Arsenal.PARTS[i].price):
			check(menu.confirm.disabled and not inv.install(i,true), "Reject unaffordable purchase")
			inv.wallet.collect(1000)
			menu.rows[i].pressed.emit()
			balance = inv.wallet.balance
		press(menu.confirm)
		check(Arsenal.has_part(inv.fitted,i) and inv.wallet.balance == balance-int(Arsenal.PARTS[i].price), "Buy and equip part %d" % i)
		check(not inv.install(i,true), "Duplicate part cannot charge")
	menu.rows[Arsenal.Part.MAGAZINE].pressed.emit()
	press(menu.secondary)
	press(menu.confirm)
	var balance := inv.wallet.balance
	press(menu.secondary)
	press(menu.confirm)
	check(inv.wallet.balance == balance and inv.fitted == original_set, "Refit owned parts free")
	await capture("pistol_workbench")
	inv.loaded[game.PISTOL] = 18
	inv.reserve[Arsenal.Ammo.PISTOL] = 100
	press(menu.secondary)
	check(menu.confirm.disabled and not inv.install(Arsenal.Part.MAGAZINE, false), "Full reserves block detaching a loaded extended magazine")
	inv.reserve[Arsenal.Ammo.PISTOL] -= 6
	menu.rows[Arsenal.Part.MAGAZINE].pressed.emit()
	press(menu.secondary)
	press(menu.confirm)
	check(inv.loaded[game.PISTOL] == 12 and inv.reserve[Arsenal.Ammo.PISTOL] == 100, "Excess six rounds return to reserve")
	press(menu.secondary)
	press(menu.confirm)
	inv.reserve[Arsenal.Ammo.PISTOL] = 24
	back()
	check(talk.visible and not menu.visible, "Escape returns workbench to counter")
	press(talk.choices[2])
	var kind := Arsenal.Ammo.PISTOL
	press(talk.choices[Arsenal.Ammo.RIFLE])
	check(talk.choices.is_empty(), "Unowned ammunition is unavailable")
	back()
	var funds_before := inv.wallet.balance
	var box_price := int(Arsenal.AMMO[kind].price)
	inv.wallet.balance = box_price
	press(talk.choices[kind])
	check(talk.choices.size() == 2 and talk.choices[0].disabled and talk.choices[1].disabled and not inv.buy_ammo(kind) and inv.reserve[kind] == 24 and inv.wallet.balance == box_price, "A box budget cannot buy a partial refill")
	back()
	inv.wallet.collect(funds_before - box_price)
	press(talk.choices[kind])
	check(talk.choices.size() == 2 and talk.choices[0].text == "补满  $45", "Refill offered alongside permanent upgrade")
	check(talk.visible and not menu.visible, "Ammo stays in dialogue")
	await capture("ammo_conversation")
	press(talk.choices[0])
	check(talk.choices.size() == 1 and talk.choices[0].text.contains("永久升至") and talk.prompt.text.contains("已补满"), "Full stock still offers an upgrade")
	check(inv.reserve[kind] == Arsenal.AMMO[kind].limit and not inv.buy_ammo(kind), "Pistol refill capped")
	inv.reserve[kind] -= 2
	back()
	press(talk.choices[kind])
	balance = inv.wallet.balance
	press(talk.choices[0])
	check(inv.reserve[kind] == 100 and inv.wallet.balance == balance-inv.refill_price(kind,2), "Last two rounds are prorated")
	await capture("reserve_at_counter")
	inv.wallet.collect(6000 + int(Arsenal.GUNS[Arsenal.SNIPER].price))
	back()
	back()
	press(talk.choices[1])
	for slot in [Arsenal.Part.OPTIC, Arsenal.Part.SUPPRESSOR, Arsenal.Part.TRIGGER, Arsenal.Part.SLIDE, Arsenal.Part.MAGAZINE]:
		menu.rows[slot].pressed.emit()
		press(menu.variant_buttons[1])
		var alt := menu.selected
		var before := inv.fitted
		var funds := inv.wallet.balance
		check(Arsenal.slot_part(menu.preview.parts, slot) == alt and Arsenal.slot_part(before,slot) == slot, "Preview replaces only selected slot")
		if slot == Arsenal.Part.MAGAZINE:
			await capture("pistol_variant_comparison")
		press(menu.confirm)
		check(inv.fitted == Arsenal.with_part(before, alt, true) and inv.wallet.balance == funds - int(Arsenal.PARTS[alt].price), "Replacing a part buys its variant once")
	check(game._pistol.capacity == 24 and is_equal_approx(game._pistol.reload,1.38) and game._pistol.reach == 400 and game._pistol.damage == 32 and is_equal_approx(game._pistol.spread_deg,3.4) and is_equal_approx(game._pistol.interval,0.22) and is_equal_approx(game._pistol.noise,0.2), "All five alternative stats compose on live gun")
	inv.loaded[game.PISTOL] = 24
	press(menu.variant_buttons[0])
	check(menu.confirm.disabled and not inv.install(Arsenal.Part.MAGAZINE, true), "Full reserve blocks capacity downgrade")
	inv.reserve[Arsenal.Ammo.PISTOL] = 94
	menu.rows[Arsenal.Part.MAGAZINE].pressed.emit()
	press(menu.variant_buttons[0])
	balance = inv.wallet.balance
	press(menu.confirm)
	check(inv.loaded[game.PISTOL] == 18 and inv.reserve[Arsenal.Ammo.PISTOL] == 100, "Capacity change conserves all rounds")
	for slot in [Arsenal.Part.OPTIC, Arsenal.Part.SUPPRESSOR, Arsenal.Part.TRIGGER, Arsenal.Part.SLIDE]:
		menu.rows[slot].pressed.emit()
		press(menu.variant_buttons[0])
		press(menu.confirm)
	check(inv.wallet.balance == balance and inv.fitted == original_set, "Already-owned variants reinstall free")
	await check_series_catalogue(menu)
	inv.loaded[game.PISTOL] = 12
	back()
	press(talk.choices[0])
	check(talk.choices.size() == Arsenal.WEAPONS.size() and not menu.visible, "All guns sold in dialogue")
	press(talk.choices[Arsenal.WEAPONS.find(Arsenal.AK47)])
	await capture("gun_conversation")
	await frames(3)
	if not game.touch.visible:
		# A screen touch must work with desktop mouse emulation disabled.
		tap(talk.choices[0].get_global_rect().get_center())
	else:
		press(talk.choices[0])
	check(inv.owned.has(Arsenal.AK47) and game._equipped == Arsenal.AK47, "Buy and equip rifle via counter")
	for gun in Arsenal.WEAPONS:
		if not inv.owned.has(gun):
			check(inv.buy_weapon(gun), "All remaining guns purchasable")
	check(game.touch._weapons == [Arsenal.PISTOL, Arsenal.AK47], "Extra purchases go to the shared case")
	game._equip(Arsenal.SHOTGUN)
	check(game._equipped == Arsenal.AK47, "Stored weapon shortcut cannot replace the carried rifle")
	for ammo_type in inv.reserve.size():
		if inv.reserve[ammo_type] < Arsenal.AMMO[ammo_type].limit:
			check(inv.buy_ammo(ammo_type), "Buy max ammo")
		check(inv.reserve[ammo_type] == Arsenal.AMMO[ammo_type].limit and not inv.buy_ammo(ammo_type), "Category hard cap")
	game._equip(game.PISTOL)
	back()
	back()
	press(talk.choices[1])
	await check_revolver_counter(menu)
	back()
	back()
	check(not talk.visible and not menu.visible and not shop.shade.visible, "Leave conversation")
	await reach(visitor, Vector2(305,123))
	root.push_input(key, true)
	var box := shop.get_node("WeaponCaseMenu") as Game.GunCounter.CaseMenu
	check(paused and box._choices.size() == Arsenal.WEAPONS.size(), "Shelf opens the case with all owned guns")
	press(box._choices[Arsenal.SHOTGUN])
	check(game.touch._weapons == [Arsenal.PISTOL, Arsenal.SHOTGUN], "Case replaces the long gun")
	box._open_ammo()
	await frames(2)
	check(talk.visible and talk.page == shop.Dialogue.Page.AMMO, "Case opens the ammunition dialogue")
	back()
	await reach(visitor, Vector2(272, 201))
	await cross(Vector2.DOWN, false)
	check(game.can_process() and game._equipped == game.PISTOL and inv.fitted == original_set, "Exit with installed gear")
	press_key(KEY_2)
	check(game._equipped == Arsenal.SHOTGUN, "2 selects the replacement chosen at the gun case")
	inv.carry(Arsenal.UZI)
	press_key(KEY_1)
	check(game._equipped == Arsenal.UZI, "1 selects the currently carried short gun")
	inv.carry(Arsenal.PISTOL)
	var aim := game.player.global_position + Vector2(110,-20)
	game.aim_at(aim)
	game._try_fire(aim)
	check(inv.loaded[game.PISTOL] == 11 and is_equal_approx(game._shot_cooldown[game.PISTOL],0.15), "Shot consumes loaded round at upgraded cadence")
	check(game._pistol.damage == 28 and game._pistol.reach == 480 and game._pistol.spread_deg == 2.5 and game.gunshot_radius() < game.NpcCombat.SHOT_RADIUS, "Live pistol stats")
	check(game._pistol_view.visible and game._pistol_view.parts == original_set and game.PistolView.layer_for(original_set, Arsenal.Slot.GRIP, false) == 2 and game.muzzle.position.x == 25, "Hand overlays follow equipped gun")
	game.touch.aim_direction = Vector2.RIGHT
	await frames(12)
	check(game.sidearm.is_visible_in_tree(), "Aiming on the street shows the pistol")
	await capture("pistol_in_game")
	if pistol_capture():
		await capture_facings()
	game.touch.aim_direction = Vector2.ZERO
	inv.reserve[Arsenal.Ammo.PISTOL] = 3
	game._start_reload()
	await frames(60)
	check(inv.loaded[game.PISTOL] == 14 and inv.reserve[Arsenal.Ammo.PISTOL] == 0 and game._reload == null, "Timed reload debits available stock only")
	inv.loaded[game.PISTOL] = 0
	game._try_fire(aim)
	await frames(80)
	check(inv.loaded[game.PISTOL] == 0 and not game._reload, "Empty pistol stays empty without stock")
	for part in [Arsenal.Part.WIDE_OPTIC,Arsenal.Part.LONG_MAGAZINE,Arsenal.Part.QUIET_MUZZLE,Arsenal.Part.FLAT_TRIGGER,Arsenal.Part.HEAVY_SLIDE]:
		check(inv.install(part, true), "Equip owned alternate street fixture")
	inv.reserve[Arsenal.Ammo.PISTOL] = 26
	game._start_reload()
	check(game.reload_magazine.texture.resource_path.ends_with("/long_magazine.png"), "Detached magazine matches variant")
	await frames(17)
	check(game._pistol_view.detached and game.reload_magazine.visible, "Draw the separated long magazine")
	await capture("pistol_reload")
	await frames(13)
	check(game._reload and game._pistol_view.detached and game.PistolView.layer_for(inv.fitted, Arsenal.Slot.MAGAZINE, true) == -1, "Long magazine detaches during reload")
	await frames(60)
	check(inv.loaded[game.PISTOL] == 24 and inv.reserve[Arsenal.Ammo.PISTOL] == 2 and not game._reload, "Long magazine reload seats 24 rounds")
	game._try_fire(aim)
	check(inv.loaded[game.PISTOL] == 23 and is_equal_approx(game._shot_cooldown[game.PISTOL],0.22) and game.muzzle.position.x == 28, "Variant cadence and muzzle take effect in street")
	if pistol_capture():
		await capture_facings("pistol_variants_four_facings")
		game.touch.aim_direction = Vector2.ZERO
	await check_series_on_street()
	await check_revolver_on_street()
	game.arsenal.carry(game.SHOTGUN)
	game._equip(game.SHOTGUN)
	inv.loaded[game.SHOTGUN] = 0
	inv.reserve[Arsenal.Ammo.SHELL] = 1
	game._start_reload()
	await frames(100)
	check(inv.loaded[game.SHOTGUN] == 1 and inv.reserve[Arsenal.Ammo.SHELL] == 0, "Shotgun seats only remaining shell")
	game.arsenal.carry(game.CARBINE)
	game._equip(game.CARBINE)
	inv.loaded[game.CARBINE] = game._capacity[game.CARBINE] - 4
	var rifle_stock := inv.reserve[Arsenal.Ammo.RIFLE]
	game._start_reload()
	await frames(100)
	check(inv.reserve[Arsenal.Ammo.RIFLE] == rifle_stock-4 and Arsenal.GUNS[game.AK47].ammo == Arsenal.GUNS[game.CARBINE].ammo, "Rifles share finite supply (before %d, after %d, loaded %d)" % [rifle_stock, inv.reserve[Arsenal.Ammo.RIFLE], inv.loaded[game.CARBINE]])

	await check_burst_fire()
	await check_uzi_on_street()
	await check_carbine_on_street()
	await check_ak_on_street()
	await check_shotgun_on_street()


func check_burst_fire() -> void:
	game.arsenal.carry(game.UZI)
	game._equip(game.UZI)
	game.touch.aim_finger = 1
	game.touch.aim_direction = Vector2.RIGHT
	await frames(20)
	var gun := Arsenal.UZI
	var magazine := game.arsenal.loaded[gun]
	var stages: Array[Image] = []
	await capture_reticle(stages)
	check(game._spread_angle() == 0 and game.aim_cursor.arm_offset == 0, "Rested burst is precise")
	game._touch_fire()
	var first := game._spread_angle()
	game._touch_fire()
	check(first > 0 and game._spread_angle() == first and game.arsenal.loaded[gun] == magazine-1, "Rejected shots do not widen spread")
	game.touch.firing = true
	for tick in 60:
		await physics_frame
		if is_equal_approx(game._spread_angle(), deg_to_rad(7.0)) and game.aim_cursor.arm_offset > 0:
			break
	game.touch.firing = false
	check(is_equal_approx(game._spread_angle(), deg_to_rad(7.0)) and game.aim_cursor.arm_offset > 0, "Holding fire reaches the Uzi cone and opens the reticle")
	await capture_reticle(stages)
	await frames(40)
	check(game._spread_angle() == 0 and game.aim_cursor.arm_offset == 0, "Stopping fire restores first-shot accuracy and closes the reticle")
	await capture_reticle(stages)
	if stages.size() == 3:
		var tile := stages[0].get_size()
		var strip := Image.create_empty(tile.x * 3, tile.y, false, stages[0].get_format())
		for i in stages.size():
			strip.blit_rect(stages[i], Rect2i(Vector2i.ZERO,tile), Vector2i(i*tile.x,0))
		check(strip.save_png(ART + "burst_reticle.png") == OK, "Save three native reticle states")
	game.touch.aim_direction = Vector2.ZERO
	game.touch.aim_finger = -1


func check_uzi_on_street() -> void:
	var inv := game.arsenal
	var funds := inv.wallet.balance
	var origin := game.player.global_position
	for i in 3:
		inv.loaded[Arsenal.UZI] = 2
		inv.reserve[Arsenal.Ammo.SMG] = 40
		for slot in Uzi.SLOT_NAMES.size():
			check(inv.install(slot*3+i,true,Arsenal.UZI), "Refit owned Uzi variant")
		game.touch.aim_direction = Vector2.RIGHT
		await frames(5)
		var cap: int = [18,32,24][i]
		var reload_time: float = [0.88,1.40,0.98][i]
		var speed: float = [1.0,0.95,0.92][i]
		var spread: float = [4.41,3.71,5.11][i]
		check(game._capacity[Arsenal.UZI] == cap and is_equal_approx(game._uzi.reload,reload_time), "Actual Uzi capacity and reload timing")
		check(is_equal_approx(game.camera.aim_lead_scale,[1.0,1.15,1.22][i]),"Uzi optic changes live aim lead")
		game.touch.move_finger = 0
		game.touch.movement = Vector2.RIGHT * 0.5
		game._move_player(1.0/60.0)
		check(absf(game.player.velocity.x - game.walk_speed * 0.5 * speed) < 0.05,"Installed parts scale aiming movement")
		motion(Vector2.ZERO)
		game.player.global_position = origin
		if "--capture" in OS.get_cmdline_user_args():
			await capture_facings("uzi_set_%d" % (i+1))
		game.touch.aim_direction = Vector2.RIGHT
		await frames(15)
		game._touch_fire()
		check(is_equal_approx(rad_to_deg(game._spread_angle()),game.BURST_PER_SHOT*spread),"Uzi combat cone uses installed parts")
		game._start_reload()
		check(is_equal_approx(game._reload_sound.pitch_scale, game.UZI_RELOAD_DURATION/reload_time), "Reload sound follows installed duration")
		await frames(roundi(0.23*reload_time*60))
		check(game._uzi_view.detached and game.reload_magazine.visible and game.reload_magazine.texture == game.UZI_MAGAZINES[i+1], "Matching removed magazine in left hand")
		await capture("uzi_reload_%d" % (i+1))
		await frames(floori(0.70*reload_time*60))
		check(game._reload != null, "Reload continues through return of the left hand")
		await frames(ceili(0.12*reload_time*60))
		check(not game._reload and not game._uzi_view.detached and inv.loaded[Arsenal.UZI]==cap and inv.reserve[Arsenal.Ammo.SMG]==41-cap,"Installed magazine seats and balances reserve")
	check(inv.wallet.balance == funds, "Owned Uzi parts refit free")
	game.touch.aim_direction = Vector2.ZERO


func capture_reticle(stages: Array[Image]) -> void:
	if "--capture" not in OS.get_cmdline_user_args():
		return
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size() == Vector2i(2304,1280), "Native burst capture")
	var center := Vector2i(root.get_final_transform() * game.aim_cursor.get_global_transform_with_canvas().origin)
	stages.append(shot.get_region(Rect2i(center - Vector2i(96,96),Vector2i(192,192))))


func check_revolver_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var pistol_mask := inv.fitted
	var pistol_paid := inv.purchased_parts
	inv.wallet.collect(1800)
	press(menu.switch_gun)
	check(menu.gun == Arsenal.REVOLVER and menu.title.text == "左轮改装", "Owned revolver opens its own workbench")
	var cards: Image
	if "--capture" in OS.get_cmdline_user_args() or "--revolver-art" in OS.get_cmdline_user_args():
		press(menu.secondary)
		await capture("revolver_factory_counter")
		check(menu.preview.parts == 0 and is_equal_approx(menu.preview.pitch, 0.5), "Factory revolver shares the native counter pitch")
		press(menu.secondary)
		cards = Image.create_empty(3*536+8,528,false,Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for i in Rev.PARTS.size():
		var part: Dictionary = Rev.PARTS[i]
		menu.rows[part.slot].pressed.emit()
		var button := menu.variant_buttons[i - int(Rev.FIRST[part.slot])]
		press(button)
		check(menu.preview.parts == Arsenal.with_part(inv.revolver_fitted,i,true,Rev.PARTS), "Preview replaces the matching revolver part")
		if cards:
			await capture_series_card(cards,i,menu.rows[part.slot],button,400)
		var funds := inv.wallet.balance
		if i == Rev.Part.FIVE:
			inv.loaded[Arsenal.REVOLVER] = 7
			menu.rows[part.slot].pressed.emit()
			press(button)
			check(menu.confirm.disabled and not inv.install(i,true,Arsenal.REVOLVER) and inv.wallet.balance == funds, "Full reserve blocks paid 7-to-5 change atomically")
			inv.reserve[Arsenal.Ammo.REVOLVER] = 98
			menu.rows[part.slot].pressed.emit()
			press(button)
		press(menu.confirm)
		check(inv.wallet.balance == funds-int(part.price) and Arsenal.slot_part(inv.revolver_fitted,part.slot,Rev.PARTS) == i, "Buy only selected revolver variant")
		if i == Rev.Part.FIVE:
			check(inv.loaded[Arsenal.REVOLVER] == 5 and inv.reserve[Arsenal.Ammo.REVOLVER] == 100,"Two surplus rounds returned")
		if i == Rev.Part.DISC:
			await capture("revolver_counter")
	if cards:
		check(cards.save_png(ART+"revolver_catalogue.png") == OK,"Save revolver counter cards")
		for part: int in [Rev.Part.LONG, Rev.Part.SEVEN, Rev.Part.WALNUT]:
			var slot: int = Rev.PARTS[part].slot
			press(menu.rows[slot])
			press(menu.variant_buttons[part - Rev.FIRST[slot]])
			press(menu.confirm)
		press(menu.rows[Rev.Slot.LOADER])
		await capture("revolver_long_counter")
		check(is_equal_approx(menu.preview.pitch, 0.5), "Longest revolver preview keeps the factory pitch")
		for part: int in [Rev.Part.BULL, Rev.Part.FLUTED, Rev.Part.ROUND]:
			check(inv.install(part, true, Arsenal.REVOLVER), "Restore purchased revolver loadout")
	check(inv.fitted == pistol_mask and inv.purchased_parts == pistol_paid,"Pistol purchases remain independent")
	press(menu.switch_gun)
	await check_uzi_counter(menu)
	press(menu.switch_gun)
	await check_carbine_counter(menu)
	press(menu.switch_gun)
	await check_ak_counter(menu)
	press(menu.switch_gun)
	await check_shotgun_counter(menu)
	press(menu.switch_gun)
	await check_scoped_counter(menu)
	press(menu.switch_gun)
	check(menu.gun == Arsenal.PISTOL and not menu.preview.uzi and not menu.preview.revolver, "Switch back to pistol")


func check_scoped_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var gun := Arsenal.SNIPER
	var ammo := Arsenal.Ammo.RIFLE
	var data := Arsenal.SniperParts.PARTS
	var art := "--sniper-art" in OS.get_cmdline_user_args()
	var cards: Image
	check(menu.gun == gun and menu.preview.sniper, "Enter scoped rifle workbench")
	inv.wallet.collect(2000)
	if art:
		press(menu.secondary)
		await capture("sniper_factory_counter")
		cards = Image.create_empty(3*536+8,6*104+8,false,Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for i in data.size():
		var part: Dictionary = data[i]
		press(menu.rows[part.slot])
		press(menu.variant_buttons[i%3])
		check(menu.preview.parts == Arsenal.with_part(inv.sniper_fitted,i,true,data),"Preview "+part.name)
		if cards:
			await capture_series_card(cards,i,menu.rows[part.slot],menu.variant_buttons[i%3],400)
		if i == 9:
			inv.loaded[gun] = 5
			inv.reserve[ammo] = 300
			press(menu.variant_buttons[0])
			var cash := inv.wallet.balance
			check(menu.confirm.disabled and not inv.install(i,true,gun) and inv.wallet.balance==cash,"Full shared reserve blocks short magazine without charge")
			inv.reserve[ammo] = 298
			press(menu.variant_buttons[0])
		var before := inv.wallet.balance
		press(menu.confirm)
		check(Arsenal.has_part(inv.sniper_purchased,i) and Arsenal.has_part(inv.sniper_fitted,i) and inv.wallet.balance==before-part.price,"Buy "+part.name)
		if i==9:
			check(inv.loaded[gun]==3 and inv.reserve[ammo]==300,"Return displaced rifle rounds")
	check(inv.sniper_purchased==(1<<18)-1,"All eighteen scoped parts owned")
	var budget := inv.wallet.balance
	for i in [1,4,7,10,13,17]:
		inv.install(i,true,gun)
	press(menu.rows[0])
	check(inv.wallet.balance==budget,"Paid scoped refits are free")
	if cards:
		check(cards.save_png(ART+"sniper_catalogue.png")==OK,"Native scoped part cards")
		await capture("sniper_long_counter")
		check(is_equal_approx(menu.preview.pitch,0.5),"Long scope stays at shared native pitch")
		press(menu.rows[4])
		await capture("sniper_glass_counter")


func capture_pistol_catalogue(menu: Menu) -> void:
	var cards := Image.create_empty(536*3+8, 104*9+8, false, Image.FORMAT_RGB8)
	cards.fill(Color("#242f2b"))
	for part in Arsenal.PARTS.size():
		var slot: int = Arsenal.PARTS[part].slot
		press(menu.rows[slot])
		var option := menu.variant_buttons[Arsenal.options_for_slot(slot).find(part)]
		press(option)
		await capture_series_card(cards, part, menu.rows[slot], option, 400)
	check(cards.save_png(ART + "pistol_catalogue.png") == OK, "Save all 25 pistol parts")
	press(menu.rows[Arsenal.Slot.OPTIC])


func pistol_capture() -> bool:
	var args := OS.get_cmdline_user_args()
	return "--capture" in args or "--pistol-art" in args


func density_capture() -> bool:
	return "--counter-density" in OS.get_cmdline_user_args()


func carbine_capture() -> bool:
	var args := OS.get_cmdline_user_args()
	return "--capture" in args or "--carbine-art" in args


func check_carbine_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var gun := Arsenal.CARBINE
	var ammo := Arsenal.Ammo.RIFLE
	var other_masks := [inv.fitted, inv.revolver_fitted, inv.uzi_fitted]
	check(menu.gun == gun and menu.preview.carbine and menu.rows[5].visible, "Carbine has six slots on the workbench")
	inv.wallet.collect(2100)
	if carbine_capture() or density_capture():
		press(menu.secondary)
		await capture("carbine_factory_counter")
		press(menu.secondary)
	var cards: Image
	if carbine_capture():
		cards = Image.create_empty(3*536+8,6*104+8,false,Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for part in Carbine.PARTS.size():
		var item: Dictionary = Carbine.PARTS[part]
		menu.rows[item.slot].pressed.emit()
		var button := menu.variant_buttons[part%3]
		press(button)
		check(menu.preview.parts == Arsenal.with_part(inv.carbine_fitted,part,true,Carbine.PARTS), "Carbine previews the selected variant")
		if cards:
			await capture_series_card(cards,part,menu.rows[item.slot],button,400)
		if part == Carbine.Part.SHORT_MAG:
			check(menu.confirm.disabled and not inv.install(part,true,gun), "Short carbine mag respects shared rifle reserve")
			inv.reserve[ammo] = 295
			press(button)
		var cash := inv.wallet.balance
		if item.slot == Carbine.Slot.FINISH:
			check(Carbine.stats(1<<part) == Carbine.stats(0), "Receiver finish is cosmetic")
		press(menu.confirm)
		check(Arsenal.has_part(inv.carbine_fitted,part) and inv.wallet.balance == cash-item.price, "Buy and install " + item.name)
		if part == Carbine.Part.RIDGE:
			await capture("carbine_counter")
	if cards:
		check(cards.save_png(ART+"carbine_catalogue.png") == OK,"Save 18 carbine cards")
	menu.rows[Carbine.Slot.MAGAZINE].pressed.emit()
	press(menu.variant_buttons[1])
	press(menu.confirm)
	if density_capture():
		for part in [Carbine.Part.WALNUT, Carbine.Part.LONG_BARREL]:
			press(menu.rows[Carbine.PARTS[part].slot])
			press(menu.variant_buttons[part % 3])
			press(menu.confirm)
		check(is_equal_approx(menu.preview.pitch, 0.5), "Carbine shares the pistol's native pitch")
		await capture("carbine_long_counter")
		press(menu.rows[Carbine.Slot.MAGAZINE])
	inv.loaded[gun] = 24
	var before := inv.wallet.balance
	press(menu.variant_buttons[0])
	check(menu.confirm.disabled and not inv.install(Carbine.Part.SHORT_MAG,true,gun) and inv.loaded[gun]==24 and inv.wallet.balance==before,"Full reserve blocks 24-to-10 refit atomically")
	inv.reserve[ammo] = 286
	press(menu.variant_buttons[0])
	press(menu.confirm)
	check(inv.loaded[gun]==10 and inv.reserve[ammo]==300 and inv.wallet.balance==before,"14 excess rounds enter the AK and carbine shared pool")
	for slot in Carbine.SLOT_NAMES.size():
		menu.rows[slot].pressed.emit()
		press(menu.secondary)
		press(menu.confirm)
	check(inv.carbine_fitted==0 and other_masks==[inv.fitted,inv.revolver_fitted,inv.uzi_fitted],"Factory restore and independent ownership")


func check_carbine_on_street() -> void:
	var gun := Arsenal.CARBINE
	var inv := game.arsenal
	var ammo := Arsenal.Ammo.RIFLE
	var cash := inv.wallet.balance
	var origin := game.player.global_position
	game.arsenal.carry(gun)
	game._equip(gun)
	if carbine_capture():
		await capture_facings("carbine_factory_facings", Vector2i(288,304))
	for i in 3:
		inv.loaded[gun] = 3
		inv.reserve[ammo] = 40
		for slot in Carbine.SLOT_NAMES.size():
			check(inv.install(slot*3+i,true,gun),"Equip owned carbine part")
		var duration: float = [1.06,1.66,1.18][i]
		var capacity: int = [10,24,15][i]
		game.touch.aim_direction = Vector2.RIGHT
		await frames(30)
		game.aim_at(game._aim_target())
		var palm: Vector2 = game.player.to_local(game.sidearm.to_global(Vector2([36,45,41][i]-20,-4)))
		check(game.player.hands[CharacterRig.Hand.LEFT].position.distance_to(palm) < 1,"Fore-end and support hand meet")
		check(game.muzzle.position == Vector2([58,75,64][i]-20,-7) and game._capacity[gun]==capacity,"Flash socket and capacity match selected geometry")
		check(is_equal_approx(game.camera.aim_lead_scale,[1.0,1.15,1.25][i]),"Carbine scope changes camera lead")
		game.touch.move_finger = 0
		game.touch.movement = Vector2.RIGHT * 0.5
		game._move_player(1.0/60.0)
		check(absf(game.player.velocity.x-game.walk_speed*0.5*[1.15,0.92,0.98][i])<0.05,"Carbine aim movement")
		motion(Vector2.ZERO)
		game.player.global_position = origin
		if carbine_capture():
			await capture_facings("carbine_set_%d" % (i+1), Vector2i(288,304))
		game.touch.aim_direction = Vector2.RIGHT
		await frames(20)
		game._touch_fire()
		check(is_equal_approx(game._shot_cooldown[gun],[0.20,0.26,0.25][i]) and inv.loaded[gun]==2,"Carbine actual shot cadence")
		check(is_equal_approx(rad_to_deg(game._spread_angle()),game.BURST_PER_SHOT*[4.0,2.6,3.3][i]),"Carbine burst uses selected parts")
		game._start_reload()
		check(is_equal_approx(game._reload_sound.pitch_scale,game.RELOAD_DURATION/duration),"Sound tracks animated carbine reload")
		await frames(roundi(duration*60*0.25))
		check(game._carbine_view.detached and game.reload_magazine.visible and game.reload_magazine.texture==game.CARBINE_MAGAZINES[i+1],"Removed carbine magazine matches installed variant")
		await capture("carbine_reload_%d" % (i+1))
		await frames(floori(duration*60*0.66))
		check(game._reload != null,"Reload hand still returning before advertised duration")
		await frames(ceili(duration*60*0.14))
		check(not game._reload and not game._carbine_view.detached and inv.loaded[gun]==capacity and inv.reserve[ammo]==42-capacity,"Reload seats the paid-for carbine capacity")
		game._burst[gun] = 1.0
		game._shot_cooldown[gun] = 0.0
		game._process(0.08)
		check(is_equal_approx(game._burst[gun],0.75 if i==2 else 0.8),"Wrap recovers the actual aim cone 25 percent faster")
		game._burst.erase(gun)
	check(inv.wallet.balance==cash,"Owned carbine parts refit for free")
	game.touch.aim_direction = Vector2.ZERO


func shotgun_capture() -> bool:
	return "--shotgun-art" in OS.get_cmdline_user_args() or "--capture" in OS.get_cmdline_user_args()


func check_shotgun_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var gun := Arsenal.SHOTGUN
	var ammo := Arsenal.Ammo.SHELL
	var other_masks := [inv.fitted,inv.revolver_fitted,inv.uzi_fitted,inv.carbine_fitted,inv.ak_fitted]
	check(menu.gun==gun and menu.preview.shotgun and menu.rows[5].visible,"Shotgun opens six independent slots")
	inv.wallet.collect(1850)
	var cards: Image
	if shotgun_capture():
		press(menu.secondary)
		await capture("shotgun_factory_counter")
		check(menu.preview.parts==0 and is_equal_approx(menu.preview.pitch,0.5),"Factory shotgun at shared native pitch")
		cards = Image.create_empty(3*536+8,6*104+8,false,Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for i in ShellParts.PARTS.size():
		var part: Dictionary = ShellParts.PARTS[i]
		press(menu.rows[part.slot])
		var option := menu.variant_buttons[i%3]
		press(option)
		check(menu.preview.parts == Arsenal.with_part(inv.shotgun_fitted,i,true,ShellParts.PARTS),"Preview shotgun part " + part.name)
		if cards:
			await capture_series_card(cards,i,menu.rows[part.slot],option,400)
		if i == ShellParts.Part.SHORT_TUBE:
			check(menu.confirm.disabled and not inv.install(i,true,gun),"Full shell reserve blocks first short tube purchase")
			inv.reserve[ammo] = 98
			press(option)
		var balance := inv.wallet.balance
		press(menu.confirm)
		check(Arsenal.has_part(inv.shotgun_fitted,i) and inv.wallet.balance==balance-part.price,"Buy and fit " + part.name)
		if i==ShellParts.Part.INDICATOR:
			var states: Image
			if cards:
				states = Image.create_empty(4*144,64,false,Image.FORMAT_RGB8)
			for state in [1,0,3,2]:
				press(menu.indicator_state)
				check(menu.preview.preview_rounds==state and inv.loaded[gun]==4,"Counter previews indicator independently of live rounds")
				if states:
					await RenderingServer.frame_post_draw
					var shot := root.get_texture().get_image()
					shot.convert(Image.FORMAT_RGB8)
					var preview := menu.preview
					var origin := (preview.size*0.5-preview.ShotgunView.Layout.PREVIEW_BOUNDS.get_center()*preview.pitch).round()
					var center := Vector2i(root.get_final_transform()*preview.get_global_transform()*(origin+Vector2(288,106)*preview.pitch))
					states.blit_rect(shot,Rect2i(center-Vector2i(72,32),Vector2i(144,64)),Vector2i(144*state,0))
			if states:
				check(states.save_png(ART+"shotgun_indicator.png")==OK,"Native level II indicator at zero, one, two and three rounds")
	for i in [ShellParts.Part.LONG_TUBE,ShellParts.Part.PALM,ShellParts.Part.CANVAS]:
		press(menu.rows[ShellParts.PARTS[i].slot])
		press(menu.variant_buttons[i%3])
		press(menu.confirm)
	if cards:
		check(cards.save_png(ART+"shotgun_catalogue.png")==OK,"Capture 18 shotgun icons")
		await capture("shotgun_long_counter")
	inv.loaded[gun] = 8
	inv.reserve[ammo] = 98
	press(menu.rows[ShellParts.Slot.TUBE])
	press(menu.variant_buttons[0])
	var cash := inv.wallet.balance
	check(menu.confirm.disabled and not inv.install(ShellParts.Part.SHORT_TUBE,true,gun) and inv.wallet.balance==cash and inv.loaded[gun]==8 and inv.reserve[ammo]==98,"8 to 4 cannot overflow a 98-shell reserve")
	inv.reserve[ammo]=96
	press(menu.variant_buttons[0])
	press(menu.confirm)
	check(inv.loaded[gun]==4 and inv.reserve[ammo]==100 and inv.wallet.balance==cash,"Paid tube refit conserves four shells")
	for slot in ShellParts.SLOT_NAMES.size():
		press(menu.rows[slot])
		press(menu.secondary)
		press(menu.confirm)
	check(inv.shotgun_fitted==0 and other_masks==[inv.fitted,inv.revolver_fitted,inv.uzi_fitted,inv.carbine_fitted,inv.ak_fitted],"Factory restore does not affect other loadouts")


func shotgun_pose_card(strip: Image, row: int, col: int) -> void:
	if not strip:
		return
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size()==Vector2i(2304,1280),"Shotgun animation captured at native window size")
	shot.convert(Image.FORMAT_RGB8)
	var center := Vector2i(root.get_final_transform()*game.player.get_global_transform_with_canvas().origin)
	var tile := Vector2i(256,216)
	strip.blit_rect(shot,Rect2i(center-Vector2i(tile.x/2,145),tile),Vector2i(col*tile.x,row*tile.y))


func check_pump_contact(context: String) -> void:
	var contact := game.player.to_local(game.sidearm.to_global(game.pump.position))
	check(game.player.hands[CharacterRig.Hand.LEFT].position.distance_to(contact)<1,context)


func check_shotgun_on_street() -> void:
	var inv := game.arsenal
	var gun := Arsenal.SHOTGUN
	var ammo := Arsenal.Ammo.SHELL
	var cash := inv.wallet.balance
	game.arsenal.carry(gun)
	game._equip(gun)
	game.touch.aim_direction = Vector2.RIGHT
	await frames(20)
	var strip: Image
	if shotgun_capture():
		strip = Image.create_empty(6*256,3*216,false,Image.FORMAT_RGB8)
	# Step the same live process and Tween to inspect both sides of each event.
	game.set_process(false)
	for i in 3:
		inv.loaded[gun]=3
		inv.reserve[ammo]=12
		for slot in ShellParts.SLOT_NAMES.size():
			check(inv.install(slot*3+i,true,gun),"Refit paid shotgun part")
		var duration: float = [0.56,0.70,0.64][i]
		var cap: int = [4,8,6][i]
		var expected_spread: float = [3.5,1.3,2.7][i]
		check(game._capacity[gun]==cap and is_equal_approx(game._shotgun.spread_deg,expected_spread),"Fitted shotgun capacity and extra burst spread")
		check(is_equal_approx(game._shotgun.move,[1.13,0.87,1.01][i]),"Shotgun aimed speed composes")
		game.touch.aim_direction = Vector2.RIGHT
		game._process(0.01)
		game.aim_at(game._aim_target())
		check(is_equal_approx(game.camera.aim_lead_scale,[1.0,1.0,1.15][i]),"Fitted sight controls camera")
		check_pump_contact("Palm sits on forward pump")
		await shotgun_pose_card(strip,i,0)
		game.set_process(true)
		game._try_fire(game._aim_target())
		check(is_equal_approx(ShellParts.CYCLE/game.shotgun_cycle.pitch_scale,duration) and is_equal_approx(game._shot_cooldown[gun],duration),"Pump sound and live cycle follow variant")
		var reached_rear := false
		for tick in 90:
			await process_frame
			check_pump_contact("Left palm follows the pump throughout the live stroke")
			if not reached_rear and game.pump.position==game._pump_contact()-Vector2(game.PUMP_TRAVEL,0):
				reached_rear = true
				await shotgun_pose_card(strip,i,1)
			if game._shot_cooldown[gun]<=0:
				break
		check(reached_rear and game._shot_cooldown[gun]<=0,"Pump traverses both stops within its cycle")
		game.set_process(false)
		check(game.pump.position==game._pump_contact(),"Pump returns to forward stop")
		check_pump_contact("Palm returns with pump")
		await shotgun_pose_card(strip,i,2)
		game._burst[gun]=1.0
		game._process(0.08)
		check(is_equal_approx(game._burst[gun],1.0-0.2*[1.0,1.0,1.28][i]),"Shotgun scatter recovers independently of pellet fan")
		game._burst.erase(gun)
		inv.loaded[gun]=0
		inv.reserve[ammo]=3
		game._update_ammo(false)
		game._start_reload()
		var sequence := game._reload
		sequence.pause()
		sequence.custom_step(0.231)
		if i==0:
			var pickup := game.player.to_local(game.sidearm.to_global(ShellParts.LEATHER_PICKUP-game.SHOTGUN_GRIP))
			check(game.player.hands[CharacterRig.Hand.LEFT].position.distance_to(pickup)<1,"Empty-start first shell comes from visible leather loop")
		await shotgun_pose_card(strip,i,3)
		for n in 3:
			var per_shell: float = [0.54 if n==0 else 0.70,0.58 if n==2 else 0.70,0.70][i]
			var seat := per_shell*game.SHELL_SEAT/game.SHELL_TIME
			var carry := per_shell*0.32/game.SHELL_TIME
			sequence.custom_step(carry)
			if n==0:
				check(game.live_shell.visible and (i!=0 or game._shotgun_view.loop_empty),"Live round follows independent fingers")
				await shotgun_pose_card(strip,i,4)
			sequence.custom_step(seat-carry-0.018)
			check(inv.loaded[gun]==n and inv.reserve[ammo]==3-n,"Shell is not credited before seat")
			sequence.custom_step(0.034)
			check(inv.loaded[gun]==n+1 and inv.reserve[ammo]==2-n,"Exactly one shell transfers at seat")
			check(is_equal_approx(game.shotgun_shell.pitch_scale,game.SHELL_TIME/per_shell),"Click follows per-shell timing")
			if i==2:
				check(game._shotgun_view.indicator==mini(n+1,2),"Indicator advances from empty to brass to normal")
			sequence.custom_step(per_shell-seat-0.016)
		sequence.custom_step(0.212)
		check(not game._reload and not game.live_shell.visible and not game.loading_gate.visible,"Rolled-out shotgun clears temporary layers")
		check_pump_contact("Left hand returns to fitted pump after reload")
		await shotgun_pose_card(strip,i,5)
		# Fire during a fresh partial reload; restarting must discard the insert index.
		inv.reserve[ammo]=4
		game._start_reload()
		game._reload.pause()
		game._reload.custom_step(0.28 + (1.40 if i==1 else 0.0))
		var seated_before: int = 5 if i==1 else 3
		var reserve_before: int = 2 if i==1 else 4
		check(inv.loaded[gun]==seated_before and inv.reserve[ammo]==reserve_before,"Canvas reaches its third insert before interruption")
		game._try_fire(game._aim_target())
		check(not game._reload and inv.loaded[gun]==seated_before-1 and inv.reserve[ammo]==reserve_before,"Interrupt spends only a seated shell")
		game._process(duration+0.01)
		game._start_reload()
		game._reload.pause()
		game._reload.custom_step(0.23+0.45)
		check(inv.loaded[gun]==seated_before-1,"Restart and nonempty leather both use ordinary first shell timing")
		game._end_reload()
		if shotgun_capture():
			game.set_process(true)
			await capture_facings("shotgun_set_%d" % (i+1),Vector2i(320,320))
			game.set_process(false)
	check(inv.wallet.balance==cash,"Paid shotgun swaps have no further cost")
	if strip:
		check(strip.save_png(ART+"shotgun_hand_cycle.png")==OK,"Save live pump and per-shell hand sequence")
	game.set_process(true)
	game.touch.aim_direction=Vector2.ZERO


func ak_capture() -> bool:
	return "--ak-art" in OS.get_cmdline_user_args() or "--capture" in OS.get_cmdline_user_args()


func check_ak_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var gun := Arsenal.AK47
	var ammo := Arsenal.Ammo.RIFLE
	var other_masks := [inv.fitted, inv.revolver_fitted, inv.uzi_fitted, inv.carbine_fitted]
	check(menu.gun == gun and menu.preview.ak and menu.rows[5].visible, "AK opens six workbench slots")
	inv.wallet.collect(2200)
	var cards: Image
	if ak_capture():
		press(menu.secondary)
		await capture("ak_factory_counter")
		check(menu.preview.parts == 0 and is_equal_approx(menu.preview.pitch, 0.5), "AK shares native pitch")
		cards = Image.create_empty(3*536+8, 6*104+8, false, Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for part in Ak.PARTS.size():
		var item: Dictionary = Ak.PARTS[part]
		press(menu.rows[item.slot])
		var option := menu.variant_buttons[part%3]
		press(option)
		check(menu.preview.parts == Arsenal.with_part(inv.ak_fitted, part, true, Ak.PARTS), "AK previews selected part")
		if cards:
			await capture_series_card(cards, part, menu.rows[item.slot], option, 400)
		if part == Ak.Part.SHORT:
			check(menu.confirm.disabled and not inv.install(part, true, gun), "AK short magazine respects reserve limit")
			inv.reserve[ammo] = 290
			press(option)
		var cash := inv.wallet.balance
		press(menu.confirm)
		check(Arsenal.has_part(inv.ak_fitted, part) and inv.wallet.balance == cash-item.price, "Buy " + item.name)
		if item.slot == Ak.Slot.FINISH:
			check(Ak.stats(1<<part) == Ak.stats(0), "AK receiver finish is cosmetic")
	if cards:
		check(cards.save_png(ART+"ak_catalogue.png") == OK, "Save 18 AK icons and captions")
		await capture("ak_counter")
	press(menu.rows[Ak.Slot.MAGAZINE])
	press(menu.variant_buttons[1])
	press(menu.confirm)
	await capture("ak_long_counter")
	inv.loaded[gun] = 40
	var before := inv.wallet.balance
	press(menu.variant_buttons[0])
	check(menu.confirm.disabled and not inv.install(Ak.Part.SHORT, true, gun) and inv.loaded[gun]==40 and inv.wallet.balance==before, "Blocked AK refit preserves cash and ammunition")
	inv.reserve[ammo] = 280
	press(menu.variant_buttons[0])
	press(menu.confirm)
	check(inv.loaded[gun]==20 and inv.reserve[ammo]==300 and inv.wallet.balance==before, "40 to 20 transfers twenty rounds without billing")
	for slot in Ak.SLOT_NAMES.size():
		press(menu.rows[slot])
		press(menu.secondary)
		press(menu.confirm)
	check(inv.ak_fitted==0 and other_masks==[inv.fitted, inv.revolver_fitted, inv.uzi_fitted, inv.carbine_fitted], "Restore AK factory parts independently")


func check_ak_on_street() -> void:
	var inv := game.arsenal
	var gun := Arsenal.AK47
	var ammo := Arsenal.Ammo.RIFLE
	var cash := inv.wallet.balance
	game.arsenal.carry(gun)
	game._equip(gun)
	for i in 3:
		inv.loaded[gun] = 3
		inv.reserve[ammo] = 55
		for slot in Ak.SLOT_NAMES.size():
			check(inv.install(slot*3+i, true, gun), "Refit owned AK part")
		var capacity: int = [20,40,30][i]
		var duration: float = [1.10,1.68,1.12][i]
		game.touch.aim_direction = Vector2.RIGHT
		await frames(30)
		game.aim_at(game._aim_target())
		var palm := game.player.to_local(game.sidearm.to_global(game._ak.support-Arsenal.RIFLE_ART[gun].grip))
		check(game.player.hands[CharacterRig.Hand.LEFT].position.distance_to(palm) < 1, "AK support hand touches fitted fore-end")
		check(is_equal_approx(game.camera.aim_lead_scale,[1.0,1.15,1.25][i]), "AK optic moves camera")
		game.touch.move_finger = 0
		game.touch.movement = Vector2.RIGHT*0.5
		game._move_player(1.0/60.0)
		check(absf(game.player.velocity.x-game.walk_speed*0.5*[1.18,0.90,0.98][i])<0.05, "AK aimed movement matches card")
		motion(Vector2.ZERO)
		if ak_capture():
			await capture_facings("ak_set_%d" % (i+1), Vector2i(320,320))
		game.touch.aim_direction = Vector2.RIGHT
		await frames(20)
		game._touch_fire()
		check(inv.loaded[gun]==2 and is_equal_approx(game._shot_cooldown[gun],0.15), "AK fires at factory cadence")
		check(is_equal_approx(rad_to_deg(game._spread_angle()),game.BURST_PER_SHOT*[6.0,4.6,6.0][i]), "AK shot uses composed burst cone")
		game._start_reload()
		check(is_equal_approx(game._reload_sound.pitch_scale,game.RELOAD_DURATION/duration), "AK reload uses fitted duration")
		await frames(roundi(duration*60*0.25))
		check(game._ak_view.detached and game.reload_magazine.visible and game.reload_magazine.texture==game.AK_MAGAZINES[i+1], "AK reload removes the fitted magazine")
		await capture("ak_reload_%d" % (i+1))
		await frames(ceili(duration*60*0.82))
		check(not game._reload and not game._ak_view.detached and inv.loaded[gun]==capacity and inv.reserve[ammo]==57-capacity, "AK reload seats and conserves ammunition")
		game._burst[gun] = 1.0
		game._shot_cooldown[gun] = 0.0
		game._process(0.08)
		check(is_equal_approx(game._burst[gun],1.0-0.2*[1.0,1.15,1.28][i]), "AK burst recovery applies after release")
		game._burst.erase(gun)
	check(inv.wallet.balance==cash, "All AK refits are free")
	game.touch.aim_direction = Vector2.ZERO


func check_uzi_counter(menu: Menu) -> void:
	var inv := game.arsenal
	var gun := Arsenal.UZI
	var kind := Arsenal.Ammo.SMG
	var old_pistol := inv.fitted
	var old_revolver := inv.revolver_fitted
	check(menu.gun == gun and menu.preview.uzi and not menu.rows[5].visible, "Owned Uzi opens five slots")
	inv.wallet.collect(1600)
	var cards: Image
	if "--capture" in OS.get_cmdline_user_args() or "--uzi-art" in OS.get_cmdline_user_args():
		press(menu.secondary)
		await capture("uzi_factory_counter")
		check(menu.preview.parts == 0 and is_equal_approx(menu.preview.pitch, 0.5), "Factory Uzi shares the native counter pitch")
		press(menu.secondary)
		cards = Image.create_empty(3*536+8,528,false,Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for i in Uzi.PARTS.size():
		var part: Dictionary = Uzi.PARTS[i]
		if part.slot == Uzi.Slot.FINISH:
			check(Uzi.stats(1 << i) == Uzi.stats(0), "Receiver finish is cosmetic")
		menu.rows[part.slot].pressed.emit()
		var button := menu.variant_buttons[i % 3]
		press(button)
		check(menu.preview.parts == Arsenal.with_part(inv.uzi_fitted,i,true,Uzi.PARTS), "Uzi preview matches selected variant")
		if cards:
			await capture_series_card(cards,i,menu.rows[part.slot],button,400)
		if i == Uzi.Part.SHORT:
			var before := inv.wallet.balance
			check(menu.confirm.disabled and not inv.install(i,true,gun) and before == inv.wallet.balance, "Full reserve blocks short magazine before billing")
			inv.reserve[kind] = 294
			menu.rows[part.slot].pressed.emit()
		var funds := inv.wallet.balance
		press(menu.confirm)
		check(inv.wallet.balance == funds-int(part.price) and Arsenal.has_part(inv.uzi_fitted,i),"Buy Uzi part " + part.name)
		if i == Uzi.Part.SHORT:
			check(inv.loaded[gun] == 18 and inv.reserve[kind] == 300, "Short magazine refunds six rounds")
		if i == Uzi.Part.RIDGE:
			await capture("uzi_counter")
	if cards:
		check(cards.save_png(ART+"uzi_catalogue.png")==OK,"Save native Uzi catalogue")
	menu.rows[Uzi.Slot.MAGAZINE].pressed.emit()
	press(menu.variant_buttons[1])
	press(menu.confirm)
	if cards:
		menu.rows[Uzi.Slot.STOCK].pressed.emit()
		press(menu.variant_buttons[1])
		press(menu.confirm)
		await capture("uzi_long_counter")
		menu.rows[Uzi.Slot.MAGAZINE].pressed.emit()
	inv.loaded[gun] = 32
	press(menu.variant_buttons[0])
	check(menu.confirm.disabled, "Full reserve blocks 32-to-18 refit")
	inv.reserve[kind] = 286
	press(menu.variant_buttons[0])
	var refit_balance := inv.wallet.balance
	press(menu.confirm)
	check(inv.loaded[gun] == 18 and inv.reserve[kind] == 300 and inv.wallet.balance == refit_balance, "32-to-18 returns fourteen rounds without charging")
	for slot in Uzi.SLOT_NAMES.size():
		menu.rows[slot].pressed.emit()
		press(menu.secondary)
		press(menu.confirm)
	check(inv.uzi_fitted == 0 and inv.fitted == old_pistol and inv.revolver_fitted == old_revolver,"Restore factory Uzi independently")


func check_revolver_on_street() -> void:
	var inv := game.arsenal
	var gun := Arsenal.REVOLVER
	var kind := Arsenal.Ammo.REVOLVER
	game.arsenal.carry(gun)
	game._equip(gun)
	var outfits := [
		[Rev.Part.SNUB,Rev.Part.SEVEN,Rev.Part.DOTS,Rev.Part.RACE,Rev.Part.WALNUT,Rev.Part.DISC],
		[Rev.Part.LONG,Rev.Part.FIVE,Rev.Part.AMBER,Rev.Part.PACED,Rev.Part.RUBBER,Rev.Part.STRIP],
		[Rev.Part.BULL,Rev.Part.FLUTED,Rev.Part.DOTS,Rev.Part.RACE,Rev.Part.ROUND,Rev.Part.DISC],
	]
	var cash := inv.wallet.balance
	for i in outfits.size():
		inv.loaded[gun] = 1
		inv.reserve[kind] = 8
		for part in outfits[i]:
			if not Arsenal.has_part(inv.revolver_fitted,part):
				check(inv.install(part,true,gun),"Reinstall owned revolver part")
		var r := game._revolver
		check(r.capacity == [7,5,6][i] and game.muzzle.position.x == [15,27,21][i], "Capacity and muzzle match drawing")
		check(r.damage == [29,35,32][i] and is_equal_approx(r.interval,[0.27,0.50,0.35][i]),"Live damage and cadence from composed set")
		check(is_equal_approx(r.spread_deg,[4.65,2.25,5.05][i]), "Live maximum burst half-angle")
		game.touch.aim_direction = Vector2.RIGHT
		await frames(35)
		check(is_equal_approx(game.camera.aim_lead_scale,1.15 if i==1 else 1.0),"Optic camera gain")
		if "--capture" in OS.get_cmdline_user_args():
			await capture_facings("revolver_set_%d" % (i+1))
		game.touch.aim_direction = Vector2.RIGHT
		await frames(15)
		game._try_fire(game._aim_target())
		check(inv.loaded[gun]==0 and is_equal_approx(game._shot_cooldown[gun],r.interval),"Revolver spends round at installed cadence")
		if i == 2:
			check(game._cylinder_view.gleam == 0, "Fluted cylinder catches light on fire")
			await frames(5)
			check(game._cylinder_view.gleam > 0, "Highlight travels across the flutes")
			await frames(6)
			check(game._cylinder_view.gleam == -1, "Cylinder highlight settles")
		game._start_reload()
		if i==1:
			await frames(16)
			check(game.reload_magazine.visible and inv.loaded[gun] == 0,"Strip appears before first batch")
			await capture("revolver_strip_reload")
			await frames(19)
			check(inv.loaded[gun]==2 and inv.reserve[kind]==6, "First pair seated after 0.46 seconds")
			game._try_fire(game._aim_target())
			check(not game._reload and inv.loaded[gun]==1 and inv.reserve[kind]==6, "Fire interrupts strip and keeps seated ammunition")
			await frames(35)
			inv.reserve[kind] = 3
			game._start_reload()
			await frames(60)
			check(not game._reload and inv.loaded[gun]==4 and inv.reserve[kind]==0,"Odd partial strip consumes last available round")
		else:
			await frames(roundi(r.reload*30))
			check(game._cylinder_view.openness > 0.5 and game.reload_magazine.visible,"Disc and open cylinder in reload")
			if i==0:
				await capture("revolver_disc_reload")
			await frames(ceili(r.reload*30)+5)
			check(not game._reload and inv.loaded[gun]==r.capacity and inv.reserve[kind]==8-int(r.capacity),"Disc seats rounds only once")
	game.touch.aim_direction = Vector2.ZERO
	check(inv.wallet.balance == cash,"Street refits do not charge again")


func check_series_catalogue(menu: Menu) -> void:
	var inv := game.arsenal
	inv.loaded[Arsenal.PISTOL] = 9
	var compare := [
		{"spread_deg":3.2}, {"reach":520,"spread_deg":5.5},
		{"capacity":12,"reload":0.70}, {"capacity":15,"reload":1.0,"spread_deg":4.3}, {"capacity":9,"reload":0.58,"spread_deg":4.5},
		{"noise":1.0,"spread_deg":2.8}, {"noise":0.55,"spread_deg":4.2}, {"interval":0.27,"spread_deg":2.8}, {"interval":0.13,"spread_deg":6.2},
		{"damage":20,"interval":0.20,"reload":1.02}, {"damage":24,"reach":408,"interval":0.26}, {"damage":24,"spread_deg":4.0,"interval":0.23},
		{"spread_deg":3.5,"reload":1.18}, {"spread_deg":5.5,"reload":0.92}, {"spread_deg":4.2},
	]
	var cards: Image
	if pistol_capture():
		cards = Image.create_empty(440*3+8, 104*5+8, false, Image.FORMAT_RGB8)
		cards.fill(Color("#242f2b"))
	for i in compare.size():
		var part := Arsenal.Part.RACE_SIGHT + i
		var slot: int = Arsenal.PARTS[part].slot
		var spec := Arsenal.pistol_stats(1 << part)
		for key in compare[i]:
			check(is_equal_approx(spec[key],compare[i][key]), "Listed individual stat %s / %s" % [part,key])
		menu.rows[slot].pressed.emit()
		var options := Arsenal.options_for_slot(slot)
		var button := menu.variant_buttons[options.find(part)]
		press(button)
		check(menu.selected == part and menu.preview.parts == Arsenal.with_part(inv.fitted,part,true), "Counter previews %s" % button.text)
		if cards:
			await capture_series_card(cards, i, menu.rows[slot], button)
		var funds := inv.wallet.balance
		press(menu.confirm)
		check(inv.wallet.balance == funds - int(Arsenal.PARTS[part].price) and Arsenal.slot_part(inv.fitted,slot) == part, "Purchased exact series part")
		if part == Arsenal.Part.WALNUT_GRIP:
			await capture("series_grip_counter")
	if cards:
		check(cards.save_png(ART + "series_catalogue.png") == OK, "Save fifteen native catalogue cards")
	for slot in Arsenal.SLOT_NAMES.size():
		menu.rows[slot].pressed.emit()
		if slot == Arsenal.Slot.GRIP:
			press(menu.secondary)
		else:
			press(menu.variant_buttons[0])
		press(menu.confirm)


func capture_series_card(cards: Image, index: int, row: Button, option: Button, caption_width := 304) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size() == Vector2i(2304,1280), "Native catalogue capture")
	shot.convert(Image.FORMAT_RGB8)
	var transform := root.get_final_transform()
	var slot_rect := transform * row.get_global_rect()
	var option_center := Vector2i(transform * option.get_global_rect().get_center())
	var tile := Vector2i(8 + (index % 3)*(136+caption_width), 8 + floori(index / 3.0)*104)
	cards.fill_rect(Rect2i(tile, Vector2i(128+caption_width,96)), shot.get_pixelv(option_center + Vector2i(0,35)))
	# Preserve the native menu icon and the caption from the selected variant.
	var icon := Rect2i(Vector2i(slot_rect.position.x + 24, slot_rect.get_center().y - 48), Vector2i(128,96))
	cards.blit_rect(shot,icon,tile)
	var label_width := mini(caption_width, roundi((transform * option.get_global_rect()).size.x)-4)
	cards.blit_rect(shot,Rect2i(option_center-Vector2i(label_width/2,40),Vector2i(label_width,80)),tile+Vector2i(128+(caption_width-label_width)/2,8))


func check_series_on_street() -> void:
	var inv := game.arsenal
	var outfits := [
		[Arsenal.Part.RACE_SIGHT,Arsenal.Part.FLUSH_MAG,Arsenal.Part.MUZZLE_RING,Arsenal.Part.PACED_TRIGGER,Arsenal.Part.LIGHT_SLIDE,Arsenal.Part.RUBBER_GRIP],
		[Arsenal.Part.HOODED_OPTIC,Arsenal.Part.FINGER_MAG,Arsenal.Part.POCKET_MUZZLE,Arsenal.Part.ANGLED_TRIGGER,Arsenal.Part.RIDGE_SLIDE,Arsenal.Part.SLIM_GRIP],
		[Arsenal.Part.RACE_SIGHT,Arsenal.Part.SHORT_MAG,Arsenal.Part.MUZZLE_RING,Arsenal.Part.PACED_TRIGGER,Arsenal.Part.SERVICE_SLIDE,Arsenal.Part.WALNUT_GRIP],
	]
	var mags := ["flush_magazine.png","finger_magazine.png","short_magazine.png"]
	var total := inv.wallet.balance
	for i in outfits.size():
		inv.loaded[Arsenal.PISTOL] = 0
		inv.reserve[Arsenal.Ammo.PISTOL] = 30
		for part in outfits[i]:
			check(inv.install(part,true), "Refit series loadout")
		check(game._pistol_view.parts == inv.fitted and Arsenal.DRAW_ORDER.all(func(slot): return game.PistolView.layer_for(inv.fitted, slot, false) >= game.PistolView.FIRST_VARIANT), "Six mounted layers")
		check(game.muzzle.position.x == (21 if i == 1 else 18), "Muzzle effect follows short variant")
		await frames(15)
		game._start_reload()
		var count: int = game._pistol.capacity
		check(game.reload_magazine.texture.resource_path.ends_with(mags[i]), "Detached art matches series magazine")
		await frames(ceili(float(game._pistol.reload)*60) + 8)
		check(not game._reload and inv.loaded[Arsenal.PISTOL] == count and inv.reserve[Arsenal.Ammo.PISTOL] == 30-count, "Reload seats exact rounds at configured speed")
		if pistol_capture():
			await capture_facings("series_loadout_%d" % (i+1))
			game.touch.aim_direction = Vector2.ZERO
	check(inv.wallet.balance == total, "Owned series refits are free")
	var quick := (1 << Arsenal.Part.SHORT_MAG) | (1 << Arsenal.Part.SLIM_GRIP) | (1 << Arsenal.Part.LIGHT_SLIDE) | (1 << Arsenal.Part.ANGLED_TRIGGER)
	var steady := (1 << Arsenal.Part.MUZZLE_RING) | (1 << Arsenal.Part.RUBBER_GRIP) | (1 << Arsenal.Part.PACED_TRIGGER)
	check(is_equal_approx(Arsenal.pistol_stats(quick).reload,0.45) and is_equal_approx(Arsenal.pistol_stats(quick).interval,0.11), "Mixed speed bonuses capped")
	check(is_equal_approx(Arsenal.pistol_stats(steady).spread_deg,0.8), "Minimum spread enforced")


func press(button: Button) -> void:
	check(not button.disabled, "Enabled action: "+button.text)
	button.pressed.emit()


func back() -> void:
	var cancel := InputEventAction.new()
	cancel.action = &"ui_cancel"
	cancel.pressed = true
	root.push_input(cancel, true)


func tap(point: Vector2) -> void:
	for down in [true,false]:
		var event := InputEventScreenTouch.new()
		event.index = 2
		event.position = point
		event.pressed = down
		root.push_input(event,true)


func capture_facings(label := "pistol_four_facings", tile := Vector2i(200,208)) -> void:
	var facings := [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]
	var strip := Image.create_empty(tile.x * facings.size(), tile.y, false, Image.FORMAT_RGB8)
	for i in facings.size():
		game.touch.aim_direction = facings[i]
		await frames(16)
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image()
		check(shot.get_size() == Vector2i(2304,1280), "Four facings captured at native resolution")
		var feet := Vector2i(root.get_final_transform() * game.player.get_global_transform_with_canvas().origin)
		shot.convert(Image.FORMAT_RGB8)
		strip.blit_rect(shot, Rect2i(feet - Vector2i(tile.x/2, tile.y/2+38), tile), Vector2i(tile.x*i,0))
	check(strip.save_png(ART + label + ".png") == OK, "Save native four-way street detail")


func capture(label: String) -> void:
	var pistol_art := label.begins_with("pistol_") or label.begins_with("series_")
	var revolver_art := "--revolver-art" in OS.get_cmdline_user_args() and label in ["revolver_counter", "revolver_factory_counter", "revolver_long_counter"]
	var density_art := density_capture() and label in ["pistol_factory_counter", "carbine_factory_counter", "carbine_counter", "carbine_long_counter"]
	var uzi_art := "--uzi-art" in OS.get_cmdline_user_args() and label in ["uzi_counter", "uzi_factory_counter", "uzi_long_counter"]
	var ak_art := label.begins_with("ak_") and ak_capture()
	var shotgun_art := label.begins_with("shotgun_") and shotgun_capture()
	var scoped_art := label.begins_with("sniper_") and "--sniper-art" in OS.get_cmdline_user_args()
	if not scoped_art and not shotgun_art and not ak_art and not uzi_art and not revolver_art and not density_art and "--capture" not in OS.get_cmdline_user_args() and not (pistol_art and pistol_capture()) and not (label.begins_with("carbine_") and carbine_capture()):
		return
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	if check(shot.get_size() == Vector2i(2304,1280), "Capture at native window resolution"):
		check(shot.save_png(ART+label+".png") == OK, "Capture " + label)

func run() -> void:
	game = load("res://world/IslandGame.tscn").instantiate()
	game.arsenal.ammo_upgrade_path = ""
	var wallet_path := "user://test_ridge_arms_shop_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]
	game.vehicle_registry.save_path = wallet_path
	root.add_child(game)
	current_scene = game
	# An officer hitting the player legitimately interrupts a reload. Isolate timed shop checks.
	game.get_node("Wanted").set_physics_process(false)
	await visit()
	game.queue_free()
	await process_frame
	await process_frame
	if not failed:
		print("RIDGE ARMS ownership, purchases, parts, touch, shared reserves, live fire and reload passed")
	if FileAccess.file_exists(wallet_path):
		DirAccess.remove_absolute(wallet_path)
	quit(int(failed))
