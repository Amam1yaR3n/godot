extends AudioStreamPlayer2D

# Listening points on the customer side of each frontage, in building-local pixels.
const FRONTAGES := {
	"CornerMartFront": Vector2(0, 30), "CornerBooksFront": Vector2(12, 38),
	"SportFlagshipFront": Vector2(60, 39), "FreshSupermarketFront": Vector2(28, 40),
	"PalmPressFront": Vector2(-41, 25), "WalkupCoffeeFront": Vector2(-20, 26), "UpstairsGymFront": Vector2(87, 45),
	"CitrusMarketFront": Vector2(0, 44), "PalmArcadeFront": Vector2(0, 44),
	"ShellGalleryFront": Vector2(0, 33), "TideTerraceFront": Vector2(0, 37),
	"TerraceMallFront": Vector2(0, 82), "CoastMotorsFront": Vector2(0, 44),
	"ShopfrontFlatsFront": Vector2(0, 38), "ShopRowFront": Vector2(0, 33),
	"CoastalBarbershopFront": Vector2(10, 18), "CubanBakeryFront": Vector2(-21, 53),
	"DinerFront": Vector2(0, 34), "HardwareFlatsFront": Vector2(0, 34),
	"SurfShopFront": Vector2(-10, 20), "RioFoodHallBack": Vector2(0, -45),
	"CoralCornerFront": Vector2(0, 25), "CoralRowFront": Vector2(0, 25),
	"CornerBooksBack": Vector2(-12, -38), "CubanBakeryBack": Vector2(21, -53),
	"DinerBack": Vector2(0, -34), "HardwareFlatsBack": Vector2(0, -34),
	"ShopRowBack": Vector2(0, -33), "ShopfrontFlatsBack": Vector2(0, -38),
	"SurfShopBack": Vector2(10, -20), "WalkupCoffeeBack": Vector2(20, -26),
	"HardwareFlatsSide": Vector2(-55, 0), "ShopRowSide": Vector2(-52, 0),
	"ShopfrontFlatsSide": Vector2(-62, 0), "LaundromatSide": Vector2(-30, 0),
	"LaundromatFront": Vector2(0, 19), "LaundromatBack": Vector2(0, -19),
	"BikeRentalFront": Vector2(12, 18), "BikeRentalBack": Vector2(-12, -18),
	"DockFishMarketFront": Vector2(0, 28), "ProduceMarketBack": Vector2(0, -33),
}
const AUDIBLE_RADIUS := 150.0
const START_GAIN := 0.25

class Doorway:
	var point: Vector2
	var outward: Vector2

	func gain_at(listener: Vector2) -> float:
		var offset := listener - point
		var distance_gain := 1.0 - smoothstep(22.0, AUDIBLE_RADIUS, offset.length())
		return distance_gain * smoothstep(-40.0, 0.0, offset.dot(outward))

@onready var player: Node2D = $"../Objects/PoloMan"
@onready var near_gain := volume_linear
var doorways: Dictionary[Vector2, Doorway] = {}
var speaker: Doorway
var cooldown := 0.0


func _ready() -> void:
	for district in [$"../Objects/CommercialDistricts", $"../Objects/Neighborhoods"]:
		for block in district.get_children():
			block.child_entered_tree.connect(_register_shop)
			for building: Node2D in block.get_children():
				_register_shop(building)
	finished.connect(_rest)


func _register_shop(building: Node2D) -> void:
	var model := building.scene_file_path.get_file().get_basename()
	if not FRONTAGES.has(model):
		return
	var doorway := Doorway.new()
	doorway.point = building.to_global(FRONTAGES[model])
	var facing := Vector2.UP if model.ends_with("Back") else Vector2.DOWN
	if model.ends_with("Side"):
		facing = Vector2.LEFT
	doorway.outward = (building.global_transform.basis_xform(facing)).normalized()
	doorways[doorway.point] = doorway


func _physics_process(delta: float) -> void:
	var listener := player.global_position
	if speaker:
		var gain := speaker.gain_at(listener)
		volume_linear = near_gain * gain
		if gain <= 0.001:
			stop()
			_rest()
		return

	cooldown = maxf(0.0, cooldown - delta)
	if cooldown > 0.0:
		return
	var best_gain := START_GAIN
	for doorway: Doorway in doorways.values():
		var gain := doorway.gain_at(listener)
		if gain > best_gain:
			best_gain = gain
			speaker = doorway
	if speaker:
		global_position = speaker.point
		volume_linear = near_gain * best_gain
		play()
	else:
		cooldown = 0.15


func _rest() -> void:
	speaker = null
	cooldown = randf_range(8.0, 15.0)
