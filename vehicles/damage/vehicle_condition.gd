extends Area2D

signal impaired
signal power_restored
signal destroyed

const STEAM := preload("res://vehicles/damage/steam.png")
const BURST := preload("res://vehicles/damage/burst.png")
const SHOT_LAYER := 1 << 15
const GUNFIRE_DAMAGE_SCALE := 0.5
const WRECK_FRACTION := 0.10
const WRECK_MIN_AGE := 30.0
const WRECK_RECHECK := 1.0
const WRECK_VIEW_MARGIN := 96.0
const CHARRED := Color("5a5049")
# In-game insured values for repairable vehicles. A full rebuild costs 2% of the insured value.
const FULL_REPAIR_PERCENT := 2
const ARMOR_PERCENT := 25
const COMPACT_VALUE := 9_000
const INSURED_VALUES: Dictionary[String, int] = {
	"BeachCruiser": 300, "CargoBicycle": 750, "MarketCargoBicycle": 850, "Pedicab": 1_400,
	"DeliveryScooter": 1_800, "DirtBike": 5_000, "SidecarMotorcycle": 8_000,
	"DucatiSuperleggeraV4": 118_000,
	"KawasakiNinjaH2Carbon": 46_500,
	"MVAgustaSuperveloce1000": 81_000,
	"BMWR18Transcontinental": 39_500,
	"CruiserMotorcycle": 12_000, "SportMotorcycle": 15_000,
	"GolfCart": 3_000, "MarinaCart": 4_000, "BeachATV": 6_000,
	"RetroMicrocar": 7_000, "CompactSedan": COMPACT_VALUE,
	"YardCompactSedan": COMPACT_VALUE, "YardCoralSedan": COMPACT_VALUE,
	"FullsizeSedan": 13_000, "StationWagon": 14_000, "FamilyMinivan": 16_000,
	"IslandTaxi": 12_000, "Pickup": 18_000, "LifeguardPickup": 24_000,
	"ShortJeep": 17_000, "DuneBuggy": 12_000, "BoatTow": 32_000,
	"Lowrider": 28_000, "MuscleCoupe": 32_000, "Roadster": 36_000,
	"ExecutiveSedan": 150_000, "StretchLimo": 154_000,
	"MidengineSupercar": 176_500,
	"MercedesG636x6": 228_000,
	"LamborghiniCountach": 245_000, "FerrariF40": 259_800,
	"PaganiZondaCinque": 286_000,
	"Porsche911Dakar": 201_000,
	"Bmw30Csl1973": 198_500,
	"BentleyBacalar": 229_500,
	"MitsuokaOrochi": 197_000,
	"YangwangU9": 226_800,
	"Porsche918Spyder": 261_500,
	"LamborghiniSianFKP37": 283_000,
	"MaseratiMC12": 259_000,
	"FordGTGen2": 228_000,
	"AstonMartinValkyrie": 300_000,
	"BugattiChiron": 298_800,
	"LamborghiniHuracanSterrato": 223_500,
	"CadillacEldoradoBiarritz": 178_000,
	"McLarenSpeedtail": 287_500,
	"SurfVan": 26_000, "CaboverCamper": 42_000, "DeliveryVan": 18_000,
	"PostalStepVan": 22_000, "IceCreamVan": 30_000, "BroadcastVan": 58_000,
	"ElectricForklift": 16_000, "NurseryTractor": 20_000,
	"HarborTractor": 22_000, "HarborTug": 30_000, "TipperTruck": 47_000,
	"FlatbedTow": 40_000, "ReeferTruck": 48_000, "RefuseTruck": 65_000,
	"CashTruck": 85_000,
	"StreetSweeper": 38_000, "BucketTruck": 55_000, "IslandBus": 80_000,
	"WoodenTrolley": 60_000, "SheriffCruiser": 30_000, "ArmoredCruiser": 90_000,
	"BoxAmbulance": 70_000, "IslandFireEngine": 140_000,
}
# Build and collector value. Speed and chassis mass scale durability within each class.
const BUILD := {
	"retro_microcar": 0.78,
	"muscle_coupe": 1.65, "roadster": 1.7, "lowrider": 1.55,
	"golf_cart": 0.7, "marina_cart": 0.75,
	"executive_sedan": 2.4, "stretch_limo": 3.6,
	"midengine_supercar": 5.0, "sheriff_cruiser": 1.8, "island_fire_engine": 2.2,
	"armored_cruiser": 3.2,
	"cash_truck": 4.5,
	"ferrari_f40": 8.5, "lamborghini_countach": 8.0,
	"pagani_zonda_cinque": 8.6,
	"porsche_911_dakar": 7.6,
	"bmw_30_csl_1973": 6.6,
	"bentley_bacalar": 7.3,
	"mitsuoka_orochi": 5.6,
	"yangwang_u9": 7.6,
	"porsche_918_spyder": 8.0,
	"lamborghini_sian_fkp37": 8.5,
	"maserati_mc12": 8.2,
	"ford_gt_gen2": 7.4,
	"aston_martin_valkyrie": 8.7,
	"bugatti_chiron": 9.2,
	"lamborghini_huracan_sterrato": 6.4,
	"cadillac_eldorado_biarritz": 4.2,
	"mclaren_speedtail": 8.2,
	"mercedes_g63_6x6": 8.8,
	"batmobile_1989": 15.0, "bumblebee": 16.0, "optimus_prime": 24.0,
	"red_hare": 3.5, "chocobo": 4.0,
	"flying_nimbus": 9.0, "magic_carpet": 6.0, "witch_broom": 4.5,
}
# Model folders also cover variants such as Optimus with its articulated trailer.
const SPECIAL_MODELS := [
	"optimus_prime", "bumblebee", "batmobile_1989", "hell_cycle", "red_hare",
	"chocobo", "flying_nimbus", "magic_carpet", "witch_broom",
]
const REAR_ENGINE := ["midengine_supercar", "lamborghini_countach", "ferrari_f40", "pagani_zonda_cinque", "mclaren_speedtail", "lamborghini_huracan_sterrato", "bugatti_chiron", "aston_martin_valkyrie", "ford_gt_gen2", "maserati_mc12", "lamborghini_sian_fkp37", "porsche_918_spyder", "mitsuoka_orochi", "porsche_911_dakar"]
@export var max_health := 180
@export var parked_engine_lead := 0.0
var _stock_max_health: int
var health: int
var insured_value := COMPACT_VALUE
var invulnerable := false
var test_protection := false
var wrecked := false
var _outside_at_last_check := false
var smoke: Sprite2D
var model: String
var cabin: CollisionPolygon2D


