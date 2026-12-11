extends Node2D

signal exploded(at: Vector2, item: Texture2D)

const Guns := preload("res://characters/polo_man/arsenal.gd")
const Blast := preload("res://characters/items/explosives/blast.png")
const StickyBlast := preload("res://characters/items/explosives/sticky_blast.png")
const Primed := preload("res://characters/items/explosives/grenade_primed.png")
const GrenadeSound := preload("res://characters/items/explosives/grenade_blast.wav")
const StickySound := preload("res://characters/items/explosives/sticky_blast.wav")
const FUSE := 3.0
const Motion := preload("res://characters/items/explosives/throw_motion.gd")
const RingArt := preload("res://characters/items/explosives/pull_ring.png")
const PIN_FREE := 0.12
const FRAMES := 12
const WARNING_PERIOD := 0.75
const WARNING_FLASH := 0.14
enum State { HELD, FLIGHT, GROUND, BURST }

var state := State.HELD
var item: Texture2D
var fuse := FUSE
var elapsed := 0.0
var motion: Motion
var probe: StaticBody2D
var contact: KinematicCollision2D
var pin: Sprite2D
var hand_center := Vector2.ZERO
var aim_target := Vector2.ZERO
var preview := PackedVector2Array()
var preview_end := Vector2.ZERO
var preview_due := 0.0
var step_time := 0.0
var carrier: CharacterRig
var picture := Sprite2D.new()
var warning_light: Sprite2D
var warning_sound: AudioStreamPlayer2D
var warning_timer: Timer


func arm(kind: Texture2D, actor: CharacterRig, at: Vector2) -> void:
	item = kind
	carrier = actor
	global_position = at
	z_index = actor.z_index
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.texture = Primed if kind == Guns.GRENADE else kind
	picture.scale = actor.global_scale
	add_child(picture)
	if kind == Guns.STICKY:
		state = State.GROUND
		_start_sticky_warning()
		set_physics_process(false)
	else:
		picture.hide()
		z_index = actor.z_index - 1
		motion = Motion.new()
		contact = KinematicCollision2D.new()
		probe = StaticBody2D.new()
		probe.collision_layer = 0
		probe.collision_mask = 1
		var circle := CircleShape2D.new()
		circle.radius = 2.5
		var shape := CollisionShape2D.new()
		shape.shape = circle
		probe.add_child(shape)
		add_child(probe)
		probe.add_collision_exception_with(actor)
		pin = Sprite2D.new()
		pin.texture = RingArt
		pin.position = Vector2(4, -6)
		carrier.grip(CharacterRig.Hand.LEFT).add_child(pin)
		pin.hide()
		hand_center = carrier.grip(CharacterRig.Hand.RIGHT).global_position
		aim_target = at


func _start_sticky_warning() -> void:
	warning_light = Sprite2D.new()
	warning_light.texture = preload("res://characters/items/explosives/sticky_warning.png")
	warning_light.position = Vector2(-1, 2)
	picture.add_child(warning_light)
	warning_light.hide()
	warning_sound = AudioStreamPlayer2D.new()
	warning_sound.stream = preload("res://characters/items/explosives/sticky_beep.wav")
	warning_sound.max_distance = 320.0
	warning_sound.volume_db = -5.0
	add_child(warning_sound)
	warning_timer = Timer.new()
	warning_timer.one_shot = true
	add_child(warning_timer)
	warning_timer.timeout.connect(_toggle_sticky_warning)
	_toggle_sticky_warning()


func _toggle_sticky_warning() -> void:
	warning_light.visible = not warning_light.visible
	if warning_light.visible:
		warning_sound.play()
		warning_timer.start(WARNING_FLASH)
	else:
		warning_timer.start(WARNING_PERIOD - WARNING_FLASH)


