extends Node

const Traffic := preload("res://world/main_island/traffic.gd")
const RideApp := preload("res://ui/phone/ride_app.gd")
const CAB_PATH := "res://vehicles/island_taxi/IslandTaxi.tscn"
const Fade := preload("res://ui/DoorFade.tscn")
enum Phase { IDLE, APPROACH, WAIT, RIDING, ARRIVED }
var phase := Phase.IDLE
var game
var traffic: Traffic
var app: RideApp
var trip: Traffic.Trip
var destination := Vector2.INF
var coast: Polygon2D
var fade: CanvasLayer
var board_by := 0.0
var elapsed := 0.0
var _fade_motion: Tween
var _move_delay := 0.0
var _dropoff_ok := false
var _met_en_route := false
var _pickup_point := Vector2.ZERO
var _entry := Vector2.ZERO
var _trip_name := ""


func setup(scene) -> void:
	game = scene
	traffic = game.traffic
	coast = game.get_node("City/Terrain/Ground/WetSand")
	app = game.get_node("PlayerPhone").apps.ride
	app.choose_requested.connect(_choose)
	app.cancel_requested.connect(_cancel_booking)
	app.book_requested.connect(func(): _request(app.waypoint))
	game.minimap.land_test = is_land
	game.minimap.ride_confirmed.connect(_request)


func is_land(at: Vector2) -> bool:
	return at.is_finite() and Geometry2D.is_point_in_polygon(coast.to_local(at), coast.polygon)


func passenger() -> bool:
	return phase == Phase.RIDING or phase == Phase.ARRIVED


func refresh_app() -> void:
	app.waypoint = destination if trip else game.minimap.waypoint()
	var index: int = game.minimap.legend.destination
	app.place = _trip_name if trip else (game.minimap.places.place_names[index] if index >= 0 else "地图标点")
	app.pending = phase in [Phase.APPROACH, Phase.WAIT]
	app.available = phase == Phase.IDLE and not (game._driving or game._seated or game._player_fallen())
	match phase:
		Phase.APPROACH: app.status = "司机正在赶来"
		Phase.WAIT: app.status = "司机已到，等待上车"
		_: app.status = "" if app.available else "请步行时叫车"
	app.queue_redraw()


func _cancel_booking() -> void:
	cancel()
	refresh_app()
	app.open()


func _choose() -> void:
	var phone = game.get_node("PlayerPhone")
	phone.closed.connect(game.minimap.choose_ride_destination, CONNECT_ONE_SHOT)
	phone._animate(true)


# Project onto the lane first, then test neighboring positions in distance order
# if a vehicle, player, or street prop occupies the closest curb.
func _stop_near(at: Vector2, cab: VehicleChassis) -> Dictionary:
	var roads := traffic._lanes.duplicate()
	var offsets: Dictionary[Traffic.Lane, float] = {}
	var gaps: Dictionary[Traffic.Lane, float] = {}
	for lane: Traffic.Lane in roads:
		var along := lane.path.get_closest_offset(at)
		offsets[lane] = along
		gaps[lane] = at.distance_squared_to(lane.path.sample_baked(along))
	roads.sort_custom(func(a, b): return gaps[a] < gaps[b])
	var spots: Array[Dictionary] = []
	for lane: Traffic.Lane in roads.slice(0, 6):
		for step in [0, -48, 48, -96, 96, -150, 150, -240, 240]:
			var along := clampf(offsets[lane] + float(step), 10, lane.length - 10)
			var tangent := lane.path.sample_baked(along - 4).direction_to(lane.path.sample_baked(along + 4))
			var heading := posmod(roundi(tangent.angle() / VehicleChassis.SECTOR), 8)
			var center := lane.path.sample_baked(along)
			var curb := center - tangent.orthogonal() * clampf(lane.road_edges.y - 16, 0, 32)
			for point: Vector2 in [curb, center]:
				spots.append({"lane": lane, "point": point, "heading": heading, "gap": point.distance_squared_to(at)})
	spots.sort_custom(func(a, b): return a.gap < b.gap)
	var query := PhysicsShapeQueryParameters2D.new()
	var hull := ConvexPolygonShape2D.new()
	query.shape = hull
	query.collision_mask = cab.collision_mask | 4
	query.margin = 2.0
	query.exclude = [cab.get_rid()]
	var space := get_viewport().world_2d.direct_space_state
	for spot in spots:
		hull.points = cab.footprint_at(spot.heading)
		query.transform = Transform2D(0, spot.point)
		if space.intersect_shape(query, 1).is_empty():
			return spot
	return {}