static func is_special(scene_path: String) -> bool:
	return scene_path.get_base_dir().get_file() in SPECIAL_MODELS


static func is_cycle(body: Node) -> bool:
	return body.is_in_group(&"pedal_cycles") or body.is_in_group(&"motorcycles") or body.is_in_group(&"motor_scooters")


func _ready() -> void:
	collision_mask = 0
	monitoring = false
	monitorable = false
	model = get_parent().scene_file_path.get_base_dir().get_file()
	invulnerable = is_special(get_parent().scene_file_path)
	insured_value = INSURED_VALUES.get(get_parent().scene_file_path.get_file().get_basename(), COMPACT_VALUE)
	if is_cycle(get_parent()):
		max_health = 0
		collision_layer = 0
		return
	health = max_health
	# The upper body catches a chest-height shot even above the ground footprint.
	collision_layer = SHOT_LAYER
	cabin = CollisionPolygon2D.new()
	add_child(cabin)
	if get_parent().has_node("Art"):
		get_parent().ready.connect(_parked_hull)


func _parked_hull() -> void:
	for child in get_parent().get_children():
		if child is CollisionPolygon2D:
			update_hull(child.polygon, 14)
			return
		if child is CollisionShape2D and child.shape is RectangleShape2D:
			var rect: Rect2 = child.shape.get_rect()
			var points := PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y),
					rect.end, Vector2(rect.position.x, rect.end.y)])
			update_hull(child.transform * points, 12)
			return


