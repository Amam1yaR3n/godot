extends CanvasModulate

signal daylight_changed(strength: float)
signal time_advanced

const VenueLight := preload("res://street_props/nightlife/venue_light.gd")

const SUN_LAYERS := [&"SunShadow", &"SunShadows", &"Shadow", &"Shadows", &"Shade",
	&"RunShade", &"HouseShadow", &"CastShadow", &"ArcadeShade"]

var sun_strength := 1.0
var shadow_material := ShaderMaterial.new()
var _lamp_coverage := preload("res://street_props/nightlife/street_lamp_coverage.gd").new()
var beacon_strength := 0.0
var service_strength := 0.0

## One full day in real seconds. Zero holds the selected hour.
@export_range(0.0, 3600.0, 1.0, "or_greater") var day_seconds := 3600.0
@export_range(0.0, 24.0, 0.05) var hour := 16.5

const DUSK := Color("#c19caa")
const NIGHT := Color("#4a547a")
# Center daylight on noon: 05:00–19:00 is 35 minutes of the one-hour cycle.
const DAYLIGHT_HOURS := 14.0
var elapsed_days := 0.0
var time_multiplier := 1.0
var _elapsed := 0.0
var _pending_days := 0.0


func _init() -> void:
	add_child(_lamp_coverage)
	shadow_material.shader = preload("res://world/day_shadow.gdshader")


func initialize_light(light: Node) -> void:
	if light is PointLight2D and light.is_in_group(&"street_lamps"):
		_lamp_coverage.track(light)
	if light is VenueLight and light.day_shadow:
		light.day_shadow.material = shadow_material
	if light.is_in_group(&"street_service"):
		light.set_strength(service_strength)
	elif light.is_in_group(&"street_beacons"):
		light.set_strength(beacon_strength)


func _ready() -> void:
	shadow_material.set_shader_parameter("lamp_coverage", _lamp_coverage.get_texture())
	get_tree().node_added.connect(_node_added)
	for item: CanvasItem in get_parent().find_children("*", "CanvasItem", true, false):
		_bind_item(item)
	apply_hour(hour)


func _exit_tree() -> void:
	if get_tree().node_added.is_connected(_node_added):
		get_tree().node_added.disconnect(_node_added)


func _node_added(item: Node) -> void:
	if item is CanvasItem and get_parent().is_ancestor_of(item):
		_bind_item(item)


func _bind_item(item: CanvasItem) -> void:
	if item.name in SUN_LAYERS and item.z_index < 0:
		item.material = shadow_material
	elif item.has_method(&"set_strength"):
		if item.is_node_ready():
			initialize_light(item)
		else:
			item.ready.connect(initialize_light.bind(item), CONNECT_ONE_SHOT)


func _process(delta: float) -> void:
	if day_seconds <= 0.0:
		return
	var days := delta * time_multiplier / day_seconds
	elapsed_days += days
	_pending_days += days
	_elapsed += delta
	if _elapsed >= 0.1:
		_elapsed = 0.0
		var next_hour := hour + _pending_days * 24.0
		_pending_days = 0.0
		apply_hour(next_hour)
		time_advanced.emit()


func set_managed_lamp_coverage(managed: bool) -> void:
	_lamp_coverage.managed = managed
	_lamp_coverage.set_process(not managed and sun_strength < 1.0)


func apply_hour(value: float) -> void:
	hour = fposmod(value, 24.0)
	# Use mirrored dawn and dusk ramps so lights also switch off gradually.
	var twilight_offset := absf(hour - 12.0) - DAYLIGHT_HOURS * 0.5
	var dusk := smoothstep(-1.4, 0.7, twilight_offset)
	var night := smoothstep(0.1, 2.0, twilight_offset)
	var sunlight := 1.0 - smoothstep(-1.4, 1.4, twilight_offset)
	_lamp_coverage.set_process(not _lamp_coverage.managed and sunlight < 1.0)
	if not is_equal_approx(sunlight, sun_strength):
		sun_strength = sunlight
		shadow_material.set_shader_parameter("sunlight", sunlight)
		daylight_changed.emit(sun_strength)
	color = Color.WHITE.lerp(DUSK, dusk).lerp(NIGHT, night)
	var beacons := smoothstep(-0.85, 0.05, twilight_offset)
	var service := smoothstep(0.25, 1.15, twilight_offset)
	if beacons != beacon_strength:
		beacon_strength = beacons
		_set_lights(&"street_beacons", beacons)
	if service != service_strength:
		service_strength = service
		_set_lights(&"street_service", service)


func _set_lights(group: StringName, strength: float) -> void:
	for light in get_tree().get_nodes_in_group(group):
		if get_parent().is_ancestor_of(light):
			light.set_strength(strength)
