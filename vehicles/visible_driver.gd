extends Node2D

const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
const ResidentRider := preload("res://vehicles/resident_rider.gd")

enum Motion { FIXED, SCOOTER_LEAN, CRUISER_PEDAL, STEERING }

@export var motion: Motion
@export var body_texture: Texture2D
@export var grip_center: Vector3
@export var hand_poses: PackedVector3Array
@export var hand_scale := 1.0

@export var resident_cover: Texture2D
@export var saddle: Vector3
@export var seated_lean := 0.0
@export var pedal_sway := 0.0

@onready var vehicle: CharacterBody2D = get_parent().get_parent() as CharacterBody2D
@onready var rig: CharacterRig = $Driver
@onready var cover: Sprite2D = $Foreground

@onready var player_cover := cover.texture
var _aim_offsets: Dictionary[int, Vector2] = {}
var base_material: Material
var base_cover_material: Material
var _armor_model := ""
var _cover_paint: ShaderMaterial


func _ready() -> void:
	base_material = rig.resting_body_material
	base_cover_material = cover.material
	rig.get_node("Feet").disabled = true
	rig.get_node("SunShadow").hide()
	rig.get_node("ContactShadow").hide()
	for hand in rig.hands:
		hand.scale = Vector2.ONE * hand_scale
	rig.body.texture = body_texture
	rig.body.hframes = cover.hframes
	rig.body.vframes = 8
	rig.body.offset.x = -body_texture.get_width() / (2.0 * cover.hframes)
	rig.body.offset.y = 2.0 - body_texture.get_height() / 8.0
	cover.offset = rig.body.offset
	turn(0)


func set_body_paint(material: ShaderMaterial) -> void:
	_cover_paint = material
	wear_armor(_armor_model)


func wear_armor(model: String) -> void:
	_armor_model = model
	if model.is_empty():
		rig.resting_body_material = base_material
		cover.material = _cover_paint if _cover_paint else base_cover_material
		return
	var folder := body_texture.resource_path.get_base_dir().get_file()
	var material := ShaderMaterial.new()
	material.shader = preload("res://characters/armor/rider_armor.gdshader")
	material.set_shader_parameter("fit_map", load("res://characters/armor/riders/%s.png" % folder))
	material.set_shader_parameter("vest", load("res://characters/armor/%s/vest.png" % model))
	material.set_shader_parameter("feet_world_y", rig.global_position.y)
	rig.resting_body_material = material
	var near := material.duplicate() as ShaderMaterial
	near.set_shader_parameter("foreground", true)
	if _cover_paint:
		for key in [&"source_inks", &"ink_count", &"finish"]:
			near.set_shader_parameter(key, _cover_paint.get_shader_parameter(key))
	cover.material = near


func set_resident(look: Dictionary) -> void:
	_aim_offsets.clear()
	var hand := rig.hand_texture
	if look.is_empty():
		rig.body.texture = body_texture
		rig.body.offset = cover.offset
		cover.texture = player_cover
	else:
		var size := Vector2i(body_texture.get_size()) / Vector2i(cover.hframes, 8)
		# Allow tall hair, loose clothing and shifted poses outside the player frame.
		size += Vector2i(20, 24)
		rig.body.offset = Vector2(-size.x * 0.5, 2 - size.y)
		rig.body.texture = ResidentRider.sheet(look, size, cover.hframes, saddle, seated_lean, pedal_sway)
		cover.texture = resident_cover
		var shape: Dictionary = Wardrobe.Appearance.CATALOG.data.parts[look.body_shape]
		hand = Wardrobe.hand_for_skin(shape.hand_size, Wardrobe.colors(look))
	for palm in rig.hands:
		palm.texture = hand
	turn(vehicle.heading)


# Choose a painted torso pixel in the current pose. Reuse the local point as the bike moves.
func aim_point() -> Vector2:
	var body := rig.body
	if not _aim_offsets.has(body.frame):
		var rect := body.get_rect()
		var point := body.to_local(rig.hands[0].global_position.lerp(rig.hands[1].global_position, 0.5))
		point.y = floorf(point.y - 8.0)
		for x in range(floori(rect.position.x), ceili(rect.end.x)):
			point.x = x
			if body.is_pixel_opaque(point):
				var left := x
				while point.x < rect.end.x and body.is_pixel_opaque(point):
					point.x += 1
				point.x = floorf((left + point.x - 1) * 0.5)
				break
		_aim_offsets[body.frame] = point if body.is_pixel_opaque(point) else body.to_local(rig.hands[0].global_position)
	return body.to_global(_aim_offsets[body.frame])


func turn(heading: int) -> void:
	rig.body.frame_coords.y = heading
	cover.frame_coords = rig.body.frame_coords
	_place_hands()


func _place_hands() -> void:
	var angle := (rig.body.frame_coords.y - 2) * TAU / 8.0
	for hand: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		var side := 1 if hand == CharacterRig.Hand.LEFT else -1
		var target := Vector3(side * grip_center.x, grip_center.y, grip_center.z)
		if not hand_poses.is_empty():
			target = hand_poses[2 * rig.body.frame_coords.x + int(hand)]
		var ground := Vector2(target.x, target.y).rotated(angle)
		var grip_pixel := (2.0 * Vector2(ground.x, 0.6 * ground.y - 0.8 * target.z)).round()
		var behind := cover.texture == resident_cover and ground.y < Vector2(saddle.x, saddle.y).rotated(angle).y
		rig.pose_hand(hand, grip_pixel, 0, behind)


func roll(phase: int, steering := 0) -> void:
	var speed := minf(vehicle.velocity.length(), vehicle.get_real_velocity().length())
	var column := 0
	match motion:
		Motion.SCOOTER_LEAN:
			# A steady upright seat at rest, then two small shifts toward the bars.
			if speed >= 85:
				column = 2
			elif speed >= 32:
				column = 1
		Motion.CRUISER_PEDAL:
			if speed > 3:
				column = phase
		Motion.STEERING:
			if speed > 3 and steering != 0:
				column = 1 if steering < 0 else 2
	if rig.body.frame_coords.x == column:
		return
	rig.body.frame_coords.x = column
	cover.frame_coords.x = column
	if not hand_poses.is_empty():
		_place_hands()
