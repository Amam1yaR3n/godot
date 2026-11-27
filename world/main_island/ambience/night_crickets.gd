extends "res://world/main_island/ambience/garden_ambience.gd"

# Ground cover, shrub beds, and the grass at the base of trees in planted greens.
const PLANTS := [
	"BlueFescue", "SawPalmetto", "BroadSaltScrub", "Hibiscus", "Agapanthus",
	"DoubleAgapanthus", "BroadHedge", "LiveOak", "Kumquat", "Frangipani", "SeaGrape",
]
# CC0 excerpts from the approved night walk. Positional panning comes from the plant.
const PARK_CALL := preload("res://world/main_island/ambience/park_cricket.wav") # TRP, 573827
const YARD_CALL := preload("res://world/main_island/ambience/yard_cricket.wav") # HECKFRICKER, 753271

const DayCycle := preload("res://street_props/nightlife/street_evening.gd")

@onready var daylight: DayCycle = $"../StreetEvening"


func _ready() -> void:
	configure_sites(PLANTS, [PARK_CALL], YARD_CALL)
	daylight.daylight_changed.connect(_set_daylight)
	_set_daylight(daylight.sun_strength)


func _set_daylight(sunlight: float) -> void:
	activity_gain = 1.0 - smoothstep(0.0, 0.15, sunlight)
	if activity_gain == 0.0 and playing:
		stop()
		_rest()
	set_physics_process(activity_gain > 0.0)