func _request(point: Vector2) -> void:
	game._check_orders()
	if phase != Phase.IDLE:
		if game.minimap.ride_picker:
			game.minimap._picker_message = "打车订单进行中"
			game.minimap._picker_controls.queue_redraw()
		refresh_app()
		return
	if game._driving or game._seated:
		return
	if not is_land(point):
		app.status = "请换个目的地"
		app.queue_redraw()
		return
	var cab: PackedScene = load(CAB_PATH)
	var template := cab.instantiate() as VehicleChassis
	var stop := _stop_near(game.player.global_position, template)
	template.free()
	if not stop.is_empty():
		var vp := get_viewport()
		var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
		for attempt in 4:
			trip = traffic._approach_service(stop.lane, stop.point, view, false, cab, stop.point)
			if trip:
				break
	if not trip:
		app.status = "附近暂无可用车辆"
		app.queue_redraw()
		if game.minimap.ride_picker:
			game.minimap._picker_message = "重试叫车"
			game.minimap._picker_controls.queue_redraw()
		return
	destination = point
	_pickup_point = game.player.global_position
	elapsed = 0
	phase = Phase.APPROACH
	game._order_clock.start()
	_trip_name = "地图标点" if game.minimap.ride_picker else app.place
	if game.minimap.ride_picker:
		game.minimap.mark_land(point)
		game.minimap.toggle()
	else:
		game.get_node("PlayerPhone")._animate(true)
	trip.car.condition.destroyed.connect(_aborted, CONNECT_ONE_SHOT)
	game.minimap.set_taxi_location(trip.car.position)
	_notice("司机正在赶来")


func _notice(caption: String) -> void:
	game.get_node("HUD/GarageNotice").present_text(caption)


func advance(delta: float) -> void:
	if not trip:
		return
	var cab := trip.car
	game.minimap.set_taxi_location(cab.global_position)
	if phase == Phase.APPROACH:
		elapsed += delta
		var at_stop := trip.taxi_route.is_empty() and cab.position.distance_to(trip.taxi_stop) <= 6
		if at_stop or can_board():
			_met_en_route = not at_stop
			_pickup_point = cab.global_position
			cab.park()
			trip.road_speed = 0
			trip.waiting_for_crew = true
			phase = Phase.WAIT
			if board_by == 0:
				board_by = game.start_order_wait()
				_notice("出租车已到，请在2分钟内上车")
			else:
				_notice("出租车已到，请上车")
		elif elapsed > 100.0:
			cancel()
			_notice("道路受阻，请重新叫车")
	elif phase == Phase.WAIT and _met_en_route and cab.global_position.distance_squared_to(game.player.global_position) > 64.0 * 64.0:
		trip.waiting_for_crew = false
		phase = Phase.APPROACH
		elapsed = 0
	elif passenger():
		game.player.global_position = cab.global_position
		if phase == Phase.RIDING:
			_move_delay -= delta
			if _move_delay < 1.05 and not fade:
				trip.waiting_for_crew = false
			if _move_delay <= 0 and not fade:
				_transition()


func left_pickup_area() -> bool:
	if phase not in [Phase.APPROACH, Phase.WAIT]:
		return false
	var cab := trip.car
	var feet: Vector2 = game.player.global_position
	return feet.distance_to(_pickup_point) > game.PICKUP_RADIUS and not cab.can_board(feet)


func can_board() -> bool:
	if phase not in [Phase.APPROACH, Phase.WAIT] or game._shop or game._driving or game._seated or game._player_fallen():
		return false
	var player: CharacterRig = game.player
	if not trip.car.can_board(player.global_position):
		return false
	var ray := PhysicsRayQueryParameters2D.create(trip.car.global_position, player.global_position, 1)
	ray.exclude = [trip.car.get_rid(), player.get_rid()]
	return player.get_world_2d().direct_space_state.intersect_ray(ray).is_empty()


