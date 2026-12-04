extends CanvasModulate

signal daylight_changed(strength: float)

const VenueLight := preload("res://street_props/nightlife/venue_light.gd")

const SUN_LAYERS := [&"SunShadow", &"SunShadows", &"Shadow", &"Shadows", &"Shade",
	&"RunShade", &"HouseShadow", &"CastShadow", &"ArcadeShade"]

var sun_strength := 1.0
var shadow_material := ShaderMaterial.new()
var _lamp_coverage := preload("res://street_props/nightlife/street_lamp_coverage.gd").new()
var beacon_strength := 0.0
var service_strength := 0.0

## One full day in real seconds. Zero holds the selected hour.
@export_range(0.0, 3600.0, 1.0, "or_greater") var day_seconds := 480.0
@export_range(0.0, 24.0, 0.05) var hour := 16.5

const DUSK := Color("#c19caa")
const NIGHT := Color("#4a547a")
var _elapsed := 0.0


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
	_elapsed += delta
	if _elapsed >= 0.1:
		apply_hour(hour + _elapsed * 24.0 / day_seconds)
		_elapsed = 0.0


func apply_hour(value: float) -> void:
	hour = fposmod(value, 24.0)
	# Use mirrored dawn and dusk ramps so lights also switch off gradually.
	var solar_hour := 12.0 + absf(hour - 12.0)
	var dusk := smoothstep(16.8, 18.9, solar_hour)
	var night := smoothstep(18.3, 20.2, solar_hour)
	var sunlight := 1.0 - smoothstep(16.8, 19.65, solar_hour)
	_lamp_coverage.set_process(sunlight < 1.0)
	if not is_equal_approx(sunlight, sun_strength):
		sun_strength = sunlight
		shadow_material.set_shader_parameter("sunlight", sunlight)
		daylight_changed.emit(sun_strength)
	color = Color.WHITE.lerp(DUSK, dusk).lerp(NIGHT, night)
	var beacons := smoothstep(17.35, 18.25, solar_hour)
	var service := smoothstep(18.45, 19.35, solar_hour)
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
