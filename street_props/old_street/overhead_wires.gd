@tool
extends Sprite2D

const UtilityPole = preload("res://street_props/old_street/utility_pole.gd")
const WIRE_COLORS = [Color("#6a6960"), Color("#535951"), Color("#4b4e49")]

## Connect poles in street order. Each adjacent pair makes one independent span.
@export var poles: Array[NodePath] = []:
	set(value):
		poles = value
		if is_node_ready():
			_bind_poles.call_deferred()

var _anchors: Array[UtilityPole] = []
var _dirty := false

func _ready() -> void:
	set_notify_transform(true)
	if Engine.is_editor_hint():
		get_parent().child_order_changed.connect(_bind_poles, CONNECT_DEFERRED)
	_bind_poles.call_deferred()

func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED and is_node_ready():
		_schedule_redraw()

func _bind_poles() -> void:
	if not is_inside_tree():
		return
	for pole in _anchors:
		if is_instance_valid(pole) and pole.attachments_changed.is_connected(_schedule_redraw):
			pole.attachments_changed.disconnect(_schedule_redraw)
	_anchors.clear()
	for path in poles:
		var pole := get_node_or_null(path) as UtilityPole if not path.is_empty() else null
		_anchors.append(pole)
		if pole and not pole.attachments_changed.is_connected(_schedule_redraw):
			pole.attachments_changed.connect(_schedule_redraw)
	_schedule_redraw()

func _schedule_redraw() -> void:
	if not _dirty:
		_dirty = true
		_redraw.call_deferred()

func _redraw() -> void:
	_dirty = false
	if not is_inside_tree():
		return
	var strands: Array[PackedVector2Array] = []
	var bounds := Rect2i()
	var has_points := false
	for pair in range(1, _anchors.size()):
		var a := _anchors[pair - 1]
		var b := _anchors[pair]
		if not is_instance_valid(a) or not is_instance_valid(b):
			continue
		for strand in WIRE_COLORS.size():
			var start := to_local(a.wire_anchor(strand)).round()
			var end := to_local(b.wire_anchor(strand)).round()
			var delta := end - start
			var sag := clampf(delta.length() * (0.047 + strand * 0.004), 0.0, 23.0)
			# Sampling at most one pixel per axis preserves diagonal connections and both pins.
			var steps := maxi(1, ceili(maxf(absf(delta.x), absf(delta.y) + 4.0 * sag)))
			var pixels := PackedVector2Array()
			for step in range(steps + 1):
				var t := float(step) / steps
				var point := (start + delta*t + Vector2.DOWN*(4.0*sag*t*(1.0-t))).round()
				if pixels.is_empty() or pixels[-1] != point:
					pixels.append(point)
					if has_points:
						bounds = bounds.expand(Vector2i(point))
					else:
						bounds = Rect2i(Vector2i(point), Vector2i.ZERO)
						has_points = true
			strands.append(pixels)
	if not has_points:
		texture = null
		return
	var image := Image.create_empty(bounds.size.x+1, bounds.size.y+1, false, Image.FORMAT_RGBA8)
	for i in strands.size():
		for point in strands[i]:
			image.set_pixelv(Vector2i(point)-bounds.position, WIRE_COLORS[i % WIRE_COLORS.size()])
	centered = false
	offset = Vector2(bounds.position)
	texture = ImageTexture.create_from_image(image)
