extends Node

const VIEWS := ["Front", "Back", "Side"]
const REVIEW_LOT := Vector2(-1540, -1005)
# Foot positions on walkable ground alongside each facade, in view order.
const STOPS := {
	"fire_rescue_station/FireRescue": [Vector2(-70, 33), Vector2(0, 69), Vector2(0, 87)],
	"deco_beach_hotel/DecoBeachHotel": [Vector2(6, 42), Vector2(0, 55), Vector2(0, 74)],
	"rio_cinema/RioCinema": [Vector2(37, 31), Vector2(0, 87), Vector2(0, 51)],
	"island_water_tower/IslandWaterTower": [Vector2(38, 26), Vector2(0, 31), Vector2(0, 56)],
	"island_bus_station/IslandBusStation": [Vector2(-42, 25), Vector2(0, 24), Vector2(0, 65)],
	"marina_office/MarinaOffice": [Vector2(-36, 37), Vector2(0, 53), Vector2(0, 47)],
	"harbor_ice_plant/HarborIcePlant": [Vector2(43, 39), Vector2(0, 59), Vector2(0, 74)],
	"lifeguard_tower/LifeguardTower": [Vector2(17, 36), Vector2(0, 68), Vector2(0, 45)],
	"community_clinic/CommunityClinic": [Vector2(-23, 31), Vector2(0, 30), Vector2(0, 65)],
	"county_sheriff/CountySheriff": [Vector2(0, 37), Vector2(0, 29), Vector2(0, 63)],
	"old_chapel/OldChapel": [Vector2(0, 56), Vector2(0, 60), Vector2(0, 44)],
	"auto_repair/AutoRepair": [Vector2(-114, 44), Vector2(0, 63), Vector2(0, 102)],
	"bait_charter_shack/BaitCharterShack": [Vector2(42, 35), Vector2(0, 37), Vector2(0, 46)],
	"beach_bathhouse/BeachBathhouse": [Vector2(-34, 26), Vector2(0, 27), Vector2(0, 47)],
	"beach_picnic_pavilion/BeachPicnicPavilion": [Vector2(20, 34), Vector2(0, 24), Vector2(0, 18)],
	"beach_snack_kiosk/BeachSnackKiosk": [Vector2(14, 29), Vector2(0, 25), Vector2(0, 36)],
	"bike_rental/BikeRental": [Vector2(29, 29), Vector2(0, 27), Vector2(0, 45)],
	"boat_repair_shed/BoatRepairShed": [Vector2(-60, 53), Vector2(0, 52), Vector2(0, 50)],
	"canal_stilt_house/CanalStiltHouse": [Vector2(71, 88), Vector2(0, 143), Vector2(0, 71)],
	"canal_villa/CanalVilla": [Vector2(0, 42), Vector2(0, 100), Vector2(0, 74)],
	"carport_bungalow/CarportBungalow": [Vector2(-10, 41), Vector2(0, 50), Vector2(0, 45)],
	"coastal_barbershop/CoastalBarbershop": [Vector2(28, 29), Vector2(0, 29), Vector2(0, 44)],
	"conch_cottage/ConchCottage": [Vector2(0, 65), Vector2(0, 56), Vector2(0, 47)],
	"courtyard_apartments/CourtyardApartments": [Vector2(-41, 67), Vector2(0, 126), Vector2(0, 100)],
	"cuban_bakery/CubanBakery": [Vector2(89, 38), Vector2(0, 60), Vector2(0, 69)],
	"diner/Diner": [Vector2(-73, 37), Vector2(0, 39), Vector2(0, 91)],
	"dock_fish_market/DockFishMarket": [Vector2(34, 42), Vector2(0, 38), Vector2(0, 71)],
	"gas_station/GasStation": [Vector2(-67, 7), Vector2(0, 76), Vector2(0, 114.8)],
	"hardware_flats/HardwareFlats": [Vector2(48, 40), Vector2(0, 42), Vector2(0, 72)],
	"ibis_club/IbisClub": [Vector2(0, 43), Vector2(0, 77), Vector2(0, 53)],
	"island_post_office/IslandPostOffice": [Vector2(0, 30), Vector2(0, 29), Vector2(0, 51)],
	"kayak_rental/KayakRental": [Vector2(-55, 43), Vector2(0, 27), Vector2(0, 47)],
	"laundromat/Laundromat": [Vector2(-41, 32), Vector2(0, 29), Vector2(0, 51)],
	"mobile_home/MobileHome": [Vector2(65, 56), Vector2(0, 29), Vector2(0, 86)],
	"motel/Motel": [Vector2(-11, 18), Vector2(0, 69), Vector2(0, 105)],
	"palm_nursery/PalmNursery": [Vector2(-44, 32), Vector2(0, 19), Vector2(0, 50)],
	"produce_market/ProduceMarket": [Vector2(-31, 44), Vector2(0, 41), Vector2(0, 80)],
	"shop_row/ShopRow": [Vector2(-69, 44), Vector2(0, 41), Vector2(0, 100)],
	"souvenir_shop/SouvenirShop": [Vector2(-35, 36), Vector2(0, 40), Vector2(0, 72)],
	"surf_shop/SurfShop": [Vector2(-17, 40), Vector2(0, 27), Vector2(0, 46)],
}

@onready var objects: Node2D = $"../Objects"
@onready var player: CharacterBody2D = $"../Objects/PoloMan"
var buildings := STOPS.keys()
var building_index := 0
var view_index := 0
var staged: Node2D


func _ready() -> void:
	call_deferred("_show_building")


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if not player.visible or get_parent()._seated:
		return
	match event.keycode:
		KEY_PAGEDOWN, KEY_PAGEUP:
			var step := 1 if event.keycode == KEY_PAGEDOWN else -1
			building_index = wrapi(building_index + step, 0, buildings.size())
			view_index = 0
		KEY_HOME:
			view_index = (view_index + 1) % VIEWS.size()
		_:
			return
	_show_building()
	get_viewport().set_input_as_handled()


func _show_building() -> void:
	if staged:
		objects.remove_child(staged)
		staged.queue_free()
		staged = null

	var stem: String = buildings[building_index]
	var path := "res://buildings/%s%s.tscn" % [stem, VIEWS[view_index]]
	var building: Node2D
	for child in objects.get_children():
		if child.scene_file_path == path:
			building = child
			break
	if not building:
		staged = (load(path) as PackedScene).instantiate() as Node2D
		staged.position = REVIEW_LOT
		objects.add_child(staged)
		building = staged

	player.global_position = building.global_position + STOPS[stem][view_index]
	player.velocity = Vector2.ZERO
	player.get_node("FollowCamera").reset_smoothing()
