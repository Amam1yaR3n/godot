extends Node2D

const LIFETIME := 0.39
const SPACING := 4.0
const TURN_LENGTH := 68.0

var positions := PackedVector2Array()
var births := PackedFloat32Array()
var starts := PackedByteArray()
var tangents := PackedVector2Array()
var now := 0.0
var new_stroke := true
var last_direction := Vector2.ZERO
var last_center := Vector2.ZERO


func _ready() -> void:
	set_physics_process(false)


func end_stroke() -> void:
	new_stroke = true


func trace(tip: Vector2, direction: Vector2, center: Vector2) -> void:
	if not positions.is_empty():
		var alignment := last_direction.dot(direction)
		if alignment < -0.85 or center.distance_to(last_center) > TURN_LENGTH:
			new_stroke = true
		if not new_stroke:
			if center.distance_to(last_center) < SPACING:
				return
			var tail_shift := (tip - positions[-1]) - (center - last_center)
			if alignment < .995 or tail_shift.length_squared() > SPACING * SPACING:
				_round_turn(tip, direction)
	positions.append(tip)
	tangents.append(direction)
	births.append(now)
	starts.append(int(new_stroke))
	last_direction = direction
	last_center = center
	new_stroke = false
	set_physics_process(true)
	queue_redraw()


# Redistribute the short section of silk nearest the cloud when its painted tail
# changes sides. The far end keeps both its world position and its incoming tangent.
func _round_turn(tip: Vector2, direction: Vector2) -> void:
	var first := positions.size() - 1
	var length := 0.0
	while first > 0 and not starts[first] and length < TURN_LENGTH:
		length += positions[first].distance_to(positions[first-1])
		first -= 1
	var origin := positions[first]
	var reach := minf(origin.distance_to(tip) * .45, TURN_LENGTH * .60)
	var control_in := origin + tangents[first] * reach
	var control_out := tip - direction * reach
	var count := positions.size() - first
	var control_length := 2.0 * reach + control_in.distance_to(control_out)
	var sections := clampi(ceili(control_length / 5.0), 5, 24)
	# A turn just after ignition may have little history. Give even that short
	# stroke enough sections to round the corner without extending its lifetime.
	if count < sections:
		var birth := births[first]
		positions.resize(first+sections)
		tangents.resize(first+sections)
		births.resize(first+sections)
		starts.resize(first+sections)
		count = sections
		for i in range(1,count):
			births[first+i] = lerpf(birth, now, float(i) / count)
			starts[first+i] = 0
	for i in range(1,count):
		var u := float(i) / count
		positions[first+i] = origin.bezier_interpolate(control_in, control_out, tip, u)
		tangents[first+i] = origin.bezier_derivative(control_in, control_out, tip, u).normalized()


func _physics_process(delta: float) -> void:
	now += delta
	while not births.is_empty() and now - births[0] >= LIFETIME:
		births.remove_at(0)
		positions.remove_at(0)
		tangents.remove_at(0)
		starts.remove_at(0)
	if births.is_empty():
		now = 0.0
		new_stroke = true
		set_physics_process(false)
	queue_redraw()


func _draw() -> void:
	draw_set_transform_matrix(global_transform.affine_inverse())
	# Each sample supplies one pair of shared edge vertices, including at bends.
	var indices := PackedInt32Array()
	for i in range(1,positions.size()):
		if not starts[i]:
			var k := 2*i
			indices.append_array(PackedInt32Array([k-2,k-1,k, k,k-1,k+1]))
	if indices.is_empty():
		return
	for strand in 2:
		var vertices := PackedVector2Array()
		var colors := PackedColorArray()
		for i in positions.size():
			var t := clampf((now-births[i])/LIFETIME, 0.0, 1.0)
			var normal := tangents[i].orthogonal()
			var drift := (2.0 + 1.7*strand) * sin(now*4.2 + t*6.8 + strand*.8) * smoothstep(0.0, .38, t)
			var center := positions[i] + normal*drift + Vector2(0, 4.0*t*t)
			var ink := Color(1.0,0.79,0.39,(1.0-t)*0.88)
			var width := 2.5*(1.0-t)+0.25
			if strand == 1:
				center += normal * (2.0 + 3.0*sin(t*PI))
				width *= .43
				ink = Color(1.0,0.90,0.63,maxf(0.0,1.0-t*1.25)*.72)
			var edge := normal * width
			vertices.append((center-edge).snapped(Vector2(.5,.5)))
			vertices.append((center+edge).snapped(Vector2(.5,.5)))
			colors.append(ink)
			colors.append(ink)
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), indices, vertices, colors)