func pose_aim(target: Vector2, held: Sprite2D) -> void:
	if aim_target.distance_squared_to(target) > 20.0 * 20.0:
		preview_due = 0.0
	aim_target = target
	var forward := carrier.to_global(carrier.aim_center).direction_to(target)
	var across := forward.orthogonal()
	var age := FUSE - fuse
	var shoulder_side := Vector2(-forward.y, 0.0)
	var gather := carrier.aim_center + shoulder_side * 18.0 + forward * 13.0 + Vector2.UP * 5.0
	var rear := carrier.aim_center + Vector2(-28.0 * forward.x, -12.0 * forward.y) + shoulder_side * 25.0 + Vector2.UP * 15.0
	var wrist := gather.lerp(rear, smoothstep(PIN_FREE, 0.40, age)).round()
	carrier.pose_hand(CharacterRig.Hand.RIGHT, wrist, -0.18 * forward.x, false)
	held.scale.y = 1.0
	held.texture = Primed if age >= PIN_FREE else item
	hand_center = held.to_global(held.offset + held.texture.get_size() * 0.5)
	# Align the loose ring with the attached ring on the exact transfer frame.
	var socket := carrier.to_local(held.to_global(held.offset + Vector2(10, 2))) - pin.position
	var lead := carrier.aim_center + forward * 25.0 - shoulder_side * 17.0 + Vector2.DOWN * 3.0
	var fingers := socket.lerp(lead, smoothstep(PIN_FREE, 0.34, age))
	if age < PIN_FREE:
		fingers += -across * 12.0 * (1.0 - smoothstep(0.0, 0.09, age))
	carrier.pose_hand(CharacterRig.Hand.LEFT, fingers.round(), 0.0, false)
	pin.visible = age >= PIN_FREE


