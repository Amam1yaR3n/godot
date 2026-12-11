extends SceneTree
## From the main island, check the actual store assigned to every marked location.
## -- --capture saves native frames. Optional store names limit the run to one batch.
const Game := preload("res://world/main_island/island_game.gd")
const PLACES := preload("res://world/main_island/map_places.tres")
const ART := "res://buildings/shop_fittings/retail/art/"
const STOCK := {
	"红公鸡炸鸡": ["红公鸡辣蜜全鸡桶"],
	"果园生鲜市场": ["果园精选礼篮"],
	"麦芯面包坊": ["拉米加烤肉午餐篮"],
	"阳光便利店": ["单支香烟", "一次性电子烟", "罐装拉格啤酒", "盐青柠运动饮料"],
	"旗鱼酒行": ["海岸红葡萄酒", "海港陈酿朗姆酒", "单支环标雪茄", "双环烈味雪茄"],
	"海湾杂货铺": ["单支香烟", "罐装拉格啤酒"],
	"鲜选超市": ["海岸红葡萄酒", "罐装拉格啤酒"],
	"单桅帆船酒馆": ["港湾生啤", "单杯海港朗姆酒"],
	"朱鹭俱乐部": ["朱鹭番石榴鸡尾酒", "海岸红葡萄酒", "单支环标雪茄", "双环烈味雪茄"],
}
var game: Game
var failed := false
var captured := {}
var consumed := {}
var capture := false
var checked_carry_out := false


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> bool:
	if not ok:
		failed = true
		push_error(message)
	return ok


func snapshot() -> Image:
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	check(shot.get_size() == Vector2i(2304, 1280), "Use the target game window")
	return shot


func tap_choice(shop: Game.FoodCounter, button: Button) -> void:
	# A reopened menu lays out its variable-height rows before calculating their scroll offsets.
	await process_frame
	shop.menu.scroll.ensure_control_visible(button)
	await process_frame
	var finger := InputEventScreenTouch.new()
	finger.position = button.get_global_rect().get_center()
	finger.index = 0
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)


func buy_and_use(shop: Game.FoodCounter, product: Game.FoodCounter.Product, button: Button) -> void:
	var cash := shop.wallet.balance
	# Let the menu settle before scrolling a newly created row into view.
	for tick in 14:
		await physics_frame
	if consumed.is_empty():
		shop.wallet.balance = 0
		await tap_choice(shop, button)
		check(shop.menu.visible and shop.held_item == null and shop.wallet.balance == 0, "Decline unpaid stock")
		shop.wallet.collect(cash)
	if capture and product.item_name in ["一次性电子烟", "单支环标雪茄"] and not captured.has(product.item_name):
		shop.menu.scroll.ensure_control_visible(button)
		var checkout := await snapshot()
		check(checkout.save_png(ART + shop.name + "_checkout.png") == OK, "Write checkout frame")
		captured[product.item_name] = true
	await tap_choice(shop, button)
	check(shop.held_item != null, "Touch selection " + product.item_name)
	button.pressed.emit()
	if not check(shop.held_item != null and shop.wallet.balance == cash - product.price, "Single purchase " + product.item_name):
		return
	var instance: WeakRef = weakref(shop.held_item)
	if capture and product.scene_file_path.contains("/retail/"):
		var strip := Image.create_empty(4 * 184, 180, false, Image.FORMAT_RGBA8)
		for direction in CharacterRig.Facing.values():
			shop.visitor.facing = direction
			shop.visitor.advance_walk(0)
			shop.held_item.advance_hold(shop.visitor, 0.0)
			var frame := await snapshot()
			var viewport_point := shop.visitor.get_global_transform_with_canvas().origin
			var feet := Vector2i(viewport_point * Vector2(frame.get_size()) / root.get_visible_rect().size)
			strip.blit_rect(frame, Rect2i(feet - Vector2i(92, 141), Vector2i(184, 180)), Vector2i(direction * 184, 0))
		check(strip.save_png(ART + product.scene_file_path.get_file().get_basename() + "_held.png") == OK, "Write held poses")
	for tick in 65:
		if shop.held_item:
			shop._interact()
		await physics_frame
	check(shop.held_item == null and instance.get_ref() == null, "Consume one unit " + product.item_name)
	consumed[product.item_name] = true


