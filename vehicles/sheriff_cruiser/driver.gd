extends Sprite2D

const GLASS_DATA := "res://vehicles/sheriff_cruiser/cabin_glass.res"
const AppearanceBudget := preload("res://world/main_island/appearance_budget.gd")
const Officer := preload("res://characters/police/officer.gd")
const OfficerScene := preload("res://characters/police/lean/LeanOfficer.tscn")
const PLAYER := preload("res://characters/polo_man/seated.png")
const GLASS := [Color("#718894"), Color("#8ba3af"), Color("#a4b9bd")]
const PORTRAIT_SIZE := Vector2i(48, 54)
const VIEWS := [2, 0, 0, 0, 2, 1, 1, 1]
@export var seat_chin := Vector3(7, 6, 15.5)
var _window_atlas: Dictionary
var _poses: Dictionary[int, Image] = {}
var _next_card := 8
var officer: Officer
var passenger: Officer
var _passenger_shot: AudioStreamPlayer2D


func assign_officer(driver_seed: int, passenger_seat := false, stars := 0, offscreen := false) -> void:
	var recruit := OfficerScene.instantiate()
	recruit.appearance_seed = driver_seed
	AppearanceBudget.reserve_dispatch()
	recruit.prepare_seated(stars, offscreen or passenger_seat)
	if offscreen and not passenger_seat:
		process_priority = -1
		officer = recruit
		_window_atlas = {}
		_poses.clear()
		_next_card = 8
		texture = null
		set_process(true)
		return
	seat_officer(recruit, passenger_seat)


func seat_officer(arriving: Officer, passenger_seat := false) -> void:
	# Keep the actual NPC off the physics map until the door opens.
	if passenger_seat:
		passenger = arriving
		if not officer:
			texture = null
	else:
		process_priority = 1
		arriving.finish_seated_uniform()
		officer = arriving
		var sheet := officer.fall_parts_texture
		var layouts: Dictionary = sheet.get_meta(&"officer_cabins", {})
		var car := get_parent() as Sprite2D
		var key := [car.texture.get_instance_id(), Vector2i(car.get_rect().size), seat_chin]
		if not layouts.has(key):
			layouts[key] = {"pixels": Image.create_empty(PORTRAIT_SIZE.x, PORTRAIT_SIZE.y * 8, false, Image.FORMAT_RGBA8),
				"texture": null, "ready": 0}
			sheet.set_meta(&"officer_cabins", layouts)
		_window_atlas = layouts[key]
		_poses.clear()
		_next_card = 8 if _window_atlas.ready == 255 else 0
	set_process(true)
	turn(get_parent().get_parent().heading)


func release_officer(passenger_seat := false) -> Officer:
	if passenger_seat:
		var companion := passenger
		passenger = null
		if not officer:
			texture = _player_view()
		return companion
	var departing := officer
	officer = null
	_window_atlas = {}
	_poses.clear()
	_next_card = 8
	texture = null if passenger else _player_view()
	turn(get_parent().get_parent().heading)
	return departing


func passenger_window(car: VehicleChassis) -> Vector2:
	var offset := car.door_offset() - 2.0 * car.door_offsets[car.heading]
	return car.to_global(offset + Vector2.UP * seat_chin.z * 0.8)


func play_passenger_shot(loadout: Officer.Weapons, at: Vector2) -> void:
	if not _passenger_shot:
		_passenger_shot = AudioStreamPlayer2D.new()
		_passenger_shot.volume_db = -11.0
		_passenger_shot.max_distance = 900.0
		add_child(_passenger_shot)
	_passenger_shot.global_position = at
	_passenger_shot.stream = Officer.Weapons.SOUND[loadout.gun]
	_passenger_shot.play()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		if is_instance_valid(officer):
			officer.free()
		if is_instance_valid(passenger):
			passenger.free()


func turn(heading: int) -> void:
	if officer and _window_atlas.is_empty():
		return
	if officer:
		_make_card(heading)
		texture = _window_atlas.texture
	else:
		if visible and texture == null and not passenger:
			texture = _player_view()
	frame = heading
	offset = Vector2(_window_origin(heading) + PORTRAIT_SIZE / 2) - get_parent().get_rect().size / 2


func roll(_phase: int, _steering := 0) -> void:
	pass


func wear_armor(model: String) -> void:
	if not officer and not passenger:
		texture = _player_view() if model.is_empty() else _cached_view(load("res://characters/armor/%s/seated.png" % model))


func _player_view() -> Texture2D:
	return _cached_view(PLAYER)


func _cached_view(sheet: Texture2D) -> Texture2D:
	var car := get_parent() as Sprite2D
	var key := [sheet.resource_path, Vector2i(car.get_rect().size), seat_chin]
	var views: Dictionary = car.texture.get_meta(&"cabin_views", {})
	if not views.has(key):
		views[key] = _seated_view(sheet)
		car.texture.set_meta(&"cabin_views", views)
	return views[key]


func _ready() -> void:
	process_priority = 1
	set_process(officer != null or passenger != null)


