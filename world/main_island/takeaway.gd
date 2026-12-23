extends RefCounted

const STOCK := preload("res://ui/phone/delivery_catalog.json")
const Medicine := preload("res://characters/polo_man/medicine_catalog.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const WorldItem := preload("res://characters/items/everyday/world_item.gd")
const Product := preload("res://buildings/food_counter/food_product.gd")
const Traffic := preload("res://world/main_island/traffic.gd")
const BICYCLE_PATH := "res://vehicles/cargo_bicycle/CargoBicycle.tscn"
const SCOOTER_PATH := "res://vehicles/delivery_scooter/DeliveryScooter.tscn"
const OUTLETS := {"棕榈药房": Medicine.Outlet.PHARMACY, "社区诊所": Medicine.Outlet.CLINIC, "海景医院": Medicine.Outlet.HOSPITAL}
const UNITS_PER_METRE := 16.0

var uniform := ResidentAppearance.new()
var game
var wallet: Wallet
var menus: Dictionary
var products := {}
var branches := {}
var shops: Array = []
# Merchant -> product key -> quantity. A shared item may have different pickup fees.
var cart := {}
var trip: Traffic.Trip
var ground_items := {} # World item -> saved stack at this position.
var legacy_bag := false
var retry := 0.0
var elapsed := 0.0
var waiting := false
var walker: CharacterRig
var parcel: Sprite2D
var returning := false
var dismount_at := Vector2.ZERO


func setup(scene) -> void:
	uniform.shirt_color = "shore_runner"
	uniform.shirt_style = "postal_carrier"
	uniform.accent_color = "shore_runner"
	game = scene
	wallet = game.arsenal.wallet
	game.minimap.delivery_order_active = pending()
	if pending() and not wallet.delivery.has("pickup_point"):
		wallet.delivery.pickup_point = game.player.global_position
	for stack: Dictionary in wallet.delivery.get("ground", []):
		if stack.get("awaiting", false) and not wallet.delivery.has("pickup_point"):
			wallet.delivery.pickup_point = stack.position
		_spawn_stack(stack)
	legacy_bag = wallet.delivery.has("bag")
	game.get_node("PlayerPhone").apps.takeaway.service = self


func refresh() -> void:
	if menus.is_empty():
		menus = STOCK.data.duplicate()
		for shop: String in OUTLETS:
			menus[shop] = []
			for id: String in Medicine.stock:
				if Medicine.stock[id].outlets & OUTLETS[shop]:
					menus[shop].append(id)
	branches.clear()
	var places = game.minimap.places
	for i in places.place_names.size():
		var shop: String = places.place_names[i]
		if not menus.has(shop):
			continue
		var location: Vector3 = places.locations[i]
		if game.minimap.markers.closed_shops.has(location):
			continue
		var metres := Vector2(location.x, location.y).distance_to(game.player.global_position) / UNITS_PER_METRE
		if not branches.has(shop) or metres < branches[shop].metres:
			branches[shop] = {"metres": metres, "area": places.place_areas[i], "tile": int(location.z),
					"fee": 24 + ceili(metres / 12.0)}
	shops = branches.keys()
	shops.sort_custom(func(a, b): return branches[a].metres < branches[b].metres)


func product(id: String) -> Dictionary:
	if not products.has(id):
		if Medicine.stock.has(id):
			var dose: Medicine.Dose = Medicine.stock[id]
			products[id] = {"title": dose.title, "price": dose.price, "icon": Medicine.icon(id)}
		else:
			var sample := (load("res://" + id) as PackedScene).instantiate() as Product
			products[id] = {"title": sample.item_name, "price": sample.price, "icon": sample.texture}
			sample.free()
	return products[id]


func change(shop: String, id: String, delta: int) -> void:
	if not menus.has(shop) or id not in menus[shop]:
		return
	var items: Dictionary = cart.get(shop, {})
	var qty := clampi(int(items.get(id, 0)) + delta, 0, 99)
	if qty > 0:
		items[id] = qty
	else:
		items.erase(id)
	if items.is_empty():
		cart.erase(shop)
	else:
		cart[shop] = items


func quote() -> Dictionary:
	var goods := 0
	var fees := 0
	var count := 0
	var available := true
	for shop: String in cart:
		if branches.has(shop):
			fees += int(branches[shop].fee)
		else:
			available = false
		for id: String in cart[shop]:
			count += int(cart[shop][id])
			goods += wallet.purchase_price(product(id).price) * int(cart[shop][id])
	return {"goods": goods, "fees": fees, "count": count, "available": available}


func checkout() -> String:
	game._check_orders()
	var occupied := order_status()
	if not occupied.is_empty():
		return occupied
	var totals := quote()
	if totals.count == 0:
		return "购物车为空"
	if not totals.available:
		return "请移除歇业店铺商品"
	if not wallet.can_pay(totals.goods + totals.fees):
		return "余额不足"
	var order := {}
	for items: Dictionary in cart.values():
		for id: String in items:
			order[id] = int(order.get(id, 0)) + int(items[id])
	wallet.delivery["order"] = order
	wallet.delivery.pickup_point = game.player.global_position
	if not wallet.pay_delivery(totals.goods, totals.fees):
		wallet.delivery.erase("order")
		wallet.delivery.erase("pickup_point")
		return "付款失败，请重试"
	game.minimap.delivery_order_active = true
	game._order_clock.start()
	cart.clear()
	retry = 0
	return ""


func pending() -> bool:
	return wallet.delivery.has("order")


func awaiting_pickup() -> bool:
	return wallet.delivery.has("pickup_by")


func order_status() -> String:
	if pending():
		return "外卖配送中"
	return "外卖待取货" if awaiting_pickup() else ""


func left_pickup_area() -> bool:
	if not wallet.delivery.has("pickup_point"):
		return false
	var feet: Vector2 = game.player.global_position
	if feet.distance_to(wallet.delivery.pickup_point) <= game.PICKUP_RADIUS:
		return false
	if pending() and trip and not returning and not game.taxi.passenger():
		var rider: Node2D = walker if is_instance_valid(walker) else trip.car
		if is_instance_valid(rider) and feet.distance_to(rider.global_position) <= 32:
			return false
	return true


func cancel_order() -> bool:
	var previous := wallet.delivery
	wallet.delivery = previous.duplicate()
	wallet.delivery.erase("order")
	wallet.delivery.erase("pickup_point")
	wallet.delivery.erase("pickup_by")
	wallet.delivery.ground = previous.get("ground", []).filter(func(stack): return not stack.get("awaiting", false))
	if not game.vehicle_registry.save():
		wallet.delivery = previous
		return false
	if previous.has("order"):
		_finish_dispatch()
	for item: WorldItem in ground_items.keys():
		if ground_items[item].get("awaiting", false):
			ground_items.erase(item)
			item.hide()
			item.queue_free()
	return true


func _dispatch() -> void:
	var bicycle := randi() % 2 == 0
	var model: PackedScene = load(BICYCLE_PATH if bicycle else SCOOTER_PATH)
	var vehicle := model.instantiate() as VehicleChassis
	var stop: Dictionary = game.taxi._stop_near(wallet.delivery.pickup_point, vehicle)
	vehicle.free()
	if stop.is_empty():
		return
	var vp: Viewport = game.get_viewport()
	var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
	trip = game.traffic._approach_service(stop.lane, stop.point, view, false, model, stop.point)
	if trip:
		var rider = trip.car.driver_view
		if not bicycle:
			rider.resident_cover = preload("res://vehicles/delivery_scooter/resident_foreground.png")
			rider.saddle = Vector3(0, -4.8, 18.4)
			rider.seated_lean = 3.0
		trip.driver_look = uniform.resolve(trip.driver_seed)
		trip.car.set_driver_look(trip.driver_look)
		game.minimap.track_courier(trip.car)
		trip.cruise = 60 if bicycle else 110
		elapsed = 0


func advance(delta: float) -> void:
	if game._shop:
		return
	if legacy_bag:
		legacy_bag = not _drop_items("bag", game.player.global_position)
	if not pending() and not returning:
		return
	if not trip:
		retry -= delta
		if retry <= 0:
			retry = 3.0
			_dispatch()
		return
	elapsed += delta
	if not is_instance_valid(trip.car) or (trip.claimed and not is_instance_valid(walker)) or trip.car.player_driven or trip.car.condition.wrecked or not game.traffic.trips.has(trip.car):
		_release()
		return
	if is_instance_valid(walker):
		_walk_delivery(delta)
		return
	var met_rider := _can_meet(trip.car, 32.0)
	if not met_rider and not waiting and elapsed > 85:
		_release()
		return
	var at_stop := trip.taxi_route.is_empty() and trip.car.position.distance_to(trip.taxi_stop) <= 7
	if not waiting and (met_rider or at_stop):
		waiting = true
		trip.car.park()
		trip.road_speed = 0
		trip.waiting_for_crew = true
		_notice("骑手已到附近 · " + rider_location())
		retry = 0
	if waiting:
		retry -= delta
		if retry > 0:
			return
		retry = 1
		var rider := trip.car
		var offset: Vector2 = game.player.global_position - rider.position
		if met_rider:
			_handoff(rider.global_position)
		else:
			var point := rider.exit_position(game.player, game._player_bounds, offset.normalized())
			if point.is_finite():
				dismount_at = point
				walker = game.traffic._unseat_rider(trip, point)
				game.minimap.track_courier(walker)
				walker.interacting = true
				parcel = preload("res://buildings/shop_fittings/counter/OpenBag.tscn").instantiate()
				walker.grip(CharacterRig.Hand.RIGHT).add_child(parcel)
				parcel.scale = Vector2.ONE / walker.global_scale
				parcel.offset = Vector2(-8, -3)
				parcel.show_behind_parent = true
				elapsed = 0
				retry = 0


func _walk_delivery(delta: float) -> void:
	var stride = walker.get_node("Combat")
	var met_rider := not returning and _can_meet(walker, 25.0)
	var lost_customer := not returning and walker.global_position.distance_squared_to(game.player.global_position) > 600.0 * 600.0
	if stride.busy() or walker.ejecting() or (not met_rider and (elapsed > 90 or lost_customer)):
		_release()
		return
	if returning:
		if walker.position.distance_to(dismount_at) <= 8:
			game.get_node("Pedestrians").board_driver(walker)
			walker.queue_free()
			walker = null
			trip.claimed = false
			trip.car.set_driver_look(trip.driver_look)
			trip.car.show_driver(true)
			_release()
		else:
			stride.walk_to(dismount_at, 70, delta)
	elif met_rider:
		retry -= delta
		if retry <= 0:
			retry = 1
			_handoff(walker.global_position)
	else:
		stride.walk_to(game.player.position, 75, delta, game.player)


func rider_location() -> String:
	if not trip or returning or not is_instance_valid(trip.car):
		return "正在派单"
	var position := walker.position if is_instance_valid(walker) else trip.car.position
	var offset: Vector2 = position - game.player.global_position
	var compass := ["东","东南","南","西南","西","西北","北","东北"]
	return "%s %d米" % [compass[posmod(roundi(offset.angle() / (PI / 4)), 8)], ceili(offset.length() / UNITS_PER_METRE)]


func _can_meet(rider: CollisionObject2D, radius: float) -> bool:
	var player: CharacterRig = game.player
	if game.taxi.passenger() or player.global_position.distance_squared_to(rider.global_position) > radius * radius:
		return false
	var ray := PhysicsRayQueryParameters2D.create(rider.global_position, player.global_position, 1)
	var exclude: Array[RID] = [trip.car.get_rid(), player.get_rid()]
	if rider != trip.car:
		exclude.append(rider.get_rid())
	if game._driving:
		exclude.append(game.car.get_rid())
	ray.exclude = exclude
	return player.get_world_2d().direct_space_state.intersect_ray(ray).is_empty()


func _handoff(at: Vector2) -> void:
	if not _drop_items("order", at):
		return
	_finish_dispatch()
	_notice("外卖已放在地上，请在2分钟内取完")


func _finish_dispatch() -> void:
	game.minimap.track_courier(null)
	game.minimap.delivery_order_active = false
	if is_instance_valid(walker):
		if is_instance_valid(parcel):
			parcel.queue_free()
		parcel = null
		returning = true
		elapsed = 0
	else:
		_release()


func _release() -> void:
	game.minimap.track_courier(null)
	if is_instance_valid(parcel):
		parcel.queue_free()
	parcel = null
	if is_instance_valid(walker):
		walker.interacting = false
	walker = null
	returning = false
	if trip:
		trip.taxi_route.clear()
		trip.taxi_stop = Vector2.INF
		trip.waiting_for_crew = false
	trip = null
	waiting = false
	retry = 1


func _notice(message: String) -> void:
	game.get_node("HUD/GarageNotice").present_text(message)


func _drop_items(source: String, rider_at: Vector2) -> bool:
	var player: CharacterRig = game.player
	var origin := player.global_position
	if game._driving:
		origin = game.car.exit_position(player, game._player_bounds, origin.direction_to(rider_at))
		if not origin.is_finite():
			return false
	var previous := wallet.delivery
	var drops: Array = previous.get("ground", []).duplicate()
	var start := drops.size()
	var contents: Dictionary = previous[source]
	var angle := origin.direction_to(rider_at).angle() + PI / 2.0
	var pose := player.global_transform
	pose.origin = origin
	for id: String in contents:
		# Represent repeated servings with one world sprite per product and drop.
		var index := drops.size() - start
		var point := origin
		var side := (index % 2) * 4 + floori((index % 8) / 2.0)
		for attempt in 8:
			var offset := Vector2.from_angle(angle + (side + attempt) * TAU / 8.0) * (20 + 15 * floori(index / 8.0))
			if game._player_bounds.has_point(origin + offset) and not player.test_move(pose, offset):
				point = origin + offset
				break
		var stack := {"id": id, "qty": contents[id], "position": point}
		if source == "order":
			stack.awaiting = true
		drops.append(stack)
	wallet.delivery = previous.duplicate()
	wallet.delivery.erase(source)
	wallet.delivery["ground"] = drops
	if source == "order":
		wallet.delivery.pickup_point = origin
		wallet.delivery.pickup_by = game.start_order_wait()
	if not game.vehicle_registry.save():
		wallet.delivery = previous
		return false
	for index in range(start, drops.size()):
		_spawn_stack(drops[index])
	return true


func _spawn_stack(stack: Dictionary) -> void:
	var item: WorldItem
	if Medicine.stock.has(stack.id):
		item = WorldItem.new()
		item.texture = Medicine.icon(stack.id)
		item.item_name = Medicine.stock[stack.id].title
		item.offset.y = -item.texture.get_height() * 0.4
		item.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	else:
		item = (load("res://" + stack.id) as PackedScene).instantiate()
	if not item.is_in_group(&"everyday_items"):
		item.add_to_group(&"everyday_items")
	game.get_node("Objects").add_child(item)
	item.global_position = stack.position
	ground_items[item] = stack


func pick_up(item: WorldItem) -> void:
	var stack: Dictionary = ground_items[item]
	var deadline := float(wallet.delivery.get("pickup_by", 0.0))
	var pickup_point: Vector2 = wallet.delivery.get("pickup_point", Vector2.INF)
	if stack.get("awaiting", false) and Time.get_unix_time_from_system() >= deadline:
		game._check_orders()
		return
	var medicine := Medicine.stock.has(stack.id)
	var slot := wallet.medicines.find("")
	if medicine and slot < 0:
		_notice("药栏已满")
		return
	var drops: Array = wallet.delivery.ground
	var index := drops.find_custom(func(record): return is_same(record, stack))
	stack.qty -= 1
	if stack.qty == 0:
		drops.remove_at(index)
		if stack.get("awaiting", false) and not drops.any(func(other): return other.get("awaiting", false)):
			wallet.delivery.erase("pickup_by")
			wallet.delivery.erase("pickup_point")
	if medicine:
		wallet.medicines[slot] = stack.id
	if not game.vehicle_registry.save():
		if stack.qty == 0:
			drops.insert(index, stack)
		if deadline > 0:
			wallet.delivery.pickup_by = deadline
			wallet.delivery.pickup_point = pickup_point
		stack.qty += 1
		if medicine:
			wallet.medicines[slot] = ""
		_notice("保存失败，请重试")
		return
	if medicine:
		wallet.medicines_changed.emit()
		if stack.qty == 0:
			ground_items.erase(item)
			item.hide()
			item.queue_free()
	else:
		ground_items.erase(item)
		if stack.qty > 0:
			_spawn_stack(stack)
		game._held_item = item
		item.take_in_hand(game.player)
