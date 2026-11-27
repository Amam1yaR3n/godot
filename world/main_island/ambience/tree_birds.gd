extends "res://world/main_island/ambience/garden_ambience.gd"

const TREE_MODELS := [
	"LiveOak", "Kumquat", "SeaGrape", "SilkTree", "Frangipani", "OpenCrownTree", "CoconutPalm",
]

# CC0 Freesound recordings, edited from the approved park and courtyard auditions.
const PARK_CALLS := [
	preload("res://world/main_island/ambience/park_chirp.wav"), # alegemaate, 233255
	preload("res://world/main_island/ambience/park_tweet.wav"), # TheSupremeMuffinPooter, 525271
]
const YARD_CALL := preload("res://world/main_island/ambience/yard_dove.wav") # JPBILLINGSLEYJR, 559884


func _ready() -> void:
	configure_sites(TREE_MODELS, PARK_CALLS, YARD_CALL)
