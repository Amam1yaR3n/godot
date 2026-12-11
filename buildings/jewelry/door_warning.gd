extends Node2D
## Entrance reflections in room space, and a soft rim on the screen edge toward the door.
const AUDIBLE_DISTANCE := 640.0
const LIGHT_DISTANCE := 260.0
const RED := Color(0.92,0.25,0.30,0.47)
const BLUE := Color(0.25,0.47,0.93,0.47)
var elapsed := 0.0
var lights := false
var siren := AudioStreamPlayer.new()
var door: Vector2
var relative_direction := Vector2.DOWN


func _ready() -> void:
	z_index = 5
	siren.stream = preload("res://vehicles/sheriff_cruiser/siren.ogg")
	siren.volume_db = -23
	add_child(siren)


func advance(delta: float, siren_distance: float, cruiser_distance: float, entrance: Vector2, visitor: Vector2) -> void:
	elapsed += delta
	door = entrance
	relative_direction = visitor.direction_to(door)
	if relative_direction.is_zero_approx():
		relative_direction = Vector2.DOWN
	var audible := siren_distance <= AUDIBLE_DISTANCE
	if audible:
		siren.volume_db = lerpf(-12, -28, clampf(siren_distance / AUDIBLE_DISTANCE, 0, 1))
		if not siren.playing:
			siren.play()
	elif siren.playing:
		siren.stop()
	var had_lights := lights
	lights = cruiser_distance <= LIGHT_DISTANCE
	if lights or had_lights:
		queue_redraw()


func _draw() -> void:
	if not lights:
		return
	var mix := 0.5 + 0.5 * sin(elapsed * 5.0)
	var color := RED.lerp(BLUE, mix)
	var dim := Color(color, 0)
	var corners := PackedVector2Array([door+Vector2(-23,0),door+Vector2(23,0),door+Vector2(37,-34),door+Vector2(-35,-34)])
	draw_polygon(corners, PackedColorArray([color,color,dim,dim]))
	var view := get_viewport_rect().size
	var half := view * 0.5
	var ray := relative_direction
	var reach := minf(half.x/maxf(0.001,absf(ray.x)),half.y/maxf(0.001,absf(ray.y)))
	var edge := half + ray*reach
	var normal := Vector2(signf(ray.x),0) if absf(edge.x-half.x)/half.x > 0.999 else Vector2(0,signf(ray.y))
	var tangent := normal.orthogonal()
	var pts := PackedVector2Array([edge-tangent*62,edge,edge+tangent*62,edge-normal*16])
	draw_polygon(get_global_transform_with_canvas().affine_inverse()*pts, PackedColorArray([dim,color,dim,dim]))
