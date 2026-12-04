extends StorefrontDoor

const SlidingEntry := preload("res://buildings/citrus_market/market_entry.gd")
@onready var panes := get_parent() as SlidingEntry


func _ready() -> void:
	add_to_group(&"enterable_doors")
	panes.travel_changed.connect(_sync_travel)
	_sync_travel(panes.opening)
	set_physics_process(false)


func _sync_travel(amount: float) -> void:
	progress = amount
	opened = amount > 0.0


func toggle() -> void:
	# A returning shopper can request the doors from inside the building.
	panes.request_open()


func action_label() -> String:
	return ""
