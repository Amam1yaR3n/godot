extends Sprite2D

const PlayerVitals := preload("res://characters/polo_man/vitals.gd")
const REACH := 23.0
const HAND := CharacterRig.Hand.RIGHT
const USE_DURATION := 0.9
const AT_MOUTH := 0.20

@export var item_name: String
@export var buff: PlayerVitals.Buff
@export var use_label: String
@export var use_sound: AudioStream
@export var use_at_torso := false
@export var shows_clock := false
@export var drops_when_hit := true
@export var side_texture: Texture2D
@export var back_texture: Texture2D

var held_sprite: Sprite2D
var _audio: AudioStreamPlayer2D
var consuming := false
var elapsed := 0.0


func reachable(player: CharacterRig) -> bool:
	var offset := global_position - player.global_position
	return visible and offset.length_squared() <= REACH * REACH and not player.test_move(player.global_transform, offset)


func take_in_hand(player: CharacterRig) -> void:
	hide()
	held_sprite = Sprite2D.new()
	held_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	player.grip(HAND).add_child(held_sprite)
	held_sprite.scale = Vector2.ONE / player.global_scale
	if use_sound:
		_audio = AudioStreamPlayer2D.new()
		_audio.stream = use_sound
		_audio.max_distance = 180.0
		held_sprite.add_child(_audio)
		held_sprite.hidden.connect(_audio.stop)
	consuming = false
	elapsed = 0.0
	advance_hold(player, 0.0)


func transfer_hand(previous: CharacterRig, next: CharacterRig) -> void:
	previous.rest_hand(HAND)
	held_sprite.reparent(next.grip(HAND), false)
	held_sprite.scale = Vector2.ONE / next.global_scale
	advance_hold(next, 0.0)


func advance_hold(player: CharacterRig, delta: float) -> bool:
	var facing := player.facing
	var side := facing == CharacterRig.Facing.LEFT or facing == CharacterRig.Facing.RIGHT
	if facing == CharacterRig.Facing.FRONT and back_texture:
		held_sprite.texture = back_texture
	elif side and side_texture:
		held_sprite.texture = side_texture
	else:
		held_sprite.texture = texture
	held_sprite.flip_h = side_texture != null and facing == CharacterRig.Facing.LEFT
	held_sprite.position = Vector2(0, -roundf(held_sprite.texture.get_height() * 0.6))

	var carry := Vector2(-21, -22)
	var target := Vector2(-5, -32)
	if facing == CharacterRig.Facing.BACK:
		carry.x = 22
		target.x = 8
	elif side:
		var direction := -1 if facing == CharacterRig.Facing.LEFT else 1
		carry.x = direction * 17
		target.x = direction * 24
	if use_at_torso:
		target = Vector2(signf(carry.x) * 11, -18)
	var lift := 0.0
	if consuming:
		var before := elapsed
		elapsed += delta
		lift = smoothstep(0.0, AT_MOUTH, elapsed) - smoothstep(0.68, USE_DURATION, elapsed)
		if _audio and before < AT_MOUTH and elapsed >= AT_MOUTH:
			_audio.play()
	player.pose_hand(HAND, carry.lerp(target, lift).round(), 0, facing in [CharacterRig.Facing.LEFT, CharacterRig.Facing.BACK])
	return consuming and elapsed >= USE_DURATION


func finish_use(player: CharacterRig, completed: bool, vitals: PlayerVitals = null) -> void:
	if held_sprite == null:
		return
	consuming = false
	elapsed = 0.0
	held_sprite.queue_free()
	held_sprite = null
	if completed and not shows_clock:
		queue_free()
		if vitals:
			apply_effect(vitals)
	else:
		var beside := Vector2(signf(player.hands[HAND].position.x) * 13, 5)
		global_position = player.global_position
		if not player.test_move(player.global_transform, beside):
			global_position += beside
		show()
	player.rest_hand(HAND)


func apply_effect(vitals: PlayerVitals) -> void:
	if buff:
		vitals.consume(buff)