func carry_vape_to_street(shop: Game.FoodCounter) -> void:
	if not shop.menu.visible:
		shop._interact()
	for button: Button in shop.menu.choices.get_children():
		if button.text == "一次性电子烟":
			await tap_choice(shop, button)
			break
	if not check(shop.held_item != null, "Buy a unit to carry out"):
		game._show_street()
		return
	var unit: WeakRef = weakref(shop.held_item)
	shop.visitor.position = shop.exit_point - shop.exit_outward * 30
	shop._interact()
	await physics_frame
	shop._discard_item()
	shop._interact()
	check(shop.held_item == unit.get_ref(), "Pick up the same interrupted unit")
	game._show_street()
	check(game._held_item == unit.get_ref(), "Carry the paid unit through the doorway")
	game.player.position.y += 36
	for tick in 68:
		if game._held_item:
			var use := InputEventAction.new()
			use.action = &"interact_vehicle"
			use.pressed = true
			root.push_input(use, true)
		await physics_frame
	check(game._held_item == null and unit.get_ref() == null, "Single street use after dropping and carrying")
	checked_carry_out = true


func visit(index: int) -> void:
	var coords := PLACES.locations[index] as Vector3
	var at := Vector2(coords.x, coords.y)
	var brand: String = PLACES.place_names[index]
	game.player.global_position = at + Vector2(0, 22)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.get_node("SceneryChunks").update_view()
	var door: StorefrontDoor
	for tick in 90:
		await physics_frame
		for candidate: StorefrontDoor in get_nodes_in_group("enterable_doors"):
			if candidate.global_position.distance_to(at) < 10:
				door = candidate
				break
		if door:
			break
	if not check(door != null, brand + " missing entrance " + str(at)):
		return
	game._show_shop(door)
	var shop := game._shop as Game.FoodCounter
	if not check(shop != null, "No sales counter at " + str(at)):
		return
	await physics_frame
	if capture and not captured.has(door.interior_scene):
		var frame := await snapshot()
		check(frame.save_png(ART + door.interior_scene.get_file().get_basename() + "_in_game.png") == OK, "Write room frame")
		captured[door.interior_scene] = true
	shop.visitor.position = shop.register_area.get_center()
	for label: String in STOCK[brand]:
		if not shop.menu.visible:
			shop._interact()
		var sample: Game.FoodCounter.Product
		var count := 0
		for item in shop.menu.stock:
			if item.item_name == label:
				sample = item
				count += 1
		var button: Button
		for child: Button in shop.menu.choices.get_children():
			if child.text == label:
				button = child
		if check(count == 1 and is_instance_valid(button) and shop.menu.visible, brand + " / " + label) and not consumed.has(label):
			await buy_and_use(shop, sample, button)
	if shop.menu.visible:
		shop._close_menu()
	print(brand, " / ", PLACES.place_areas[index], " / ", shop.name)
	if brand == "阳光便利店" and not checked_carry_out:
		await carry_vape_to_street(shop)
	else:
		game._show_street()
	await process_frame


func run() -> void:
	var args := Array(OS.get_cmdline_user_args())
	capture = args.has("--capture")
	args.erase("--capture")
	game = load("res://world/IslandGame.tscn").instantiate()
	var save_path := OS.get_temp_dir().path_join("test_retail_stock_%d_%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()])
	game.vehicle_registry.save_path = save_path
	root.add_child(game)
	current_scene = game
	var visits := 0
	for brand: String in STOCK:
		if not args.is_empty() and not args.has(brand):
			continue
		for index in PLACES.place_names.size():
			if PLACES.place_names[index] == brand:
				await visit(index)
				visits += 1
	check(visits > 0, "No matching locations")
	game.queue_free()
	await process_frame
	for tick in 60:
		await physics_frame
	if not failed:
		print("Retail checkout verified at ", visits, " stores, consumed ", consumed.size(), " distinct products")
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
	quit(int(failed))