func _drop_pin() -> void:
	if not pin:
		return
	var loose := pin
	pin = null
	loose.reparent(get_parent(), true)
	loose.z_index = carrier.z_index
	loose.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	loose.show()
	var ground_y := carrier.global_position.y
	var drift := signf(loose.global_position.x - carrier.global_position.x) * 5.0
	var drop := loose.create_tween()
	drop.tween_property(loose, "global_position", Vector2(loose.global_position.x + drift, ground_y), 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	drop.parallel().tween_property(loose, "rotation", 1.3, 0.24)
	drop.tween_interval(0.7)
	drop.tween_callback(loose.queue_free)
	carrier.rest_hand(CharacterRig.Hand.LEFT)


func _launch(path: Motion, target: Vector2, dropped: bool) -> void:
	# Lift the map footprint to the exact center of the item in the grip.
	var lift := 32.0 * carrier.global_scale.y
	var start := hand_center + Vector2.DOWN * lift
	var offset := start - carrier.global_position
	if not offset.is_zero_approx() and probe.test_move(Transform2D(0.0, carrier.global_position), offset, contact, 0.05):
		start = carrier.global_position + contact.get_travel()
		lift = maxf(0.0, start.y - hand_center.y)
	path.launch(start, lift, target, dropped)


func put_away(inventory: Guns) -> bool:
	if item != Guns.GRENADE or state != State.HELD or is_queued_for_deletion():
		return false
	set_physics_process(false)
	hide()
	pin.free()
	pin = null
	carrier.rest_hand(CharacterRig.Hand.LEFT)
	queue_free()
	inventory.return_grenade()
	return true


func toss(target: Vector2, dropped := false) -> void:
	if state != State.HELD:
		return
	_launch(motion, target, dropped)
	global_position = motion.ground
	picture.position = Vector2.UP * motion.height
	picture.show()
	z_index = carrier.z_index
	_drop_pin()
	preview.clear()
	state = State.FLIGHT
	queue_redraw()


## Restore an already thrown grenade when its interior is instantiated again.
func resume_throw(path: Motion, remaining: float, angle: float) -> void:
	pin.free()
	pin = null
	motion = path
	fuse = remaining
	global_position = path.ground
	picture.position.y = -path.height
	picture.rotation = angle
	picture.show()
	z_index = carrier.z_index
	state = State.GROUND if path.settled() else State.FLIGHT


func _forecast() -> void:
	var path := Motion.new()
	_launch(path, aim_target, false)
	preview.clear()
	# Ground velocity is constant until the first contact, so one swept circle
	# covers the entire airborne segment, including obstacles between dots.
	var duration := minf(Motion.FIRST_FLIGHT, maxf(0.0, fuse))
	var travel := path.velocity * duration
	if not travel.is_zero_approx() and probe.test_move(Transform2D(0.0, path.ground), travel, contact, 0.05):
		duration = clampf(contact.get_travel().dot(path.velocity) / path.velocity.length_squared(), 0.0, duration)
	var spacing := 4.0 * Motion.STEP
	for index in range(1, ceili(duration / spacing)):
		var sample := to_local(path.projected_after(index * spacing))
		if preview.is_empty() or preview[-1].distance_squared_to(sample) >= 9.0:
			preview.append(sample)
	preview_end = to_local(path.projected_after(duration))
	preview.append(preview_end)
	queue_redraw()


func _physics_process(delta: float) -> void:
	if state == State.BURST:
		elapsed += delta
		if elapsed >= 0.72:
			queue_free()
		else:
			picture.frame = mini(FRAMES - 1, floori(elapsed * FRAMES / 0.72))
		return
	if state == State.HELD:
		global_position = carrier.global_position
		preview_due -= delta
		if preview_due <= 0.0:
			_forecast()
			preview_due = 0.10
	elif state == State.FLIGHT:
		step_time += minf(delta, fuse)
		while step_time + 0.000001 >= Motion.STEP and not motion.settled():
			motion.advance(probe, contact)
			step_time -= Motion.STEP
		global_position = motion.ground
		picture.position.y = -motion.height
		picture.rotation += delta * (motion.velocity.length() * 0.035 + absf(motion.rise) * 0.012)
		if motion.settled():
			state = State.GROUND
		queue_redraw()
	fuse -= delta
	if fuse <= 0.0:
		detonate()


func detonate() -> void:
	if state == State.BURST or is_queued_for_deletion():
		return
	if state == State.HELD:
		global_position = carrier.global_position
	var lift := picture.position.y
	if state == State.HELD:
		lift = hand_center.y - global_position.y
		picture.position.x = hand_center.x - global_position.x
		_drop_pin()
	if warning_timer:
		warning_timer.stop()
		warning_light.hide()
		warning_sound.stop()
	state = State.BURST
	z_index = carrier.z_index
	elapsed = 0.0
	picture.texture = StickyBlast if item == Guns.STICKY else Blast
	picture.hframes = FRAMES
	picture.frame = 0
	picture.rotation = 0.0
	picture.scale = Vector2(1.0, 1.0) if item == Guns.GRENADE else Vector2(0.9, 1.1)
	picture.position.y = lift - 22.0 * picture.scale.y
	picture.show()
	queue_redraw()
	set_physics_process(true)
	var sound := AudioStreamPlayer2D.new()
	sound.stream = StickySound if item == Guns.STICKY else GrenadeSound
	sound.bus = &"Explosions"
	sound.volume_db = -6.0
	sound.max_distance = 560
	# The spatial sound finishes independently of the shorter sprite animation.
	get_parent().add_child(sound)
	sound.global_position = global_position
	sound.finished.connect(sound.queue_free)
	sound.play()
	exploded.emit(global_position, item)


func _draw() -> void:
	if state == State.HELD and not preview.is_empty():
		for point in preview:
			draw_rect(Rect2(point.round() - Vector2.ONE, Vector2(3, 3)), Color("#41474baa"))
			draw_rect(Rect2(point.round(), Vector2.ONE), Color("#f1f0dd"))
		var end := preview_end.round()
		draw_line(end - Vector2(3, 0), end + Vector2(3, 0), Color.WHITE, 1)
		draw_line(end - Vector2(0, 3), end + Vector2(0, 3), Color.WHITE, 1)
	elif state == State.FLIGHT:
		draw_rect(Rect2(-3, -1, 6, 2), Color("#48393c88"))
