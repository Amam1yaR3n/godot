extends Sprite2D

const Officer := preload("res://characters/police/officer.gd")
const OfficerScene := preload("res://characters/police/lean/LeanOfficer.tscn")
const PLAYER := preload("res://characters/polo_man/seated.png")
const GLASS := [Color("#718894"), Color("#8ba3af"), Color("#a4b9bd")]
const VIEWS := [2, 0, 0, 0, 2, 1, 1, 1]
@export var seat_chin := Vector3(7, 6, 15.5)
static var _player_textures: Dictionary[String, Texture2D] = {}
var officer: Officer
var passenger: Officer
var _passenger_shot: AudioStreamPlayer2D


func assign_officer(driver_seed: int, passenger_seat := false, stars := 0) -> void:
	var recruit := OfficerScene.instantiate()
	recruit.appearance_seed = driver_seed
	recruit.prepare_appearance(stars)
	seat_officer(recruit, passenger_seat)


func seat_officer(arriving: Officer, passenger_seat := false) -> void:
	# Keep the actual NPC off the physics map until the door opens.
	if passenger_seat:
		passenger = arriving
		if not officer:
			texture = null
	else:
		officer = arriving
		texture = _window_portraits(_officer_poses(officer.fall_parts_texture.get_image()))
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
	texture = null if passenger else _player_view()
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
	_passenger_shot.pitch_scale = 0.72 if loadout.gun == Officer.Guns.SNIPER else 1.0
	_passenger_shot.play()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		if is_instance_valid(officer):
			officer.free()
		if is_instance_valid(passenger):
			passenger.free()


func turn(heading: int) -> void:
	if visible and texture == null and not passenger:
		texture = _player_view()
	frame = heading


func roll(_phase: int, _steering := 0) -> void:
	pass


func wear_armor(model: String) -> void:
	if not officer and not passenger:
		texture = _player_view() if model.is_empty() else _seated_view(load("res://characters/armor/%s/seated.png" % model))


func _player_view() -> Texture2D:
	var shell_path: String = get_parent().texture.resource_path
	if not _player_textures.has(shell_path):
		_player_textures[shell_path] = _seated_view(PLAYER)
	return _player_textures[shell_path]


func _seated_view(sheet: Texture2D) -> Texture2D:
	var seated := sheet.get_image()
	var poses: Array[Image] = []
	for row in 3:
		# Match the officer card's centreline (24) and chin (22).
		var pose := seated.get_region(Rect2i(row * 80 + 8, 2, 64, 72))
		pose.resize(48, 54, Image.INTERPOLATE_NEAREST)
		poses.append(pose)
	return _window_portraits(poses)


func _officer_poses(parts: Image) -> Array[Image]:
	var poses: Array[Image] = []
	for row in 3:
		var x := row * 48
		var shirt := parts.get_region(Rect2i(x, 0, 48, 32))
		var head := parts.get_region(Rect2i(x, 32, 24, 32))
		var seated := Image.create_empty(48, 54, false, Image.FORMAT_RGBA8)
		seated.blit_rect(shirt, Rect2i(0,0,48,32), Vector2i(0,19))
		seated.blend_rect(head, Rect2i(0,0,24,32), Vector2i(12,0))
		poses.append(seated)
	return poses


func _window_portraits(poses: Array[Image]) -> ImageTexture:
	var car: Sprite2D = get_parent()
	var shell := car.texture.get_image()
	var size := Vector2i(car.get_rect().size)
	var sheet := Image.create_empty(size.x, size.y * 8, false, Image.FORMAT_RGBA8)
	for heading in 8:
		var seated := poses[VIEWS[heading]]
		if heading == 4:
			seated = seated.duplicate()
			seated.flip_x()
		# Left front seat. Register the chin to the same point for every build.
		var ground := Vector2(seat_chin.x, seat_chin.y).rotated((heading - 2) * PI / 4)
		var chin := Vector2(ground.x, ground.y * 0.6 - seat_chin.z * 0.8)
		var at := size / 2 + Vector2i((2 * chin).round()) - Vector2i(24,22)
		for pixel_y in seated.get_height():
			for pixel_x in seated.get_width():
				var pixel := seated.get_pixel(pixel_x, pixel_y)
				if pixel.a == 0:
					continue
				var point := at + Vector2i(pixel_x, pixel_y) + Vector2i(0, size.y * heading)
				var glass := shell.get_pixelv(point)
				if glass in GLASS:
					sheet.set_pixelv(point, pixel.lerp(glass, 0.22))
	return ImageTexture.create_from_image(sheet)
