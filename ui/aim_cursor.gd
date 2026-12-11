extends Node2D

const KILL_COLOR := Color("#ff574c")
const KNOCKOUT_COLOR := Color("#ffd358")

# Native regions of the four arms in the existing 29 x 29 reticle.
const ARMS := [Rect2(13,0,3,11), Rect2(18,13,11,3), Rect2(13,18,3,11), Rect2(0,13,11,3)]
const OUTWARD := [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]
const CENTER := Vector2(14, 14)
@export var texture: Texture2D
var fuse_steps := -1
var arm_offset := 0
var glass := 0
var glass_state := 0
var glass_level := 1
var _flash_left := 0.0
var _result_color := Color.TRANSPARENT
var _background_copy: BackBufferCopy
var _adaptive_material: ShaderMaterial
static var ring_arms := [
	PackedVector2Array([Vector2(-9,-4),Vector2(-9,-6),Vector2(-6,-9),Vector2(-4,-9)]),
	PackedVector2Array([Vector2(4,-9),Vector2(6,-9),Vector2(9,-6),Vector2(9,-4)]),
	PackedVector2Array([Vector2(9,4),Vector2(9,6),Vector2(6,9),Vector2(4,9)]),
	PackedVector2Array([Vector2(-4,9),Vector2(-6,9),Vector2(-9,6),Vector2(-9,4)])]

@onready var marker: Sprite2D = $HitMarker
@onready var timer: Timer = $MarkerTimer


func place(actor: CharacterRig, target: Vector2, touch_aim: bool) -> void:
	var canvas := actor.get_canvas_transform()
	var point := canvas * target
	var view := get_viewport_rect()
	if touch_aim and not view.has_point(point):
		# Keep a distant contact visible in its direction at the edge of the screen.
		var bounds := view.grow(-14.0)
		var center := (canvas * actor.to_global(actor.aim_center)).clamp(bounds.position, bounds.end)
		var offset := point - center
		var edge := point.clamp(bounds.position, bounds.end)
		var fraction := 1.0
		if not is_zero_approx(offset.x):
			fraction = minf(fraction, (edge.x - center.x) / offset.x)
		if not is_zero_approx(offset.y):
			fraction = minf(fraction, (edge.y - center.y) / offset.y)
		point = center + offset * fraction
	global_position = get_canvas_transform().affine_inverse() * point


func _ready() -> void:
	set_process(false)


func _process(delta: float) -> void:
	_flash_left -= delta
	if _flash_left <= 0.0:
		set_process(false)
		queue_redraw()


func _adaptive_outline(enabled: bool) -> void:
	if enabled and not _background_copy:
		_background_copy = BackBufferCopy.new()
		# The compatibility renderer can sample an older canvas outside its partial copy
		# under viewport stretch. Only request a fresh frame while this glass is active.
		_background_copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		_background_copy.show_behind_parent = true
		add_child(_background_copy)
		_adaptive_material = ShaderMaterial.new()
		_adaptive_material.shader = preload("res://ui/adaptive_reticle.gdshader")
	if _background_copy:
		_background_copy.visible = enabled
	material = _adaptive_material if enabled else null


func set_spread_radius(radius: float) -> void:
	var next := maxi(0, roundi(radius))
	if next != arm_offset:
		arm_offset = next
		queue_redraw()


func set_glass(variant: int, cooldown: float, interval: float, rounds: int, level := 1) -> void:
	var state := 0
	if variant == 2:
		var steps := 4 if level == 1 else 8
		state = clampi(floori(steps * (1.0 - cooldown / interval)), 0, steps)
		if level == 3 and glass == 2 and glass_level == 3 and glass_state < steps and state == steps:
			_flash_left = 0.15
			set_process(true)
	elif variant == 3:
		state = rounds if level == 3 else mini(rounds, 3 if level == 1 else 5)
	if variant != glass or level != glass_level:
		_adaptive_outline(variant == 1 and level >= 2)
		_flash_left = 0.0
		set_process(false)
		clear_hit_result()
	if variant != glass or state != glass_state or level != glass_level:
		glass = variant
		glass_level = level
		glass_state = state
		queue_redraw()


func set_fuse(fraction: float) -> void:
	var steps := ceili(clampf(fraction, 0.0, 1.0) * 24) if fraction >= 0.0 else -1
	if fuse_steps != steps:
		fuse_steps = steps
		queue_redraw()


func _draw() -> void:
	var pale := Color("#e1e1d8")
	var dark := Color("#42494a")
	if fuse_steps >= 0:
		draw_arc(Vector2.ZERO, 16, 0, TAU, 32, dark, 3)
		if fuse_steps > 0:
			draw_arc(Vector2.ZERO, 16, -PI / 2, TAU * fuse_steps / 24 - PI / 2, fuse_steps + 1, pale, 2)
		draw_rect(Rect2(-1, -1, 3, 3), pale)
		return
	if glass == 1:
		if _result_color.a > 0.0:
			for corner in [Vector2(-1,-1), Vector2(1,-1), Vector2(1,1), Vector2(-1,1)]:
				draw_line(corner * 10, corner * 13, _result_color, 2)
		for direction: Vector2 in OUTWARD:
			draw_line(direction*4,direction*10,dark,3)
			draw_line(direction*4,direction*10,pale,1)
		return
	if glass == 2:
		for i in ring_arms.size():
			draw_polyline(ring_arms[i],dark,3)
			if glass_level == 1:
				draw_polyline(ring_arms[i], pale if i < glass_state else Color("#778484"), 1)
			else:
				var arm: PackedVector2Array = ring_arms[i]
				var midpoint := (arm[1] + arm[2]) * 0.5
				var dim := Color("#56605e")
				draw_polyline(PackedVector2Array([arm[0], arm[1], midpoint]), pale if i * 2 < glass_state else dim, 1)
				draw_polyline(PackedVector2Array([midpoint, arm[2], arm[3]]), pale if i * 2 + 1 < glass_state else dim, 1)
				if _flash_left > 0:
					draw_line(arm[1] * 1.3, arm[2] * 1.3, Color.WHITE, 2)
		return
	if glass == 3:
		draw_line(Vector2(0,-9),Vector2.ZERO,dark,3)
		draw_line(Vector2(0,-9),Vector2.ZERO,pale,1)
		if glass_state == 0:
			draw_rect(Rect2(-4,5,8,4),pale,false,1)
		elif glass_level == 3 or glass_state <= (2 if glass_level == 1 else 4):
			for i in glass_state:
				var pos := Vector2((i % 5) * 4 - 2 * (mini(glass_state, 5) - 1), 6 + floori(i / 5.0) * 4)
				draw_rect(Rect2(pos - Vector2.ONE, Vector2(4, 4)), dark)
				draw_rect(Rect2(pos, Vector2(2, 2)), Color("#e2c589"))
		return
	if arm_offset == 0:
		draw_texture(texture, -CENTER)
		return
	for i in ARMS.size():
		var region: Rect2 = ARMS[i]
		var position: Vector2 = region.position - CENTER + OUTWARD[i] * arm_offset
		draw_texture_rect_region(texture, Rect2(position, region.size), region)


func show_hit_result(killed: bool) -> void:
	marker.visible = glass != 1 or glass_level < 3
	if not marker.visible:
		_result_color = KILL_COLOR if killed else KNOCKOUT_COLOR
		queue_redraw()
	marker.self_modulate = KILL_COLOR if killed else KNOCKOUT_COLOR
	timer.start()


func clear_hit_result() -> void:
	timer.stop()
	marker.hide()
	if _result_color.a > 0:
		_result_color = Color.TRANSPARENT
		queue_redraw()