func board() -> void:
	if board_by > 0 and Time.get_unix_time_from_system() >= board_by:
		game._check_orders()
		return
	if not can_board():
		return
	var player: CharacterRig = game.player
	_entry = player.global_position
	game._stop_bullet_time()
	if game._reload:
		game._end_reload()
	game._set_aim_cursor(false)
	game._reset_aim_threat()
	game._release_grenade(player.global_position, true)
	player.velocity = Vector2.ZERO
	player.advance_walk(0)
	player.hide()
	player.set_collision_layer_value(2, false)
	game._vehicle_key.track(null)
	game.camera.vehicle = trip.car
	game.door_close.play()
	game.engine_start.play()
	trip.car.park()
	trip.road_speed = 0
	trip.taxi_route.clear()
	trip.waiting_for_crew = true
	trip.taxi_stop = Vector2.INF
	board_by = 0.0
	phase = Phase.RIDING
	_move_delay = 1.5
	game.interaction_text = ""
	game.minimap.passenger_lock = true
	if game.touch:
		game.touch._reset()


func _transition() -> void:
	fade = Fade.instantiate()
	add_child(fade)
	var curtain: ColorRect = fade.get_node("Black")
	_fade_motion = fade.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_fade_motion.tween_property(curtain, "color:a", 1.0, 0.38)
	_fade_motion.tween_callback(_arrive)
	_fade_motion.tween_interval(0.40)
	_fade_motion.tween_property(curtain, "color:a", 0.0, 0.46)
	_fade_motion.tween_callback(_end_transition)


func _arrive() -> void:
	if not trip:
		return
	var cab := trip.car
	trip.waiting_for_crew = true
	cab.park()
	trip.road_speed = 0
	# Load destination collisions behind the curtain before choosing the road spot.
	var lane := traffic._nearest_lane(destination)
	game.player.global_position = lane.path.get_closest_point(destination)
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	if game.has_node("SceneryChunks"):
		game.get_node("SceneryChunks").update_view()
	var stop := _stop_near(destination, cab)
	_dropoff_ok = not stop.is_empty()
	if not _dropoff_ok:
		game.player.global_position = cab.global_position
	else:
		cab.global_position = stop.point
		cab.heading = stop.heading
		trip.lane = stop.lane
		trip.turn = null
		trip.bypass = null
		trip.pull_over = null
		trip.crossing = Vector2.INF
		trip.junction_exit = null
		trip.next_stop = 0
		trip.stopped = 0
		game.player.global_position = cab.global_position
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()
	game.minimap.set_taxi_location(cab.global_position)


func _end_transition() -> void:
	fade.queue_free()
	fade = null
	if trip:
		phase = Phase.ARRIVED
		game.interaction_text = "下车"
		var prompt := "下车" if game.touch and game.touch.visible else "E 下车"
		_notice(("已到站" if _dropoff_ok else "目的地道路受阻") + " · " + prompt)


func leave() -> void:
	var at := _exit_point()
	if not at.is_finite():
		_notice("车门受阻")
		return
	game.door_open.play()
	game.get_node("HUD/GarageNotice").hide()
	_restore_player(at)
	cancel()


func _exit_point() -> Vector2:
	var cab := trip.car
	var curb_side := cab.global_position.direction_to(destination)
	var at := cab.exit_position(game.player, game._player_bounds, curb_side)
	if at.is_finite():
		return at
	var pose: Transform2D = game.player.global_transform
	for radius in range(32, 121, 12):
		for side in 12:
			pose.origin = cab.position + Vector2.from_angle(curb_side.angle() + side * TAU / 12.0) * radius
			if game._player_bounds.has_point(pose.origin) and not game.player.test_move(pose, Vector2.ZERO, null, 0.1, true):
				return pose.origin
	return Vector2.INF


func _restore_player(at: Vector2) -> void:
	game.player.global_position = at
	game.player.set_collision_layer_value(2, true)
	game.player.show()
	game.player.velocity = Vector2.ZERO
	game.camera.vehicle = null
	game.interaction_text = ""
	game.minimap.passenger_lock = false


func _aborted() -> void:
	if passenger():
		var exit := trip.car.exit_position(game.player, game._player_bounds)
		_restore_player(exit if exit.is_finite() else trip.car.global_position + trip.car.door_offset())
	cancel()
	_notice("行程已取消")


func cancel() -> void:
	if not trip:
		return
	if passenger() and not game.player.visible:
		_restore_player(_entry)
	if fade:
		_fade_motion.kill()
		fade.queue_free()
		fade = null
	if trip.car.condition.destroyed.is_connected(_aborted):
		trip.car.condition.destroyed.disconnect(_aborted)
	trip.taxi_route.clear()
	trip.taxi_stop = Vector2.INF
	trip.waiting_for_crew = false
	trip = null
	destination = Vector2.INF
	phase = Phase.IDLE
	board_by = 0.0
	game.minimap.set_taxi_location(Vector2.INF)