func configure(speed: float, mass: float) -> void:
	if max_health == 0:
		return
	var performance := clampf(speed / 240.0, 0.55, 1.8)
	max_health = maxi(32, roundi(180 * float(BUILD.get(model, 1.0)) * (0.6 + 0.4*performance) * sqrt(mass)))
	_stock_max_health = max_health
	health = max_health


func supports_armor() -> bool:
	return _stock_max_health > 0 and not invulnerable


func apply_armor(level: int) -> void:
	if not supports_armor() or wrecked:
		return
	var previous_max := max_health
	max_health = roundi(_stock_max_health * (1.0 + level * ARMOR_PERCENT * 0.01))
	if max_health != previous_max:
		# New plating adds capacity while preserving the points of existing damage.
		_set_health(health + max_health - previous_max, false, false, previous_max)


func update_hull(ground: PackedVector2Array, height: float) -> void:
	if not cabin or ground.is_empty():
		return
	var points := ground.duplicate()
	for p in ground:
		points.append(p * 0.70 + Vector2.UP * height)
	var hull := Geometry2D.convex_hull(points)
	hull.resize(hull.size()-1)
	cabin.polygon = hull


func take_gunfire(amount: int, player_caused := false) -> void:
	if amount > 0:
		take_damage(maxi(1, roundi(amount * GUNFIRE_DAMAGE_SCALE)), player_caused)


func take_damage(amount: int, player_caused := false) -> void:
	if test_protection or invulnerable or max_health == 0 or wrecked or amount <= 0:
		return
	var vehicle := get_parent() as VehicleChassis
	if vehicle and not vehicle.stored_garage.is_empty():
		return
	_set_health(maxi(0, health - amount), true, player_caused)
	_save_placed_health()


func repair_price(include_wreck := false) -> int:
	if invulnerable or (wrecked and not include_wreck) or health >= max_health or max_health <= 0:
		return 0
	return ceili(float(insured_value * FULL_REPAIR_PERCENT * (max_health - health)) / (100 * max_health))


func repair_for_delivery() -> void:
	if wrecked:
		var body := get_parent() as VehicleChassis
		wrecked = false
		_outside_at_last_check = false
		body.remove_from_group(&"vehicle_wrecks")
		body.sprite.modulate = Color.WHITE
		var trailer := body.get_node_or_null("Trailer") as Node2D
		if trailer:
			trailer.remove_from_group(&"vehicle_wrecks")
			trailer.modulate = Color.WHITE
		var pose := body.get_node_or_null("ImpactPose") as Sprite2D
		if pose:
			pose.modulate = Color.WHITE
		collision_layer = SHOT_LAYER
		body.left_headlight.emission = body.get_node("Sprite/Lenses")
		body.left_headlight.show()
		body.right_headlight.visible = not body.single_headlamp
	repair()


func repair() -> void:
	if wrecked or health >= max_health or invulnerable:
		return
	_set_health(max_health, false)
	_save_placed_health()


func _save_placed_health() -> void:
	var body := get_parent()
	if body.has_meta(&"placement_order"):
		var block := body.get_parent()
		var saved: Dictionary = block.get_meta(&"vehicle_health", {})
		saved[body.name] = health
		block.set_meta(&"vehicle_health", saved)


func restore(saved: int) -> void:
	if not invulnerable and max_health > 0:
		_set_health(saved, false)


func take_impact(closing: float, player_caused := false) -> void:
	var amount := maxi(1, roundi(0.065 * minf(closing, 245)))
	take_damage(mini(amount, maxi(1, floori(max_health * 0.04))), player_caused)


