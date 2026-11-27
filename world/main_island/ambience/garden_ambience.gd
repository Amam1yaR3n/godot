extends AudioStreamPlayer2D

# The planted areas of the island share a single voice per ambient sound type.
const PARKS := [
	"ChapelGarden", "CanalCommon", "OrchardGreen", "CapePicnicGreen", "LagoonCommon",
	"HeadlandGrove", "BayWoodlandWalk", "CollegeCommon", "KeepersCommon",
	"ShorebirdCommon", "BluffCommon", "InletGardens",
]
const YARDS := [
	"CapeHouseGardens", "OldTownGardens", "GroveGardens", "BayTerraceGardens",
	"TowerGardens", "DuneCottages", "DuneHouseGardens", "WindwardGardens",
]
const START_RADIUS := 130.0
const FADE_RADIUS := 185.0

@onready var listener: Node2D = $"../Objects/PoloMan"
@onready var near_gain := volume_linear
var sites: Dictionary[Vector2, bool] = {} # True for a residential garden.
var _park_calls: Array
var _yard_call: AudioStream
var activity_gain := 1.0
var cooldown := 0.0


func configure_sites(models: Array, park_calls: Array, yard_call: AudioStream) -> void:
	_park_calls = park_calls
	_yard_call = yard_call
	for block in $"../Objects/StreetScenery".get_children():
		# The map generator names enclosed courts <block>Court<number>.
		var district := String(block.name).get_slice("Court", 0)
		var yard := district in YARDS
		if not yard and district not in PARKS:
			continue
		block.child_entered_tree.connect(_register_site.bind(models, yard))
		for prop: Node2D in block.get_children():
			_register_site(prop, models, yard)
	cooldown = randf_range(1.0, 3.0)
	finished.connect(_rest)


func _register_site(prop: Node2D, models: Array, yard: bool) -> void:
	if prop.scene_file_path.get_file().get_basename() in models:
		sites[prop.global_position] = yard


func _physics_process(delta: float) -> void:
	var point := listener.global_position
	if playing:
		var distance := global_position.distance_to(point)
		if distance >= FADE_RADIUS:
			stop()
			_rest()
		else:
			_set_gain(distance)
		return

	cooldown -= delta
	if cooldown > 0.0:
		return

	var nearest := Vector2.INF
	var best_distance := START_RADIUS * START_RADIUS
	for site: Vector2 in sites:
		var distance := site.distance_squared_to(point)
		if distance < best_distance:
			best_distance = distance
			nearest = site
	if nearest == Vector2.INF:
		cooldown = randf_range(1.0, 3.0)
		return

	global_position = nearest
	stream = _yard_call if sites[nearest] else _park_calls.pick_random()
	_set_gain(sqrt(best_distance))
	play()


func _set_gain(distance: float) -> void:
	volume_linear = near_gain * activity_gain * (1.0 - smoothstep(36.0, FADE_RADIUS, distance))


func _rest() -> void:
	cooldown = randf_range(9.0, 18.0)