func _process(_delta: float) -> void:
	if officer and _window_atlas.is_empty():
		if AppearanceBudget.claim():
			seat_officer(officer)
		return
	while _next_card < 8 and (_window_atlas.ready & (1 << _next_card)) != 0:
		_next_card += 1
	var next := officer if officer and officer.needs_gait() else passenger
	if not (next and next.needs_gait()) and _next_card == 8:
		set_process(false)
		return
	if not AppearanceBudget.claim():
		return
	if next and next.advance_gait():
		return
	_make_card(_next_card)
	_next_card += 1


func _make_card(heading: int) -> void:
	if (_window_atlas.ready & (1 << heading)) != 0:
		return
	var view: int = VIEWS[heading]
	if not _poses.has(view):
		var parts := officer.uniform_image if officer.uniform_image else officer.fall_parts_texture.get_image()
		_poses[view] = _officer_pose(parts, view)
	# Keep the original eight-row UVs: individual textures round differently at half-pixel zooms.
	var pixels: Image = _window_atlas.pixels
	_draw_window(pixels, heading * PORTRAIT_SIZE.y, _poses[view], heading)
	if _window_atlas.texture:
		_window_atlas.texture.update(pixels)
	else:
		_window_atlas.texture = ImageTexture.create_from_image(pixels)
	_window_atlas.ready |= 1 << heading
	if _window_atlas.ready == 255:
		_window_atlas.pixels = null
		_poses.clear()


func _seated_view(sheet: Texture2D) -> Texture2D:
	var seated := sheet.get_image()
	var poses: Array[Image] = []
	for row in 3:
		# Match the officer card's centreline (24) and chin (22).
		var pose := seated.get_region(Rect2i(row * 80 + 8, 2, 64, 72))
		pose.resize(48, 54, Image.INTERPOLATE_NEAREST)
		poses.append(pose)
	return _window_portraits(poses)


func _officer_pose(parts: Image, view: int) -> Image:
	var x := view * 48
	var seated := Image.create_empty(48, 54, false, Image.FORMAT_RGBA8)
	seated.blit_rect(parts, Rect2i(x, 0, 48, 32), Vector2i(0, 19))
	seated.blend_rect(parts, Rect2i(x, 32, 24, 32), Vector2i(12, 0))
	return seated


func _window_origin(heading: int) -> Vector2i:
	var size := Vector2i(get_parent().get_rect().size)
	var ground := Vector2(seat_chin.x, seat_chin.y).rotated((heading - 2) * PI / 4)
	var chin := Vector2(ground.x, ground.y * 0.6 - seat_chin.z * 0.8)
	return size / 2 + Vector2i((2 * chin).round()) - Vector2i(24, 22)


func _glass_samples() -> Array:
	var car := get_parent() as Sprite2D
	var size := Vector2i(car.get_rect().size)
	var key := [size, seat_chin]
	var glass: Dictionary = car.texture.get_meta(&"cabin_glass", {})
	if glass.has(key):
		return glass[key]
	var baked: Dictionary = load(GLASS_DATA).get_meta(&"layouts")
	var layout := [car.texture.resource_path, size, seat_chin]
	var windows: Array = baked[layout] if baked.has(layout) else scan_glass(car.texture.get_image(), size)
	glass[key] = windows
	car.texture.set_meta(&"cabin_glass", glass)
	return windows


# Used by the offline baker and custom cabins without a baked layout.
func scan_glass(shell: Image, size: Vector2i) -> Array[PackedInt32Array]:
	var windows: Array[PackedInt32Array] = []
	for heading in 8:
		var start := _window_origin(heading) + Vector2i(0, size.y * heading)
		var samples := PackedInt32Array()
		for y in PORTRAIT_SIZE.y:
			for x in PORTRAIT_SIZE.x:
				var color := GLASS.find(shell.get_pixelv(start + Vector2i(x, y)))
				if color >= 0:
					samples.append(((y * PORTRAIT_SIZE.x + x) << 2) | color)
		windows.append(samples)
	return windows


func _window_portraits(poses: Array[Image]) -> ImageTexture:
	var sheet := Image.create_empty(PORTRAIT_SIZE.x, PORTRAIT_SIZE.y * 8, false, Image.FORMAT_RGBA8)
	for heading in 8:
		_draw_window(sheet, PORTRAIT_SIZE.y * heading, poses[VIEWS[heading]], heading)
	return ImageTexture.create_from_image(sheet)


func _draw_window(sheet: Image, row: int, seated: Image, heading: int) -> void:
	for sample: int in _glass_samples()[heading]:
		var position := sample >> 2
		var x := position % PORTRAIT_SIZE.x
		var y := position / PORTRAIT_SIZE.x
		var pixel := seated.get_pixel(PORTRAIT_SIZE.x - x - 1 if heading == 4 else x, y)
		if pixel.a > 0:
			sheet.set_pixel(x, y + row, pixel.lerp(GLASS[sample & 3], 0.22))