func _set_health(value: int, animate: bool, player_caused := false, previous_max := -1) -> void:
	var was_impaired := health <= (max_health if previous_max < 0 else previous_max) * 0.5
	health = clampi(value, 0, max_health)
	if health <= max_health * WRECK_FRACTION:
		wrecked = true
		health = 0
		if smoke:
			smoke.hide()
			smoke.queue_free()
			smoke = null
		var body := get_parent() as Node2D
		body.add_to_group(&"vehicle_wrecks")
		var trailer := body.get_node_or_null("Trailer") as Node2D
		if trailer:
			trailer.add_to_group(&"vehicle_wrecks")
			trailer.modulate = CHARRED
		collision_layer = 0
		var paint := body.get_node_or_null("Sprite") as Sprite2D
		if not paint:
			paint = body.get_node("Art")
		paint.modulate = CHARRED
		var fallen_pose := body.get_node_or_null("ImpactPose") as Sprite2D
		if fallen_pose:
			fallen_pose.modulate = CHARRED
		var cleanup := Timer.new()
		cleanup.one_shot = true
		cleanup.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(cleanup)
		cleanup.timeout.connect(_check_wreck_visibility.bind(cleanup))
		cleanup.start(WRECK_MIN_AGE)
		if player_caused:
			get_tree().call_group(&"wanted_reports", &"report_player_explosion", body)
		destroyed.emit()
		if animate:
			_play(BURST, 11, 0.72, Vector2(0, -26), false)
			var boom := AudioStreamPlayer2D.new()
			boom.stream = preload("res://vehicles/sounds/crash_heavy.wav")
			boom.pitch_scale = 0.65
			boom.max_distance = 560
			add_child(boom)
			boom.finished.connect(boom.queue_free)
			boom.play()
	elif not was_impaired and health <= max_health * 0.5:
		var at := Vector2(0, -27)
		if parked_engine_lead != 0.0:
			var art := get_parent().get_node("Art") as Sprite2D
			var axes := [Vector2.DOWN * 0.6, Vector2.UP * 0.6, Vector2.LEFT, Vector2.RIGHT]
			at += axes[art.frame] * parked_engine_lead
		smoke = _play(STEAM, 12, 0.96, at.round(), true)
		impaired.emit()
	elif was_impaired and health > max_health * 0.5:
		if smoke:
			smoke.hide()
			smoke.queue_free()
			smoke = null
		power_restored.emit()


# The viewport already accounts for the actual camera, zoom and window aspect.
# Test the complete drawing: a trailer or a displaced parking prop can still be in view.
func _check_wreck_visibility(timer: Timer) -> void:
	var body := get_parent() as Node2D
	var view := get_viewport_rect().grow(WRECK_VIEW_MARGIN)
	if not wrecked or body.is_in_group(&"personal_vehicles"):
		timer.queue_free()
		return
	var outside := not view.has_point(body.get_global_transform_with_canvas().origin)
	if outside:
		for sprite: Sprite2D in body.find_children("*", "Sprite2D", true, false):
			if sprite.is_visible_in_tree() and view.intersects(sprite.get_global_transform_with_canvas() * sprite.get_rect(), true):
				outside = false
				break
	if outside and _outside_at_last_check:
		body.queue_free()
		return
	_outside_at_last_check = outside
	timer.start(WRECK_RECHECK)


func align_smoke(nose: Vector2, opposite: Vector2, central_motor: bool) -> void:
	if not smoke:
		return
	var reach := 0.1 if central_motor else 0.65
	if model in REAR_ENGINE:
		reach = -0.55
	smoke.position = (opposite.lerp(nose, (1.0 + reach) * 0.5) + Vector2.UP * 21).round()


func _play(sheet: Texture2D, count: int, seconds: float, at: Vector2, looping: bool) -> Sprite2D:
	var effect := Sprite2D.new()
	effect.texture = sheet
	effect.hframes = count
	effect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	effect.position = at
	effect.z_index = 1
	add_child(effect)
	var tween := effect.create_tween()
	if looping:
		tween.set_loops()
	tween.tween_method(func(value: float): effect.frame = mini(int(value), count-1), 0.0, float(count), seconds)
	if not looping:
		tween.tween_callback(effect.queue_free)
	return effect
