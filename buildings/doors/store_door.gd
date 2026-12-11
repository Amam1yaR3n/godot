class_name StorefrontDoor
extends Marker2D

const RECESSED_LEAF := preload("res://buildings/doors/recessed_leaf.gdshader")
const OPEN_SOUND := preload("res://buildings/doors/wood_door_open.wav")
const CLOSE_SOUND := preload("res://buildings/doors/wood_door_close.wav")

## Exposed opening in native pixels of one atlas frame, inside the fixed trim.
@export var aperture: Rect2i
## Optional silhouette for an arch, sloping wall, or scalloped awning.
@export var opening_shape: Texture2D
@export var approach := Vector2(0, 12)
@export var reach := 21.0
@export var threshold_half_width := 10.0
@export_file("*.tscn") var interior_scene: String
@export var travel_seconds := 0.32
var leaf: Sprite2D
var bank_address := Vector2.INF
var closed_for_recovery := false
var opened := false
var progress := 0.0
var _audio: AudioStreamPlayer2D


func _ready() -> void:
	leaf = $Leaf
	interior_scene = get_parent().get_meta(&"interior_scene", interior_scene)
	if not interior_scene.is_empty():
		add_to_group(&"enterable_doors")
	if is_in_group(&"bank_entrances"):
		bank_address = global_position
		if name == &"EastEntrance":
			bank_address = get_node("../WestEntrance").global_position
		var hours := get_tree().get_first_node_in_group(&"shop_hours")
		if hours:
			hours.shop_closure_changed.connect(_bank_hours_changed)
			closed_for_recovery = hours.bank_delivery.funds.reopening.has(bank_address)
	var lining := ShaderMaterial.new()
	lining.shader = RECESSED_LEAF
	lining.set_shader_parameter("bounds", Vector4i(aperture.position.x, aperture.position.y, aperture.end.x, aperture.end.y))
	if opening_shape:
		lining.set_shader_parameter("opening_shape", opening_shape)
	leaf.material = lining
	set_physics_process(false)


func _bank_hours_changed(address: Vector2, closed: bool) -> void:
	if bank_address != address:
		return
	if closed and opened:
		toggle()
	closed_for_recovery = closed


func toggle() -> void:
	if closed_for_recovery:
		return
	opened = not opened
	set_physics_process(true)


func threshold_position() -> Vector2:
	# Feet cross here, just outside the solid facade.
	return to_global(approach.normalized() * 8.0)


func action_label() -> String:
	if closed_for_recovery:
		return "暂停营业"
	return "关门" if opened else "开门"


func _physics_process(delta: float) -> void:
	var target := 1.0 if opened else 0.0
	var was_closed := progress == 0.0
	progress = move_toward(progress, target, delta / travel_seconds)
	if was_closed and progress > 0.0:
		_play_sound(OPEN_SOUND)
	elif not was_closed and progress == 0.0:
		_play_sound(CLOSE_SOUND)
	leaf.frame = roundi(smoothstep(0.0, 1.0, progress) * (leaf.hframes - 1))
	if progress == target:
		set_physics_process(false)


func _play_sound(sound: AudioStream) -> void:
	if not _audio:
		_audio = AudioStreamPlayer2D.new()
		_audio.max_distance = 320.0
		_audio.volume_db = -7.0
		add_child(_audio)
	_audio.stream = sound
	_audio.play()


static func nearby(player: CharacterBody2D) -> StorefrontDoor:
	var nearest: StorefrontDoor
	var best := INF
	for door: StorefrontDoor in player.get_tree().get_nodes_in_group(&"storefront_doors"):
		var offset := door.to_global(door.approach) - player.global_position
		var distance := offset.length_squared()
		if distance < best and distance <= door.reach * door.reach and not player.test_move(player.global_transform, offset):
			nearest = door
			best = distance
	return nearest
