extends Node2D

signal gunshot_fired(at: Vector2)
signal crime_committed(severity: int, victims: Array, offense: String)

const PlayerRig := preload("res://characters/polo_man/player.gd")
const Arsenal := preload("res://characters/polo_man/arsenal.gd")
const PistolView := preload("res://buildings/ridge_arms/workbench/pistol_view.gd")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const MotorcycleAudio := preload("res://vehicles/dirt_bike/motorcycle_audio.gd")
const PedalAudio := preload("res://vehicles/beach_cruiser/pedal_audio.gd")
const EngineAudio := preload("res://vehicles/hatchback/engine_audio.gd")
const DrivableVehicle := preload("res://vehicles/hatchback/drivable_hatchback.gd")
const PoliceOfficer := preload("res://characters/police/officer.gd")
const MuzzleFlash := preload("res://characters/items/muzzle_flash.gd")
const RECOIL_PX := 5.0  # Local artwork pixels.
const CashTransport := preload("res://vehicles/cash_truck/cash_truck.gd")
const Charge := preload("res://characters/items/explosives/charge.gd")
const ShotStreak := preload("res://characters/items/shot_streak.gd")
const SpentShell := preload("res://characters/items/spent_shell.gd")
const PISTOL := preload("res://characters/items/sidearm.png")
const REVOLVER := preload("res://characters/items/revolver.png")
const UZI := preload("res://characters/items/uzi.png")
const CARBINE := preload("res://characters/items/carbine.png")
const SNIPER := Arsenal.SNIPER
const GATLING := Arsenal.GATLING
const GATLING_WARMUP := 0.8
const AUTOMATIC_WEAPONS := [UZI, CARBINE, Arsenal.AK47]
const Scoped := Arsenal.SniperParts
const ScopedView := preload("res://buildings/ridge_arms/workbench/sniper/held_view.gd")
const SCOPED_MAGAZINES := [
	preload("res://characters/items/sniper_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/sniper/short_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/sniper/long_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/sniper/loop_magazine.png")]
const SNIPER_RANGE := 1600.0
const AK47 := preload("res://characters/items/ak47.png")
const CARBINE_EMPTY := preload("res://characters/items/carbine_empty.png")
const UZI_EMPTY := preload("res://characters/items/uzi_empty.png")
const CARBINE_MAG := preload("res://characters/items/carbine_magazine.png")
const UZI_MAG := preload("res://characters/items/uzi_magazine.png")
const ShellParts := Arsenal.ShotgunParts
const ShotgunView := preload("res://buildings/ridge_arms/workbench/shotgun/held_view.gd")
const AkParts := Arsenal.AkParts
const AkView := preload("res://buildings/ridge_arms/workbench/ak/held_view.gd")
const AK_MAGAZINES := [
	preload("res://buildings/ridge_arms/workbench/ak/factory_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/ak/short_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/ak/long_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/ak/tab_magazine.png"),
]
const CarbineParts := preload("res://characters/items/carbine_parts.gd")
const CarbineView := preload("res://buildings/ridge_arms/workbench/carbine/held_view.gd")
const CARBINE_MAGAZINES := [
	preload("res://buildings/ridge_arms/workbench/carbine/factory_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/carbine/short_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/carbine/long_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/carbine/tab_magazine.png"),
]
const UziParts := preload("res://characters/items/uzi_parts.gd")
const UziView := preload("res://buildings/ridge_arms/workbench/uzi/held_view.gd")
const UZI_MAGAZINES := [
	UZI_MAG,
	preload("res://buildings/ridge_arms/workbench/uzi/short_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/uzi/long_magazine.png"),
	preload("res://buildings/ridge_arms/workbench/uzi/loop_magazine.png"),
]
# Socket is the seated magazine's top-left relative to the right-hand grip.
# Grab is the left palm in magazine pixels; depth is the number of hidden rows.
const MAGAZINE_ART := {
	PISTOL: {
		"mag": preload("res://characters/items/sidearm_magazine.png"),
		"empty": preload("res://characters/items/sidearm_empty.png"),
		"socket": Vector2(-6, -4), "grab": Vector2(8, 9), "depth": 9,
		"travel": Vector2(-4, 15), "incline": 0.34,
	},
	UZI: {
		"mag": UZI_MAG, "empty": UZI_EMPTY,
		"socket": Vector2(-2, -7), "grab": Vector2(5, 12), "depth": 10,
		"travel": Vector2(0, 15), "incline": 0.22,
	},
	CARBINE: {
		"mag": CARBINE_MAG, "empty": CARBINE_EMPTY,
		"socket": Vector2(8, -10), "grab": Vector2(7, 14), "depth": 6,
		"travel": Vector2(0, 11), "incline": 0.42,
	},
	SNIPER: {
		"mag": preload("res://characters/items/sniper_magazine.png"),
		"empty": preload("res://characters/items/sniper_empty.png"),
		"socket": Vector2(8, -5), "grab": Vector2(5, 8), "depth": 4,
		"travel": Vector2(0, 13), "incline": 0.38,
	},
	AK47: {
		"mag": preload("res://characters/items/ak47_magazine.png"),
		"empty": preload("res://characters/items/ak47_empty.png"),
		"socket": Vector2(10, -8), "grab": Vector2(8, 13), "depth": 5,
		"travel": Vector2(3, 14), "incline": 0.42,
	},
}
const CARBINE_SEAT := 0.98
const UZI_SEAT := 0.56
const RIFLE_ART := Arsenal.RIFLE_ART
const SHOTGUN := Arsenal.SHOTGUN
const SHOTGUN_GRIP := Arsenal.SHOTGUN_GRIP
const PUMP_TRAVEL := 12.0
const PUMP_REAR_STOP := 0.33
const EJECTION_PORT := Vector2(32, 6) - SHOTGUN_GRIP
const PUMP_CYCLE := ShellParts.CYCLE
const SHELL_TIME := ShellParts.SHELL_TIME
const SHELL_SEAT := 0.48
const SHELL_CLICK := 0.27  # Offset in shotgun_shell.wav.
const PELLET_ANGLES := Arsenal.PELLET_ANGLES

const CYLINDER_CAPACITY := 6
const UZI_CAPACITY := 24
const UZI_SHOT_INTERVAL := 0.12
const REVOLVER_SHOT_INTERVAL := 0.4
const SHOT_INTERVALS := {PISTOL: 0.0, REVOLVER: REVOLVER_SHOT_INTERVAL, UZI: UZI_SHOT_INTERVAL, CARBINE: 0.23, SHOTGUN: PUMP_CYCLE, AK47: 0.15, SNIPER: 1.05, GATLING: 0.075}
# Maximum sideways deviation from the aim ray, in degrees at full burst.
const FIXED_SPREAD_DEG := { CARBINE: 4.0, AK47: 6.0, SHOTGUN: 3.0, SNIPER: 0.0, GATLING: 6.0}
const BURST_PER_SHOT := 0.22
const BURST_RECOVERY := 2.5
const RELOAD_DURATION := 1.4
const UZI_RELOAD_DURATION := 1.12

@export var walk_speed := 96.0
@export var run_speed_multiplier := 1.75
@export_range(0, 1) var melee_help_chance := 0.08

const GunContact := preload("res://characters/npc_gun_contact.gd")
const SHOT_DAMAGE := Arsenal.SHOT_DAMAGE
var _notice_in := 0.0
const AIM_THREAT_SECONDS := 3.0
const Traffic := preload("res://world/main_island/traffic.gd")
@onready var traffic: Traffic = get_node_or_null("Traffic")
var _aimed_npc_id := 0
var _aimed_seconds := 0.0

const MeleeContact := preload("res://characters/melee_range.gd")
const AimCursor := preload("res://ui/aim_cursor.gd")
const NpcCombat := preload("res://characters/npc_combat.gd")
const ActionPoses := preload("res://characters/polo_man/action_poses.gd")
const FollowCamera := preload("res://world/follow_camera.gd")
@onready var actions: ActionPoses = $Objects/PoloMan/ActionPoses
@onready var player: PlayerRig = $Objects/PoloMan
@onready var footsteps: AudioStreamPlayer = $Footsteps
@onready var car: DrivableVehicle = $Objects/StarterCar
@onready var ignition: Timer = $VehicleAudio/Ignition
@onready var motorcycle_audio: MotorcycleAudio = $VehicleAudio/MotorcycleAudio
@onready var pedal_audio: PedalAudio = $VehicleAudio/PedalAudio
@onready var engine_audio: EngineAudio = $VehicleAudio/EngineAudio
@onready var engine_start: AudioStreamPlayer = $VehicleAudio/EngineStart
@onready var door_close: AudioStreamPlayer = $VehicleAudio/DoorClose
@onready var door_open: AudioStreamPlayer = $VehicleAudio/DoorOpen
const HudReadout := preload("res://ui/hud_readout.gd")
const PlayerVitals := preload("res://characters/polo_man/vitals.gd")
var vitals := PlayerVitals.new()
const FocusEffect := preload("res://ui/bullet_time/focus_effect.gd")
@onready var _focus_effect: FocusEffect = $HUD/FocusEffect
const BULLET_TIME_SCALE := 0.2
var _bullet_time := false
var _hint_car: DrivableVehicle
var _hint_scan_in := 0.0
var _hint_scan_position := Vector2.INF
var _previous_time_scale := 1.0
var _previous_audio_speed := 1.0
@onready var camera: FollowCamera = $Objects/PoloMan/FollowCamera
@onready var sidearm: Sprite2D = $Sidearm
@onready var sniper_art: Sprite2D = $Sidearm/SniperArt
@onready var shot_sound: AudioStreamPlayer = $Sidearm/ShotSound
@onready var revolver_shot: AudioStreamPlayer = $Sidearm/RevolverShot
@onready var revolver_reload: AudioStreamPlayer = $Sidearm/RevolverReload
@onready var uzi_shot: AudioStreamPlayer = $Sidearm/UziShot
@onready var uzi_reload: AudioStreamPlayer = $Sidearm/UziReload
@onready var carbine_shot: AudioStreamPlayer = $Sidearm/CarbineShot
@onready var ak47_shot: AudioStreamPlayer = $Sidearm/AK47Shot
@onready var ak47_reload: AudioStreamPlayer = $Sidearm/AK47Reload
@onready var carbine_reload: AudioStreamPlayer = $Sidearm/CarbineReload
@onready var gatling_motor: AudioStreamPlayer = $Sidearm/GatlingMotor
@onready var pump: Sprite2D = $Sidearm/Pump
@onready var shotgun_shot: AudioStreamPlayer = $Sidearm/ShotgunShot
@onready var shotgun_cycle: AudioStreamPlayer = $Sidearm/ShotgunCycle
@onready var shotgun_shell: AudioStreamPlayer = $Sidearm/ShotgunShell
@onready var loading_gate: Sprite2D = $Sidearm/LoadingGate
@onready var reload_magazine: Sprite2D = $ReloadMagazine
@onready var live_shell: Sprite2D = $LiveShell
@onready var muzzle: MuzzleFlash = $Sidearm/Muzzle
@onready var shot_effects: Node2D = $ShotEffects

const TouchControls := preload("res://ui/touch/touch_controls.gd")
@onready var touch: TouchControls = get_node_or_null("HUD/TouchControls")
@onready var ammo_label: HudReadout = $HUD/RevolverAmmo
@onready var aim_cursor: AimCursor = $HUD/AimCursor

var interaction_text := ""
var _held_charge: Charge:
	set(value):
		_held_charge = value
		if touch:
			touch.set_grenade_held(value != null)
var _planted_charge: Charge
var _grenade_target := Vector2.ZERO
var _grenade_aim_down := false
var _throw_time := 0.0
var _throw_start := Vector2.ZERO
var _throw_direction := Vector2.RIGHT
var _equipped: Texture2D
var _last_firearm: Texture2D = PISTOL
const GrenadeSlot := preload("res://ui/grenade_slot.gd")
@onready var grenade_slot: GrenadeSlot = $HUD/GrenadeSlot
var _capacity: Dictionary[Texture2D, int] = {PISTOL: 12, REVOLVER: CYLINDER_CAPACITY, UZI: UZI_CAPACITY, CARBINE: 15, SHOTGUN: 6, AK47: 30, SNIPER: Arsenal.GUNS[SNIPER].capacity, GATLING: Arsenal.GATLING_CAPACITY}
var arsenal := Arsenal.new()
var _rounds: Dictionary[Texture2D, int] = arsenal.loaded
const Rev := Arsenal.RevolverParts
const CylinderView := preload("res://buildings/ridge_arms/workbench/revolver/cylinder_view.gd")
const REV_LOADERS := preload("res://buildings/ridge_arms/workbench/revolver/loaders.png")
var _scoped_view: ScopedView
var _applied_revisions: Dictionary = {}
var _move_time := 0.0
var _recovery_rates: Dictionary[Texture2D, float] = {}
var _shot_recovery_bonus: Dictionary[Texture2D, float] = {}
var _volley_shots: Dictionary[Texture2D, int] = {}
var _scoped_mask := 0
var _scoped := Scoped.stats(0)
var _pull_loop := false
var _shotgun_view: ShotgunView
var _shotgun_mask := 0
var _shotgun := ShellParts.stats(0)
var _ak_view: AkView
var _ak_mask := 0
var _ak := AkParts.stats(0)
var _carbine_view: CarbineView
var _carbine_mask := 0
var _carbine := CarbineParts.stats(0)
var _uzi_view: UziView
var _uzi_mask := 0
var _uzi := UziParts.stats(0)
var _uzi_mag := 0
var _revolver_mask := 0
var _revolver := Rev.stats(0)
var _cylinder_view: CylinderView
var _pistol := Arsenal.pistol_stats(0)
@onready var _pistol_view := PistolView.new()
var _pistol_sound_db := 0.0
var _shot_cooldown: Dictionary[Texture2D, float] = {PISTOL: 0.0, REVOLVER: 0.0, UZI: 0.0, CARBINE: 0.0, SHOTGUN: 0.0, AK47: 0.0, SNIPER: 0.0, GATLING: 0.0}
var _gatling_elapsed := 0.0
var _gatling_phase := 0.0
var _reload_after_pump := false
var _pump_direction := Vector2.RIGHT
var _pump_facing := CharacterRig.Facing.RIGHT
var _reload: Tween
var _reload_sound: AudioStreamPlayer
var _right_start: Vector2
var _left_start: Vector2
var _start_angle: float

var _pullback := 0.0
var _burst: Dictionary[Texture2D, float] = {}
var _spread_rng := RandomNumberGenerator.new()
var _recoil: Tween
var _player_bounds: Rect2
var _map_bounds: Rect2
var _driving := false
var _rider_died := false
var _rider_fall_side := 1.0
var _seated := false
var _standing_z := 0


func _ready() -> void:
	var wallet := player.get_node("Wallet") as Wallet
	$HUD/Vitals.bind(vitals)
	$HUD/MedicineSlots.bind(wallet, vitals)
	grenade_slot.equip_requested.connect(_select_explosive)
	vitals.armor.equipped_changed.connect(actions.wear_armor)
	$HUD/Cash.bind(wallet)
	actions.strike.connect(_strike_npc)
	player.melee_hit.connect(play_player_hit.bind(NpcCombat.melee_damage()))
	_set_map_limits()
	sidearm.reparent(player.grip(CharacterRig.Hand.RIGHT), false)
	sidearm.add_child(_pistol_view)
	sidearm.move_child(_pistol_view, 0)
	live_shell.reparent(player.grip(CharacterRig.Hand.LEFT), false)
	reload_magazine.reparent(player.grip(CharacterRig.Hand.LEFT), false)
	arsenal.wallet = wallet
	player.inventory = arsenal
	arsenal.load_ammo_upgrades()
	arsenal.changed.connect(_refresh_arsenal)
	arsenal.carry_changed.connect(_carry_changed)
	_pistol_sound_db = shot_sound.volume_db
	_equip(PISTOL)


func _play_footstep(running: bool) -> void:
	var sound := _footstep_player()
	sound.volume_db = -21.0 if running else -23.0
	sound.play()


func _footstep_player() -> AudioStreamPlayer:
	return footsteps


func _map_area() -> Rect2:
	var bounds := Rect2()
	for child in $City.get_children():
		var layer := child as TileMapLayer
		if not layer:
			continue
		var used := layer.get_used_rect()
		if not used.has_area():
			continue
		var tile_size := Vector2(layer.tile_set.tile_size)
		var corner := layer.map_to_local(used.position) - tile_size * 0.5
		var area := layer.global_transform * Rect2(corner, Vector2(used.size) * tile_size)
		bounds = bounds.merge(area) if bounds.has_area() else area
	return bounds


func _set_map_limits() -> void:
	var bounds := _map_area()
	_map_bounds = bounds
	camera.limit_left = floori(bounds.position.x)
	camera.limit_top = floori(bounds.position.y)
	camera.limit_right = ceili(bounds.end.x)
	camera.limit_bottom = ceili(bounds.end.y)
	camera.force_update_scroll()

	# The player's origin is at the feet. Keep the whole body in view at the map edges.
	var body := player.body.global_transform * player.body.get_rect()
	_player_bounds = Rect2(bounds.position + player.global_position - body.position, bounds.size - body.size)


func _select_explosive(action: StringName) -> void:
	if touch:
		touch.action_pressed.emit(action)
	else:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = true
		_unhandled_input(event)


func _equip(texture: Texture2D) -> void:
	if not arsenal.can_equip(texture) or texture == _equipped:
		return
	_release_grenade(player.global_position, true)
	if _reload:
		_end_reload()
	if _two_handed():
		player.rest_hand(CharacterRig.Hand.LEFT)
	if _equipped == SHOTGUN:
		_stow_shotgun()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	_reset_gatling()
	_equipped = texture
	if not Arsenal.EXPLOSIVES.has(texture):
		_last_firearm = texture
		ammo_label.get_node("Weapon").texture = texture
	camera.leave_time = _scoped.leave if texture == SNIPER else 1.0
	sniper_art.visible = texture == SNIPER
	_set_base_texture(texture)
	pump.visible = texture == SHOTGUN
	ammo_label.visible = _capacity.has(texture) or Arsenal.EXPLOSIVES.has(texture)
	_update_ammo()
	if Arsenal.EXPLOSIVES.has(texture):
		sidearm.offset = -texture.get_size() * 0.5 + Vector2(4, -2)
	elif texture == SHOTGUN:
		sidearm.offset = -SHOTGUN_GRIP
		muzzle.position = Vector2(73, 5) - SHOTGUN_GRIP
		_resume_shotgun()
	elif RIFLE_ART.has(texture):
		var art: Dictionary = RIFLE_ART[texture]
		sidearm.offset = -art.grip
		if texture == SNIPER:
			sniper_art.position = -art.grip
		muzzle.position = art.muzzle - art.grip
	elif texture == UZI:
		sidearm.offset = Vector2(-14, -15)
		muzzle.position = Vector2(24, -8)
	elif texture == REVOLVER:
		sidearm.offset = Vector2(-5, -11)
		muzzle.position = Vector2(20, -7)
	else:
		sidearm.offset = Vector2(-4, -8)
		muzzle.position = Vector2(16, -5)
	_show_sidearm_parts()
	muzzle.clear_flash()


func _carry_changed(previous: Texture2D, current: Texture2D) -> void:
	if previous and previous == _equipped:
		var show_ammo := ammo_label.visible
		_equip(current)
		ammo_label.visible = show_ammo
	elif previous and previous == _last_firearm:
		_last_firearm = current
		ammo_label.get_node("Weapon").texture = current
		_update_ammo(false)
	if touch:
		touch.set_carried_weapons(arsenal.carried)


func _set_base_texture(texture: Texture2D) -> void:
	sidearm.hframes = 4 if texture == GATLING else 1
	if texture == GATLING:
		sidearm.texture = GATLING.atlas
	elif _equipped == PISTOL:
		sidearm.texture = null
		_pistol_view.configure(arsenal.fitted, texture != PISTOL)
	elif _equipped == SNIPER:
		sidearm.texture = null
		if _scoped_mask:
			sniper_art.texture = null
			_scoped_view.configure(_scoped_mask, texture != SNIPER)
		else:
			sniper_art.texture = texture
	else:
		sidearm.texture = texture


func _refresh_arsenal() -> void:
	_pistol = arsenal.stats_for(PISTOL, arsenal.fitted)
	_capacity[PISTOL] = _pistol.capacity
	if _scoped_mask != arsenal.sniper_fitted or _applied_revisions.get(SNIPER) != arsenal.level_revisions.get(SNIPER):
		if _reload and _equipped == SNIPER:
			_end_reload()
		_scoped_mask = arsenal.sniper_fitted
		_scoped = arsenal.stats_for(SNIPER, _scoped_mask)
		if _equipped == SNIPER:
			camera.leave_time = _scoped.leave
		if not _scoped_view:
			_scoped_view = ScopedView.new()
			sidearm.add_child(_scoped_view)
		camera.scoped_zoom = _scoped.zoom
		camera.scoped_lead = _scoped.lead
		camera.enter_time = _scoped.enter
		camera.settle_time = _scoped.settle
		camera.micro_lead = _scoped.micro
	_capacity[SNIPER] = _scoped.capacity
	if _revolver_mask != arsenal.revolver_fitted or _applied_revisions.get(REVOLVER) != arsenal.level_revisions.get(REVOLVER):
		if _reload and _equipped == REVOLVER:
			_end_reload()
		_revolver_mask = arsenal.revolver_fitted
		_revolver = arsenal.stats_for(REVOLVER, _revolver_mask)
	_capacity[REVOLVER] = _revolver.capacity
	if _uzi_mask != arsenal.uzi_fitted or _applied_revisions.get(UZI) != arsenal.level_revisions.get(UZI):
		if _reload and _equipped == UZI:
			_end_reload()
		_uzi_mask = arsenal.uzi_fitted
		_uzi = arsenal.stats_for(UZI, _uzi_mask)
		_uzi_mag = UziParts.variant(_uzi_mask, UziParts.Slot.MAGAZINE)
	_capacity[UZI] = _uzi.capacity
	if _shotgun_mask != arsenal.shotgun_fitted or _applied_revisions.get(SHOTGUN) != arsenal.level_revisions.get(SHOTGUN):
		if _reload and _equipped == SHOTGUN:
			_end_reload()
		var previous_cycle: float = _shotgun.interval
		_shotgun_mask = arsenal.shotgun_fitted
		_shotgun = arsenal.stats_for(SHOTGUN, _shotgun_mask)
		_shot_cooldown[SHOTGUN] *= float(_shotgun.interval) / previous_cycle
		if shotgun_cycle.playing:
			shotgun_cycle.pitch_scale = PUMP_CYCLE / float(_shotgun.interval)
	_capacity[SHOTGUN] = _shotgun.capacity
	if _ak_mask != arsenal.ak_fitted or _applied_revisions.get(AK47) != arsenal.level_revisions.get(AK47):
		if _reload and _equipped == AK47:
			_end_reload()
		_ak_mask = arsenal.ak_fitted
		_ak = arsenal.stats_for(AK47, _ak_mask)
	_capacity[AK47] = _ak.capacity
	if _carbine_mask != arsenal.carbine_fitted or _applied_revisions.get(CARBINE) != arsenal.level_revisions.get(CARBINE):
		if _reload and _equipped == CARBINE:
			_end_reload()
		_carbine_mask = arsenal.carbine_fitted
		_carbine = arsenal.stats_for(CARBINE, _carbine_mask)
	_capacity[CARBINE] = _carbine.capacity
	_recovery_rates = {PISTOL: _pistol.get("recovery", 1.0), REVOLVER: _revolver.get("recovery", 1.0),
		UZI: _uzi.get("recovery", 1.0), CARBINE: _carbine.recovery, AK47: _ak.recovery, SHOTGUN: _shotgun.recovery}
	_applied_revisions.assign(arsenal.level_revisions)
	_show_sidearm_parts()
	_update_ammo(false)


func _show_sidearm_parts() -> void:
	if _scoped_view:
		_scoped_view.visible = _equipped == SNIPER and _scoped_mask != 0
	if _equipped == SNIPER and not _reload:
		_set_base_texture(SNIPER)
	if _equipped == SHOTGUN:
		if not _shotgun_view:
			_shotgun_view = ShotgunView.new()
			sidearm.add_child(_shotgun_view)
			sidearm.move_child(_shotgun_view,0)
		sidearm.texture = null
		_shotgun_view.configure_body(_shotgun_mask, _rounds[SHOTGUN], _shotgun.get("indicator_level", 1))
		ShotgunView.configure_pump(pump, _shotgun.pump)
		if not _reload:
			_update_pump()
	if _shotgun_view:
		_shotgun_view.visible = _equipped == SHOTGUN
	if _equipped == AK47:
		if not _ak_view:
			_ak_view = AkView.new()
			sidearm.add_child(_ak_view)
		sidearm.texture = null
		_ak_view.configure(_ak_mask, _ak_view.detached and _reload != null)
	if _ak_view:
		_ak_view.visible = _equipped == AK47
	if _equipped == CARBINE:
		muzzle.position = _carbine.muzzle - RIFLE_ART[CARBINE].grip
		if not _carbine_view:
			_carbine_view = CarbineView.new()
			sidearm.add_child(_carbine_view)
		sidearm.texture = null
		_carbine_view.configure(_carbine_mask, _carbine_view.detached and _reload != null)
	if _carbine_view:
		_carbine_view.visible = _equipped == CARBINE
	if _equipped == UZI and _uzi_mask:
		if not _uzi_view:
			_uzi_view = UziView.new()
			sidearm.add_child(_uzi_view)
		sidearm.texture = null
		_uzi_view.configure(_uzi_mask, _uzi_view.detached and _reload != null)
	elif _equipped == UZI and not _reload:
		sidearm.texture = UZI
	if _uzi_view:
		_uzi_view.visible = _equipped == UZI and _uzi_mask != 0
	if _cylinder_view:
		_cylinder_view.visible = _equipped == REVOLVER
	if _equipped == REVOLVER:
		if not _cylinder_view:
			_cylinder_view = CylinderView.new()
			sidearm.add_child(_cylinder_view)
		var mask := arsenal.revolver_fitted
		_cylinder_view.configure(mask)
		sidearm.texture = null
		var tips := [20,15,27,21]
		muzzle.position = Vector2(tips[Rev.variant(mask,Rev.Slot.BARREL)],-7)
		_cylinder_view.capacity = _revolver.capacity
	_pistol_view.visible = _equipped == PISTOL
	if _equipped == PISTOL:
		_pistol_view.configure(arsenal.fitted, _reload != null and _pistol_view.detached)
		var muzzle_part := Arsenal.slot_part(arsenal.fitted, Arsenal.Slot.MUZZLE)
		var tip := 16
		match muzzle_part:
			Arsenal.Part.SUPPRESSOR: tip = 25
			Arsenal.Part.QUIET_MUZZLE: tip = 28
			Arsenal.Part.MUZZLE_RING: tip = 18
			Arsenal.Part.POCKET_MUZZLE: tip = 21
		muzzle.position = Vector2(tip, -5)


func _two_handed() -> bool:
	return RIFLE_ART.has(_equipped) or _equipped == SHOTGUN


func _stow_shotgun() -> void:
	shotgun_cycle.stop()
	_reload_after_pump = false


func _resume_shotgun() -> void:
	_update_pump()
	if _shot_cooldown[SHOTGUN] > 0.0:
		shotgun_cycle.pitch_scale = PUMP_CYCLE / float(_shotgun.interval)
		shotgun_cycle.play(PUMP_CYCLE * (1.0 - _shot_cooldown[SHOTGUN]/float(_shotgun.interval)))


func _pump_contact() -> Vector2:
	return ShellParts.PALMS[_shotgun.pump] - SHOTGUN_GRIP


func _update_pump() -> void:
	# The rear and front stops coincide with the two clicks in shotgun_cycle.wav.
	var t := PUMP_CYCLE * (1.0 - _shot_cooldown[SHOTGUN] / float(_shotgun.interval))
	var stroke := smoothstep(0.14, PUMP_REAR_STOP, t) - smoothstep(0.41, 0.57, t)
	pump.position = _pump_contact() - Vector2(roundf(PUMP_TRAVEL * stroke), 0)


func _physics_process(delta: float) -> void:
	# A physics tick has a fixed real duration, including the tick that changes time scale.
	var real_seconds := 1.0 / Engine.physics_ticks_per_second
	var focus_seconds := real_seconds if _bullet_time else 0.0
	vitals.advance(delta, _move_player(delta), focus_seconds, real_seconds)
	actions.update_breathing_pose(vitals, not (_driving or _seated or _player_fallen() or _reload or _aim_held()))
	if _bullet_time and (vitals.focus <= 0.0 or not _aim_held()):
		_stop_bullet_time()


func _move_player(delta: float) -> bool:
	var time_moving := _move_time
	_move_time = 0.0
	if player.ejecting():
		player.advance_ejection(delta, _player_bounds)
		if _rider_died:
			player.body.rotation = move_toward(player.body.rotation, _rider_fall_side * PI * 0.5, delta * PI * 2.0)
		return false
	if _rider_died:
		return false
	var acting := actions.current != ActionPoses.Action.IDLE
	actions.advance(delta)
	if not acting and not _driving and not _seated and not _reload and _aim_held():
		_observe_aim(_aim_target(), delta)
	else:
		_reset_aim_threat()
	if acting:
		return false
	var movement := Vector2.ZERO
	if touch and touch.move_finger >= 0:
		movement = touch.movement
	elif get_window().has_focus():
		movement = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if _driving:
		if ignition.is_stopped():
			var previous := car.global_position
			var full_speed := _full_speed()
			car.drive(movement, _map_bounds, delta, full_speed)
			if not _driving:
				return false
			if car.combustion_engine:
				var distance := car.global_position.distance_to(previous)
				car.fuel_fraction = maxf(0.0, car.fuel_fraction - distance / DrivableVehicle.FULL_TANK_DISTANCE)
			if car.is_in_group(&"motorcycles"):
				var speed := clampf(car.global_position.distance_to(previous) / (car.drive_speed * delta), 0.0, 1.0)
				var throttle := movement.dot(Vector2.from_angle(car.heading * TAU / 8.0))
				motorcycle_audio.update_mix(speed, maxf(0.0, throttle) * (1.0 if full_speed else car.cruise_speed_ratio), delta)
			elif car.combustion_engine:
				engine_audio.update_mix(car.speed_ratio, delta)
			elif car.is_in_group(&"pedal_cycles"):
				# Only travel in the requested direction counts as pedaling.
				var progress := (car.global_position - previous).dot(movement.normalized())
				pedal_audio.set_cadence(progress / (delta * car.drive_speed))
		player.global_position = car.global_position
		return false
	if _seated:
		if movement.is_zero_approx():
			return false
		_stand_up()
	# Boarding input still resolves the nearest vehicle at the instant of the press.
	_hint_scan_in -= delta
	if _hint_scan_in <= 0 or player.global_position.distance_squared_to(_hint_scan_position) > 16.0 * 16.0:
		_hint_car = _nearest_vehicle()
		_hint_scan_in = 0.1
		_hint_scan_position = player.global_position
	elif not is_instance_valid(_hint_car) or not _hint_car.can_board(player.global_position):
		_hint_car = null
	_update_interaction_hint(_hint_car)
	if movement.is_zero_approx():
		player.advance_walk(0.0)
		return false

	var start_fraction := clampf((0.6 - time_moving) / delta, 0.0, 1.0)
	_move_time = minf(time_moving + delta, 0.6)
	var running := _full_speed() and not vitals.exhausted
	var speed := walk_speed * run_speed_multiplier if running else walk_speed
	if _aim_held():
		match _equipped:
			UZI: speed *= float(_uzi.move)
			SNIPER: speed *= float(_scoped.move)
			CARBINE: speed *= float(_carbine.move) + start_fraction * float(_carbine.get("start_move", 0.0))
			AK47: speed *= float(_ak.move) + start_fraction * float(_ak.get("start_move", 0.0))
			SHOTGUN: speed *= float(_shotgun.move)
	var previous := player.global_position
	var target := (previous + movement * speed * delta).clamp(_player_bounds.position, _player_bounds.end)
	player.velocity = (target - previous) / delta
	player.move_and_slide()
	if not _aim_held():
		_face_direction(movement)
	var distance := player.global_position.distance_to(previous)
	player.advance_walk(distance, running)
	return running and distance > 0.001


func _update_interaction_hint(near_car: DrivableVehicle) -> void:
	if near_car:
		interaction_text = "上车"
	elif _nearest_seat():
		interaction_text = "坐下"
	else:
		interaction_text = ""


func _nearest_vehicle() -> DrivableVehicle:
	var nearest: DrivableVehicle
	var best_squared := INF
	for vehicle: DrivableVehicle in get_tree().get_nodes_in_group(&"drivable_vehicles"):
		var distance_squared := vehicle.boarding_distance_squared(player.global_position)
		if distance_squared < best_squared:
			best_squared = distance_squared
			nearest = vehicle
	return nearest


func _nearest_seat() -> Marker2D:
	var nearest: Marker2D
	var best_distance := 15.0 * 15.0
	for seat: Marker2D in get_tree().get_nodes_in_group(&"planter_seats"):
		var offset := player.global_position - seat.global_position
		var distance := offset.length_squared()
		if distance >= best_distance or offset.dot(seat.global_transform.x) < -2.0:
			continue
		if not player.test_move(player.global_transform, -offset):
			nearest = seat
			best_distance = distance
	return nearest


func _sit_down(seat: Marker2D) -> void:
	_release_grenade(player.global_position, true)
	if _reload:
		_end_reload()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	if _equipped == SHOTGUN:
		_stow_shotgun()
	muzzle.clear_flash()
	sidearm.hide()
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.rest_hand(CharacterRig.Hand.RIGHT)
	_set_aim_cursor(false)
	player.velocity = Vector2.ZERO
	player.global_position = seat.global_position
	_face_direction(seat.global_transform.x)
	_standing_z = player.z_index
	if player.facing != CharacterRig.Facing.FRONT:
		player.z_index += 1
	player.set_seated(true)
	_seated = true
	interaction_text = "起身"


func _stand_up() -> void:
	player.set_seated(false)
	player.z_index = _standing_z
	_seated = false
	if _equipped == SHOTGUN:
		_resume_shotgun()


func _toggle_vehicle() -> bool:
	if _driving:
		var exit := car.exit_position(player, _player_bounds)
		if not exit.is_finite():
			return true
		_leave_vehicle(exit)
		return true
	var selected := _nearest_vehicle()
	if not selected:
		return false
	_board_vehicle(selected)
	return true


func _on_vehicle_destroyed() -> void:
	var side := -car.door_offset().normalized()
	var exit := car.exit_position(player, _player_bounds, side)
	if exit.is_finite():
		side = car.global_position.direction_to(exit)
	if not exit.is_finite():
		exit = car.global_position
	_leave_vehicle(exit)
	player.eject_from_vehicle(car, side * 150.0)
	interaction_text = ""


func _on_rider_thrown(launch: Vector2) -> void:
	if car.is_in_group(&"motorcycles") or car.is_in_group(&"pedal_cycles"):
		return
	_leave_vehicle(car.global_position, false)
	player.eject_from_vehicle(car, launch)
	interaction_text = ""


func _player_fallen() -> bool:
	return player.ejecting() or _rider_died


func _fall_from_vehicle() -> void:
	var side := car.door_offset().normalized()
	var launch := side * 125.0 + car.velocity.limit_length(100.0)
	_leave_vehicle(car.driver_fall_position(player, _player_bounds, side))
	player.eject_from_vehicle(car, launch)
	interaction_text = ""


func _leave_vehicle(exit: Vector2, park_vehicle := true) -> void:
	player.exposed_mount = null
	car.player_driven = false
	car.condition.destroyed.disconnect(_on_vehicle_destroyed)
	car.rider_thrown.disconnect(_on_rider_thrown)
	car.hard_impact.disconnect(camera.impact_kick)
	car.npc_damaged.disconnect(_on_vehicle_damage)
	if park_vehicle:
		car.park()
	pedal_audio.set_cadence(0.0)
	ignition.stop()
	engine_start.stop()
	engine_audio.stop()
	motorcycle_audio.stop()
	door_close.stop()
	if car.enclosed_doors:
		door_open.play()
	player.global_position = exit
	player.set_collision_layer_value(2, true)
	player.show()
	ammo_label.visible = _capacity.has(_equipped) or Arsenal.EXPLOSIVES.has(_equipped)
	if _equipped == SHOTGUN:
		_resume_shotgun()
	interaction_text = "上车"
	_driving = false
	camera.vehicle = null
	if vitals.armor.equipped >= 0:
		_set_rider_armor("")
	car.show_driver(false)


func _set_rider_armor(model: String) -> void:
	if car.driver_view and car.driver_view.has_method("wear_armor"):
		car.driver_view.wear_armor(model)
	elif car.mounted_rig and car.mounted_rig.has_node("ActionPoses"):
		car.mounted_rig.get_node("ActionPoses").wear_armor(model)
		car.driver_view.turn(car.heading)


func _board_vehicle(selected: DrivableVehicle, running_engine := false) -> void:
	_release_grenade(player.global_position, true)
	if selected.condition.wrecked:
		return
	_reset_aim_threat()
	car = selected
	car.player_driven = true
	if car.has_targetable_driver() and car.has_exposed_rider():
		player.exposed_mount = car
	car.condition.destroyed.connect(_on_vehicle_destroyed)
	car.rider_thrown.connect(_on_rider_thrown)
	car.hard_impact.connect(camera.impact_kick)
	car.npc_damaged.connect(_on_vehicle_damage)
	if _reload:
		_end_reload()
	if _equipped == SHOTGUN:
		_stow_shotgun()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	sidearm.hide()
	player.rest_hand(CharacterRig.Hand.RIGHT)
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.advance_walk(0.0)
	_set_aim_cursor(false)
	player.hide()
	player.set_collision_layer_value(2, false)
	player.global_position = car.global_position
	ammo_label.hide()
	door_open.stop()
	if car.enclosed_doors:
		door_close.play()
	if car.combustion_engine:
		if running_engine:
			_start_vehicle_engine()
		else:
			ignition.start()
			if not car.is_in_group(&"motorcycles"):
				engine_start.play()
	interaction_text = "下车"
	_driving = true
	camera.vehicle = car
	car.show_driver(true)
	_dress_driver()


func _dress_driver() -> void:
	if vitals.armor.equipped >= 0:
		_set_rider_armor(vitals.armor.MODELS[vitals.armor.equipped].id)


func _start_vehicle_engine() -> void:
	if car.is_in_group(&"motorcycles"):
		motorcycle_audio.start()
	else:
		engine_audio.start()


func _full_speed() -> bool:
	if touch and touch.move_finger >= 0:
		return touch.sprint_requested
	return Input.is_action_pressed("sprint")


func _aim_target() -> Vector2:
	if touch and (touch.firing or not touch.aim_direction.is_zero_approx()):
		var direction := touch.aim_direction
		if direction.is_zero_approx():
			direction = MeleeContact.DIRECTIONS[player.facing]
		var canvas := player.get_canvas_transform()
		var center := canvas * player.to_global(player.aim_center)
		return canvas.affine_inverse() * (center + direction * (132.0 if _equipped == SNIPER else 84.0))
	return player.get_global_mouse_position()


func _aim_held() -> bool:
	if touch and (touch.firing or not touch.aim_direction.is_zero_approx()):
		return true
	return Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and get_window().has_focus()


func _grenade_trigger_held() -> bool:
	return (touch and touch.firing) or (Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and get_window().has_focus())


func _toggle_bullet_time() -> void:
	if _bullet_time:
		_stop_bullet_time()
		return
	if not _aim_held() or vitals.focus <= 0 or _driving or _seated:
		return
	if _player_fallen() or actions.current != ActionPoses.Action.IDLE:
		return
	_previous_time_scale = Engine.time_scale
	_previous_audio_speed = AudioServer.playback_speed_scale
	Engine.time_scale = _previous_time_scale * BULLET_TIME_SCALE
	AudioServer.playback_speed_scale = _previous_audio_speed * BULLET_TIME_SCALE
	_bullet_time = true
	_focus_effect.enter(BULLET_TIME_SCALE)


func _stop_bullet_time() -> void:
	if _bullet_time:
		Engine.time_scale = _previous_time_scale
		AudioServer.playback_speed_scale = _previous_audio_speed
		_bullet_time = false
		_focus_effect.leave()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_PAUSED, NOTIFICATION_DISABLED, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT]:
		_reset_gatling()
		_stop_bullet_time()


func _report_attack(victims: Array, severity: int, offense: String) -> void:
	for npc in victims:
		if npc is NpcCombat and npc.rig is PoliceOfficer:
			severity = 3
			offense = "袭警"
			if npc.behavior == NpcCombat.Behavior.DEAD:
				offense = "杀害警员"
				break
	if severity > 0:
		crime_committed.emit(severity, victims, offense)


func _on_vehicle_damage(npc: NpcCombat) -> void:
	_report_attack([npc], 2 if npc.health == 0 else 0, "驾车致人死亡")


func _reset_aim_threat() -> void:
	_notice_in = 0.0
	_aimed_npc_id = 0
	_aimed_seconds = 0.0


func _observe_aim(target: Vector2, delta: float) -> void:
	_aimed_seconds += delta
	_notice_in -= delta
	if _notice_in > 0:
		return
	_notice_in = 0.1
	var aimed := GunContact.observe_target(player, target, traffic.observe_driver_aim if traffic else Callable())
	var id := aimed.get_instance_id() if aimed else 0
	if id != _aimed_npc_id or not aimed:
		_aimed_npc_id = id
		_aimed_seconds = 0.0
	elif _aimed_seconds >= AIM_THREAT_SECONDS:
		crime_committed.emit(1, [aimed], "持枪威胁")
		_aimed_seconds = 0.0


func _next_shot_number() -> int:
	return _volley_shots.get(_equipped, 0) + 1 if _burst.has(_equipped) else 1


func _spread_degrees() -> float:
	var stats: Dictionary
	match _equipped:
		PISTOL: return _pistol.spread_deg
		REVOLVER: return _revolver.spread_deg
		UZI: stats = _uzi
		CARBINE: stats = _carbine
		AK47: stats = _ak
		SHOTGUN: stats = _shotgun
		_: return FIXED_SPREAD_DEG.get(_equipped, 0.0)
	return Arsenal.PartLevels.breakpoint_spread(stats, _next_shot_number(), _move_time > 0.0)


func _spread_angle() -> float:
	var burst: float = _burst.get(_equipped, 0.0)
	if burst <= 0.0 or _equipped == SNIPER:
		return 0.0
	return deg_to_rad(maxf(0.1, _spread_degrees())) * burst


func _set_aim_cursor(active: bool) -> void:
	camera.scoped = active and _equipped == SNIPER
	camera.touch_scope_pressure = touch.aim_pressure() if camera.scoped and touch and touch.aim_finger >= 0 else -1.0
	if camera.scoped or aim_cursor.glass:
		aim_cursor.set_glass(_scoped.reticle if camera.scoped else 0,_shot_cooldown[SNIPER],SHOT_INTERVALS[SNIPER],_rounds[SNIPER],_scoped.get("reticle_level", 1))
	camera.aim_lead_scale = 1.0
	if active:
		match _equipped:
			REVOLVER: camera.aim_lead_scale = _revolver.lead
			UZI: camera.aim_lead_scale = _uzi.lead
			CARBINE: camera.aim_lead_scale = _carbine.lead
			AK47: camera.aim_lead_scale = _ak.lead
			SHOTGUN: camera.aim_lead_scale = _shotgun.lead
		var target := _aim_target()
		camera.aim_displacement = target - player.to_global(player.aim_center)
		var touch_aim := touch != null and not touch.aim_direction.is_zero_approx()
		if touch_aim and _capacity.has(_equipped) and not _reload:
			var origin := muzzle.global_position
			var ray := shot_direction(target)
			var start := GunContact.shot_start(player.to_global(player.aim_center), origin, ray)
			var hit := _street_contact(GunContact.residents(player), _targetable_drivers(), start, origin, ray)
			if is_finite(hit.first_distance):
				target = start + ray * hit.first_distance
		aim_cursor.place(player, target, touch_aim)
		aim_cursor.scale = Vector2.ONE if touch and touch.aim_finger >= 0 else Vector2(2, 2) / get_viewport().get_stretch_transform().get_scale()
		var angle := _spread_angle()
		var radius := 0.0
		if angle > 0.0:
			var muzzle_on_hud := aim_cursor.get_global_transform_with_canvas().affine_inverse() * muzzle.get_global_transform_with_canvas().origin
			radius = muzzle_on_hud.length() * tan(angle)
		aim_cursor.set_spread_radius(radius)
	else:
		_stop_bullet_time()
		camera.aim_displacement = Vector2.ZERO
	if active == aim_cursor.visible:
		return
	aim_cursor.visible = active
	if not active:
		aim_cursor.clear_hit_result()
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if active else Input.MOUSE_MODE_VISIBLE


func _exit_tree() -> void:
	_set_aim_cursor(false)


func _face_direction(direction: Vector2) -> void:
	if direction.is_zero_approx():
		return
	# Equal diagonal components use the side profile.
	var facing: CharacterRig.Facing
	if absf(direction.x) >= absf(direction.y):
		facing = CharacterRig.Facing.LEFT if direction.x < 0 else CharacterRig.Facing.RIGHT
	else:
		facing = CharacterRig.Facing.BACK if direction.y < 0 else CharacterRig.Facing.FRONT
	if player.facing != facing:
		player.facing = facing


func _process(delta: float) -> void:
	if _player_fallen():
		_reset_gatling()
		return
	var pump_before := _shot_cooldown[SHOTGUN]
	_advance_shot_cooldowns(delta)
	if _driving or _seated or actions.current != ActionPoses.Action.IDLE:
		_reset_gatling()
		return
	var aiming := _aim_held()
	if _equipped == Arsenal.GRENADE:
		var trigger := _grenade_trigger_held()
		if trigger:
			_grenade_target = _aim_target()
			if not _grenade_aim_down:
				_prime_grenade(_grenade_target)
		elif _grenade_aim_down:
			_release_grenade(_grenade_target)
		_grenade_aim_down = trigger
		aim_cursor.set_fuse(_held_charge.fuse / Charge.FUSE if _held_charge else -1.0)
	var pumping := _equipped == SHOTGUN and pump_before > 0.0
	if pumping:
		_update_pump()
	if aiming and (pumping or not _reload):
		aim_at(_aim_target())
	_set_aim_cursor(aiming)
	if pumping:
		if not aiming:
			if player.facing != _pump_facing:
				_pump_direction = [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT][player.facing]
			aim_at(player.to_global(player.aim_center + _pump_direction * 100.0))
		var remaining := _shot_cooldown[SHOTGUN]
		var eject_at := float(_shotgun.interval) * (1.0 - PUMP_REAR_STOP / PUMP_CYCLE)
		if pump_before > eject_at and remaining <= eject_at:
			var shell := SpentShell.new()
			shell.z_index = player.z_index
			$Objects.add_child(shell)
			shell.eject(sidearm.to_global(EJECTION_PORT), sidearm.global_transform.x.normalized())
		if remaining > 0.0:
			return
	if Arsenal.GUNS.has(_equipped) and (not arsenal.has_round(_equipped) or _reload_after_pump) and _shot_cooldown[_equipped] == 0.0:
		_start_reload()
	if _reload:
		return
	var automatic_fire := _advance_trigger(delta, aiming)
	if aiming:
		if automatic_fire:
			_try_fire(_aim_target())
	elif _throw_time > 0.0 and _equipped == Arsenal.GRENADE:
		_throw_time = maxf(0.0, _throw_time - delta)
		var t := 1.0 - _throw_time / 0.19
		var finish := player.aim_center + _throw_direction * 30.0
		var wrist := _throw_start.lerp(finish, smoothstep(0.0, 0.66, t))
		wrist.y -= 13.0 * sin(PI * minf(t / 0.66, 1.0))
		player.pose_hand(CharacterRig.Hand.RIGHT, wrist.round(), _throw_direction.angle(), false)
		if _throw_time == 0.0:
			player.rest_hand(CharacterRig.Hand.RIGHT)
	elif sidearm.visible:
		if _recoil:
			_recoil.kill()
		_pullback = 0.0
		muzzle.clear_flash()
		sidearm.hide()
		player.rest_hand(CharacterRig.Hand.RIGHT)
		if _two_handed():
			player.rest_hand(CharacterRig.Hand.LEFT)


func _reset_gatling() -> void:
	if _gatling_elapsed > 0.0:
		_gatling_elapsed = 0.0
		_gatling_phase = 0.0
		sidearm.frame = 0
		gatling_motor.stop()


func _advance_trigger(delta: float, aiming: bool) -> bool:
	var mouse_trigger := Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	var held := aiming and (mouse_trigger or (touch and touch.firing))
	if _equipped != GATLING:
		return held and _equipped in AUTOMATIC_WEAPONS
	if not held or not arsenal.has_round(GATLING):
		_reset_gatling()
		return false
	_gatling_elapsed = minf(_gatling_elapsed + delta, GATLING_WARMUP)
	var progress := _gatling_elapsed / GATLING_WARMUP
	gatling_motor.pitch_scale = lerpf(0.55, 1.65, progress)
	if not gatling_motor.playing:
		gatling_motor.play()
	var speed := lerpf(4.0, 22.0, progress)
	_gatling_phase = fmod(_gatling_phase + delta * speed, float(sidearm.hframes))
	sidearm.frame = int(_gatling_phase)
	return _gatling_elapsed >= GATLING_WARMUP


func _advance_shot_cooldowns(delta: float) -> void:
	for weapon: Texture2D in _shot_cooldown:
		var pump_stowed := weapon == SHOTGUN and (_driving or _seated or _equipped != SHOTGUN)
		var cooldown := 0.0 if pump_stowed else _shot_cooldown[weapon]
		if _burst.has(weapon) and delta > cooldown:
			var recovery: float = BURST_RECOVERY * (_recovery_rates.get(weapon, 1.0) + _shot_recovery_bonus.get(weapon, 0.0))
			var remaining := maxf(0.0, _burst[weapon] - (delta - cooldown) * recovery)
			if remaining == 0.0:
				_burst.erase(weapon)
				_volley_shots.erase(weapon)
				_shot_recovery_bonus.erase(weapon)
			else:
				_burst[weapon] = remaining
		if not pump_stowed:
			_shot_cooldown[weapon] = maxf(0.0, cooldown - delta)


func aim_at(target: Vector2, actor: CharacterRig = null) -> void:
	if not actor:
		actor = player
	var direction := actor.to_local(target) - actor.aim_center
	if not direction.is_zero_approx():
		actor.facing = MeleeContact.facing(direction)
	if Arsenal.EXPLOSIVES.has(_equipped) and arsenal.charges[_equipped] == 0 and not _held_charge:
		sidearm.hide()
		actor.rest_hand(CharacterRig.Hand.RIGHT)
		return
	sidearm.show()
	if _held_charge and _equipped == Arsenal.GRENADE:
		_held_charge.pose_aim(target, sidearm)
		return
	# Keep the grip below the barrel when aiming across the body.
	if not direction.is_zero_approx():
		sidearm.scale.y = -1.0 if direction.x < 0 else 1.0
	if _two_handed():
		var forward := direction.normalized()
		if forward.is_zero_approx():
			forward = Vector2.RIGHT.rotated(actor.grip(CharacterRig.Hand.RIGHT).rotation)
		var shoulder := actor.aim_center + Vector2(-16.0 * forward.y, 0)
		var rear := shoulder + forward * (12.0 - _pullback)
		var behind := actor.facing == CharacterRig.Facing.BACK
		actor.pose_hand(CharacterRig.Hand.RIGHT, rear.round(), forward.angle(), behind)
		var contact: Vector2
		if _equipped == SHOTGUN:
			contact = pump.position
			_pump_direction = forward
			_pump_facing = actor.facing
		else:
			var art: Dictionary = RIFLE_ART[_equipped]
			contact = art.forend - art.grip
			if _equipped == CARBINE:
				contact = _carbine.support - art.grip
			elif _equipped == AK47:
				contact = _ak.support - art.grip
			elif _equipped == SNIPER:
				contact = _scoped.support - art.grip
		var support := actor.to_local(sidearm.to_global(contact))
		actor.pose_hand(CharacterRig.Hand.LEFT, support.round(), 0.0, behind)
	else:
		actor.aim_hand_at(CharacterRig.Hand.RIGHT, target, _pullback)


func _sticky_armed() -> bool:
	return is_instance_valid(_planted_charge)


func _update_ammo(emphasize := true) -> void:
	if _equipped == SNIPER and camera.scoped:
		aim_cursor.set_glass(_scoped.reticle,_shot_cooldown[SNIPER],SHOT_INTERVALS[SNIPER],_rounds[SNIPER],_scoped.get("reticle_level", 1))
	if _equipped == SHOTGUN and _shotgun_view:
		_shotgun_view.configure_body(_shotgun_mask, _rounds[SHOTGUN], _shotgun.get("indicator_level", 1))
	grenade_slot.sync(arsenal, _equipped, _sticky_armed())
	if arsenal.unlimited_ammo:
		ammo_label.show_value("∞", false)
	elif _last_firearm == GATLING:
		ammo_label.show_value(str(_rounds[GATLING]), emphasize)
	else:
		var reserve: int = arsenal.reserve[Arsenal.GUNS[_last_firearm].ammo]
		ammo_label.show_value("%d / %d" % [_rounds[_last_firearm], reserve], emphasize)


func has_reload_supply() -> bool:
	return not arsenal.unlimited_ammo and Arsenal.GUNS.has(_equipped) and _rounds[_equipped] < _capacity[_equipped] and arsenal.reserve[Arsenal.GUNS[_equipped].ammo] > 0


func _start_reload() -> void:
	if _reload or not has_reload_supply():
		return
	if _equipped == SHOTGUN and _shot_cooldown[SHOTGUN] > 0.0:
		_reload_after_pump = true
		return
	_reload_after_pump = false
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	if MAGAZINE_ART.has(_equipped):
		_start_magazine_reload()
		return
	if _equipped == SHOTGUN:
		_start_shotgun_reload()
		return
	_capture_reload_pose()
	if not sidearm.visible:
		var facing_left := player.facing == CharacterRig.Facing.LEFT
		sidearm.scale.y = -1.0 if facing_left else 1.0
		_start_angle = PI if facing_left else 0.0
	sidearm.show()
	_reload_sound = revolver_reload
	_reload = create_tween()
	var supply := mini(_capacity[REVOLVER] - _rounds[REVOLVER], arsenal.reserve[Arsenal.Ammo.REVOLVER])
	var batches := ceili(supply/2.0) if _revolver.strip else 1
	var duration := float(_revolver.step) if _revolver.strip else float(_revolver.reload)
	_reload_sound.pitch_scale = RELOAD_DURATION / (duration * batches)
	_reload_sound.play()
	reload_magazine.scale = Vector2.ONE
	reload_magazine.texture = REV_LOADERS
	_pose_reload(0.0)
	for batch in batches:
		_reload.tween_method(_pose_reload, 0.0, 1.0, duration)
		_reload.tween_callback(_seat_revolver_batch)
	_reload.tween_callback(_end_reload)


func _seat_revolver_batch() -> void:
	arsenal.transfer_rounds(REVOLVER, 2 if _revolver.strip else _capacity[REVOLVER])
	_update_ammo(false)


func _capture_reload_pose() -> void:
	_right_start = player.hands[CharacterRig.Hand.RIGHT].position
	_left_start = player.hands[CharacterRig.Hand.LEFT].position
	_start_angle = player.grip(CharacterRig.Hand.RIGHT).rotation


func _pose_reload(t: float) -> void:
	var behind := false
	if _aim_held():
		aim_at(_aim_target())
		player.rest_hand(CharacterRig.Hand.LEFT)
		_capture_reload_pose()
		behind = player.hands[CharacterRig.Hand.RIGHT].show_behind_parent
	# Both hands meet once, then return to their starting pose.
	var reach := 0.5 - 0.5 * cos(TAU * t)
	var tuck := _right_start.lerp(player.aim_center, 0.35) + Vector2(0, 4)
	player.pose_hand(CharacterRig.Hand.RIGHT, _right_start.lerp(tuck, reach).round(), _start_angle, behind)
	var face := player.to_local(sidearm.to_global(Vector2(4,-2)))
	var pocket := _left_start + Vector2(-7,9)
	var support := pocket.lerp(face, smoothstep(0.05,0.53,t) - smoothstep(0.64,0.98,t))
	player.pose_hand(CharacterRig.Hand.LEFT, _left_start.lerp(support, minf(1,reach*3)).round(), _start_angle, behind)
	var missing := mini(_capacity[REVOLVER]-_rounds[REVOLVER], arsenal.reserve[Arsenal.Ammo.REVOLVER])
	var entering := mini(2,missing) if _revolver.strip else missing
	var inserted := t >= 0.60
	_cylinder_view.openness = minf(1.0, reach*2.5)
	_cylinder_view.seated = _rounds[REVOLVER] + (entering if inserted and not _revolver.strip else 0)
	_cylinder_view.queue_redraw()
	var loader := Rev.variant(arsenal.revolver_fitted, Rev.Slot.LOADER)
	reload_magazine.visible = loader > 0 and t > 0.08 and t < 0.94
	if reload_magazine.visible:
		var remaining := missing - (entering if inserted else 0)
		reload_magazine.region_rect = Rect2(24*remaining,(loader-1)*16,24,16)
		reload_magazine.scale.y = sidearm.scale.y
		reload_magazine.position = Vector2(-12,-8*sidearm.scale.y)



func _prepare_reload_hold() -> void:
	if not sidearm.visible:
		var forward: Vector2 = [Vector2.DOWN, Vector2.UP, Vector2.RIGHT, Vector2.LEFT][player.facing]
		aim_at(player.to_global(player.aim_center + forward * 100.0))
	_capture_reload_pose()


func _start_shotgun_reload() -> void:
	_prepare_reload_hold()
	_reload_sound = shotgun_shell
	_reload = create_tween()
	var started_empty := _rounds[SHOTGUN] == 0
	var from_leather: bool = started_empty and _shotgun.side == 1
	_reload.tween_method(_pose_shotgun_roll.bind(from_leather), 0.0, 1.0, 0.23)
	for shell_index in mini(_capacity[SHOTGUN] - _rounds[SHOTGUN], arsenal.reserve[Arsenal.Ammo.SHELL]):
		var duration := ShellParts.insert_time(_shotgun.side, started_empty, shell_index, _shotgun)
		var seat := duration * SHELL_SEAT / SHELL_TIME
		_reload.tween_method(_pose_shell_insert.bind(from_leather and shell_index == 0), 0.0, SHELL_TIME, duration)
		_reload.parallel().tween_callback(_play_shell_insert.bind(duration)).set_delay(seat - SHELL_CLICK*duration/SHELL_TIME)
		_reload.parallel().tween_callback(_seat_shell).set_delay(seat)
	_reload.tween_method(_pose_shotgun_roll.bind(false), 1.0, 0.0, 0.20)
	_reload.tween_callback(_end_reload)


# Bring the receiver across the body so its underside reads at the gameplay scale.
func _pose_reload_hold(roll: float, incline: float) -> void:
	if _aim_held():
		aim_at(_aim_target())
		if not _two_handed():
			player.rest_hand(CharacterRig.Hand.LEFT)
		_capture_reload_pose()
	var leftward := cos(_start_angle) < -0.05
	match player.facing:
		CharacterRig.Facing.LEFT: leftward = true
		CharacterRig.Facing.RIGHT: leftward = false
	var mirror := -1.0 if leftward else 1.0
	var behind := player.facing == CharacterRig.Facing.BACK
	var chest := Vector2(mirror * (24.0 if behind else 11.0), -27)
	var angle := -incline if not leftward else -PI + incline
	sidearm.scale.y = mirror
	player.pose_hand(CharacterRig.Hand.RIGHT, _right_start.lerp(chest, roll).round(),
			lerp_angle(_start_angle, angle, roll), behind)


func _pose_loading_hold(roll: float) -> void:
	_pose_reload_hold(roll, 0.38)
	loading_gate.visible = roll > 0.12
	loading_gate.frame = roundi(3.0 * roll)
	pump.position = _pump_contact() + Vector2(0, -roundf(2 * roll))


func _reload_pocket() -> Vector2:
	var x := 22.0 if player.facing == CharacterRig.Facing.BACK else 7.0
	return Vector2(x * sidearm.scale.y, -13)


func _play_shell_insert(duration: float) -> void:
	shotgun_shell.pitch_scale = SHELL_TIME / duration
	shotgun_shell.play()


func _shell_source(leather: bool) -> Vector2:
	if leather:
		return player.to_local(sidearm.to_global(ShellParts.LEATHER_PICKUP - SHOTGUN_GRIP))
	return _reload_pocket()


func _pose_shotgun_roll(progress: float, leather := false) -> void:
	var roll := smoothstep(0.0, 1.0, progress)
	_pose_loading_hold(roll)
	live_shell.hide()
	var grip_pos := player.to_local(sidearm.to_global(pump.position))
	player.pose_hand(CharacterRig.Hand.LEFT, grip_pos.lerp(_shell_source(leather), roll).round(),
			player.grip(CharacterRig.Hand.RIGHT).rotation, player.facing == CharacterRig.Facing.BACK)


func _pose_shell_insert(t: float, leather := false) -> void:
	_pose_loading_hold(1.0)
	var pocket := _reload_pocket()
	# Fingertips carry the exposed round, then advance as the port masks its nose.
	var mouth := Vector2(14, -4)
	var lined_up := player.to_local(sidearm.to_global(mouth - Vector2(14, 0)))
	var seated := player.to_local(sidearm.to_global(mouth - Vector2(3, 0)))
	var push := smoothstep(0.30, SHELL_SEAT, t)
	var palm := _shell_source(leather).lerp(lined_up, smoothstep(0.04, 0.30, t)).lerp(seated, push)
	if leather and t >= 0.04:
		_shotgun_view.set_loop_empty(true)
	palm = palm.lerp(pocket, smoothstep(SHELL_SEAT + 0.04, SHELL_TIME, t))
	var angle := player.grip(CharacterRig.Hand.RIGHT).rotation
	player.pose_hand(CharacterRig.Hand.LEFT, palm.round(), angle, player.facing == CharacterRig.Facing.BACK)
	var exposed := roundi(live_shell.texture.get_width() * (1.0 - push))
	live_shell.visible = t >= 0.04 and exposed > 0
	live_shell.scale.y = sidearm.scale.y
	live_shell.position = Vector2(3, -2 * sidearm.scale.y)
	live_shell.region_rect = Rect2(0, 0, exposed, live_shell.texture.get_height())


func _start_magazine_reload() -> void:
	_prepare_reload_hold()
	var rifle := RIFLE_ART.has(_equipped)
	reload_magazine.texture = MAGAZINE_ART[_equipped].mag
	_pull_loop = _equipped == SNIPER and _scoped.mag == 3 and _rounds[SNIPER] == 0
	if _equipped == SNIPER:
		reload_magazine.texture = SCOPED_MAGAZINES[_scoped.mag]
	if _equipped == UZI:
		reload_magazine.texture = UZI_MAGAZINES[_uzi_mag]
	elif _equipped == CARBINE:
		reload_magazine.texture = CARBINE_MAGAZINES[_carbine.mag]
	elif _equipped == AK47:
		reload_magazine.texture = AK_MAGAZINES[_ak.mag]
	if _equipped == PISTOL:
		match Arsenal.slot_part(arsenal.fitted, Arsenal.Slot.MAGAZINE):
			Arsenal.Part.MAGAZINE:
				reload_magazine.texture = preload("res://buildings/ridge_arms/workbench/extended_magazine.png")
			Arsenal.Part.LONG_MAGAZINE:
				reload_magazine.texture = preload("res://buildings/ridge_arms/workbench/long_magazine.png")
			Arsenal.Part.FLUSH_MAG:
				reload_magazine.texture = preload("res://buildings/ridge_arms/workbench/flush_magazine.png")
			Arsenal.Part.FINGER_MAG:
				reload_magazine.texture = preload("res://buildings/ridge_arms/workbench/finger_magazine.png")
			Arsenal.Part.SHORT_MAG:
				reload_magazine.texture = preload("res://buildings/ridge_arms/workbench/short_magazine.png")
	match _equipped:
		AK47: _reload_sound = ak47_reload
		CARBINE, SNIPER: _reload_sound = carbine_reload
		_: _reload_sound = uzi_reload
	var duration := RELOAD_DURATION if rifle else UZI_RELOAD_DURATION
	var seat := CARBINE_SEAT if rifle else UZI_SEAT
	var speed := UZI_RELOAD_DURATION / float(_pistol.reload) if _equipped == PISTOL else 1.0
	if _equipped == UZI:
		speed = UZI_RELOAD_DURATION / (float(_uzi.reload) + (float(_uzi.get("empty_reload", 0.0)) if _rounds[UZI] == 0 else 0.0))
	elif _equipped == CARBINE:
		speed = RELOAD_DURATION / float(_carbine.reload)
	elif _equipped == AK47:
		speed = RELOAD_DURATION / (float(_ak.reload) + (float(_ak.get("partial_reload", 0.0)) if _rounds[AK47] > 0 else 0.0))
	elif _equipped == SNIPER:
		var elapsed := float(_scoped.reload)
		if _pull_loop:
			elapsed += float(_scoped.empty_reload) + Scoped.EMPTY_PULL_SAVING
		speed = RELOAD_DURATION / elapsed
	_reload_sound.pitch_scale = speed
	_reload_sound.play()
	_reload = create_tween().set_speed_scale(speed)
	if _pull_loop:
		var release := 0.125
		var extracted := lerpf(release,seat,0.46)
		var pull_time := extracted-release-Scoped.EMPTY_PULL_SAVING*speed
		_reload.tween_method(_pose_magazine_reload,0.0,release,release)
		_reload.tween_callback(_reload_sound.set_pitch_scale.bind(speed*(extracted-release)/pull_time))
		_reload.tween_method(_pose_magazine_reload,release,extracted,pull_time)
		_reload.tween_callback(_reload_sound.set_pitch_scale.bind(speed))
		_reload.tween_method(_pose_magazine_reload,extracted,seat,seat-extracted)
		_reload.tween_callback(_fill_magazine)
		_reload.tween_method(_pose_magazine_reload,seat,duration,duration-seat)
		_reload.tween_callback(_end_reload)
		return
	_reload.tween_method(_pose_magazine_reload, 0.0, duration, duration)
	_reload.parallel().tween_callback(_fill_magazine).set_delay(seat)
	_reload.tween_callback(_end_reload)


func _pose_magazine_reload(t: float) -> void:
	var rifle := RIFLE_ART.has(_equipped)
	var art: Dictionary = MAGAZINE_ART[_equipped]
	var release := 0.125 if rifle else 0.155
	var seat := CARBINE_SEAT if rifle else UZI_SEAT
	var duration := RELOAD_DURATION if rifle else UZI_RELOAD_DURATION
	var lift := smoothstep(0.0, release, t) - smoothstep(seat + 0.06, duration, t)
	_pose_reload_hold(lift, art.incline)

	# Magazine top and finger contact are in the gun's and magazine's local pixels.
	var socket: Vector2 = art.socket
	var density := 2 if _equipped in [PISTOL, CARBINE, AK47, SNIPER] else 1
	var grab: Vector2 = art.grab
	if _equipped == SNIPER:
		grab = Scoped.GRABS[_scoped.mag] if _scoped.mag != 3 or _pull_loop else Vector2(5,8)
	elif _equipped == UZI and _uzi_mag:
		grab = Vector2(3, reload_magazine.texture.get_height() - 2)
	elif _equipped == AK47:
		grab = Vector2([9,6,13,9][int(_ak.mag)], reload_magazine.texture.get_height()/density-3)
	elif _equipped == CARBINE and _carbine.mag:
		grab = Vector2([7,4,9,6][int(_carbine.mag)], reload_magazine.texture.get_height()/density-2)
	var depth: int = art.depth
	var home := player.to_local(sidearm.to_global(socket + grab))
	var low := player.to_local(sidearm.to_global(socket + grab + art.travel))
	var pocket := _reload_pocket()
	var phase := clampf((t - release) / (seat - release), 0.0, 1.0)
	var pull := smoothstep(0.0, 0.24, phase)
	var push := smoothstep(0.80, 1.0, phase)
	var palm := home.lerp(low, pull).lerp(pocket, smoothstep(0.24, 0.46, phase))
	palm = palm.lerp(low, smoothstep(0.54, 0.80, phase)).lerp(home, push)
	var angle := player.grip(CharacterRig.Hand.RIGHT).rotation
	var tilt := (smoothstep(0.22, 0.45, phase) - smoothstep(0.55, 0.80, phase)) * sidearm.scale.y
	var support := _left_start
	if _equipped == SNIPER:
		support = player.to_local(sidearm.to_global(_scoped.support - RIFLE_ART[SNIPER].grip))
	player.pose_hand(CharacterRig.Hand.LEFT, support.lerp(palm, lift).round(),
			angle + tilt * 0.40, player.facing == CharacterRig.Facing.BACK)

	var detached := t >= release and t < seat
	if _equipped == CARBINE:
		_carbine_view.configure(_carbine_mask, detached)
	elif _equipped == AK47:
		_ak_view.configure(_ak_mask, detached)
	elif _equipped == UZI and _uzi_mask:
		_uzi_view.configure(_uzi_mask, detached)
	else:
		_set_base_texture(art.empty if detached else _equipped)
	reload_magazine.visible = detached and (phase < 0.46 or phase >= 0.54)
	if reload_magazine.visible:
		# Reveal the hidden top on extraction, then mask it again during insertion.
		var hidden_rows := roundi(depth * (1.0 - pull + push))
		var size := reload_magazine.texture.get_size()
		reload_magazine.scale = Vector2(1.0, sidearm.scale.y) / density
		reload_magazine.position = Vector2(-grab.x, (hidden_rows - grab.y) * sidearm.scale.y)
		reload_magazine.region_rect = Rect2(0, hidden_rows*density, size.x, size.y - hidden_rows*density)


func _fill_magazine() -> void:
	arsenal.transfer_rounds(_equipped, _capacity[_equipped] - _rounds[_equipped])
	_update_ammo()


func _seat_shell() -> void:
	arsenal.transfer_rounds(SHOTGUN, 1)
	_update_ammo()


func _end_reload() -> void:
	if _equipped == AK47 and _ak_view:
		_ak_view.configure(_ak_mask, false)
	if _equipped == CARBINE and _carbine_view:
		_carbine_view.configure(_carbine_mask, false)
	if _equipped == UZI and _uzi_view:
		_uzi_view.configure(_uzi_mask, false)
	if _equipped == REVOLVER:
		reload_magazine.hide()
		_cylinder_view.openness = 0.0
		_cylinder_view.queue_redraw()
	if MAGAZINE_ART.has(_equipped):
		reload_magazine.hide()
		_set_base_texture(_equipped)
	if _equipped == SHOTGUN:
		live_shell.hide()
		loading_gate.hide()
		pump.position = _pump_contact()
		_shotgun_view.set_loop_empty(false)
	_show_sidearm_parts()
	_reload_sound.stop()
	_reload_sound.pitch_scale = 1.0
	_reload.kill()
	_reload = null
	player.rest_hand(CharacterRig.Hand.LEFT)
	player.rest_hand(CharacterRig.Hand.RIGHT)
	if _aim_held():
		aim_at(_aim_target())
	else:
		sidearm.hide()


func _strike_npc(punch: int) -> void:
	var closest: NpcCombat
	var best := INF
	var residents := GunContact.residents(player)
	for npc in residents:
		if npc.fallen():
			continue
		var distance := MeleeContact.distance_to_target(player, npc.rig)
		if distance < best:
			best = distance
			closest = npc
	var cycle: DrivableVehicle
	if traffic:
		for rider in traffic.vehicles_with_targetable_drivers():
			if not rider.has_exposed_rider():
				continue
			var distance := MeleeContact.distance_to_target(player, rider)
			if distance < best:
				best = distance
				cycle = rider
	if cycle:
		var victim := traffic.hit_rider(cycle, player, MeleeContact.DAMAGE[punch], false)
		_alert_melee_witnesses(residents, victim as NpcCombat)
		_report_attack([victim], 1, "殴打他人")
	elif closest:
		closest.take_hit(player, MeleeContact.DAMAGE[punch])
		_alert_melee_witnesses(residents, closest)
		_report_attack([closest], 1, "殴打他人")


func _alert_melee_witnesses(residents: Array[NpcCombat], victim: NpcCombat) -> void:
	var witnesses: Array[NpcCombat] = []
	var helper: NpcCombat
	var nearest := INF
	for npc in residents:
		if npc == victim or not npc.can_witness_melee(player):
			continue
		witnesses.append(npc)
		# A continuing combo only renews an existing witness's attention.
		var distance := npc.rig.global_position.distance_squared_to(player.global_position)
		if npc.behavior != NpcCombat.Behavior.WATCHING and distance < nearest:
			nearest = distance
			helper = npc
	if helper and randf() >= melee_help_chance:
		helper = null
	for npc in witnesses:
		npc.notice_melee(player, npc == helper)


func play_player_hit(damage := 12.0, gun: Texture2D = null) -> void:
	vitals.take_damage(damage, gun)
	if damage > 0.0 and _driving and car.has_targetable_driver():
		if vitals.health <= 0.0:
			_fall_from_vehicle()
			_rider_died = true
			_rider_fall_side = -1.0 if player.facing == CharacterRig.Facing.RIGHT else 1.0
			player.get_node("SunShadow").hide()
			sidearm.hide()
		elif car.mounted_rig:
			car.mounted_rig.flash_on_hit()
		return
	if not _driving and not _seated and not _player_fallen():
		player.flash_on_hit()


func _play_action(action: ActionPoses.Action) -> void:
	_release_grenade(player.global_position, true)
	_grenade_aim_down = _equipped == Arsenal.GRENADE and _grenade_trigger_held()
	if _reload:
		_end_reload()
	if _recoil:
		_recoil.kill()
	_pullback = 0.0
	muzzle.clear_flash()
	sidearm.hide()
	_set_aim_cursor(false)
	player.velocity = Vector2.ZERO
	actions.play(action)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_bullet_time"):
		_toggle_bullet_time()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT and not event.pressed:
		_stop_bullet_time()
	if _player_fallen():
		return
	if OS.is_debug_build() and event.is_action_pressed("preview_player_hit"):
		play_player_hit()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("melee_attack") and not (_driving or _seated or _reload):
		if actions.current == ActionPoses.Action.MELEE:
			actions.queue_punch()
		elif actions.current == ActionPoses.Action.IDLE:
			_play_action(ActionPoses.Action.MELEE)
		get_viewport().set_input_as_handled()
		return
	if actions.current != ActionPoses.Action.IDLE:
		return
	if event.is_action_pressed("interact_vehicle"):
		if _seated:
			_stand_up()
		elif not _toggle_vehicle():
			var seat := _nearest_seat()
			if seat:
				_sit_down(seat)
		get_viewport().set_input_as_handled()
		return
	if _driving or _seated:
		return
	if event.is_action_pressed("reload_revolver") and _capacity.has(_equipped):
		if _equipped == REVOLVER and _revolver.strip and _reload:
			_end_reload()
		else:
			_start_reload()
		get_viewport().set_input_as_handled()
		return
	for key: StringName in Arsenal.EQUIP_ACTIONS:
		if event.is_action_pressed(key):
			var selection := arsenal.item_for_action(key)
			if selection:
				_equip(selection)
				if sidearm.visible:
					aim_at(_aim_target())
			get_viewport().set_input_as_handled()
			return
	var click := event as InputEventMouseButton
	if click == null or not get_window().has_focus():
		return
	if _equipped == Arsenal.GRENADE and click.button_index == MOUSE_BUTTON_RIGHT:
		var target := get_canvas_transform().affine_inverse() * click.position
		if click.pressed:
			_prime_grenade(target)
		else:
			_release_grenade(target)
		get_viewport().set_input_as_handled()
		return
	if click.button_index != MOUSE_BUTTON_LEFT or not click.pressed:
		return
	if not (click.button_mask & MOUSE_BUTTON_MASK_RIGHT) and _equipped != Arsenal.STICKY:
		return

	get_viewport().set_input_as_handled()
	_reset_gatling()
	_try_fire(get_canvas_transform().affine_inverse() * click.position)


func shot_direction(target: Vector2) -> Vector2:
	var forward := muzzle.global_transform.x.normalized()
	var to_cursor := target - muzzle.global_position
	return to_cursor.normalized() if to_cursor.dot(forward) > 0.0 else forward


func _try_fire(target: Vector2, actor: CharacterRig = null, indoor_hit := Callable()) -> void:
	if _equipped == Arsenal.GRENADE or (_equipped == GATLING and _gatling_elapsed < GATLING_WARMUP):
		return
	if _equipped == Arsenal.STICKY:
		_use_sticky()
		return
	if _reload and (_equipped == SHOTGUN or (_equipped == REVOLVER and _revolver.strip and _shot_cooldown[REVOLVER] <= 0.0)) and _rounds[_equipped] > 0:
		_end_reload()
	if _capacity.has(_equipped):
		if _reload or _shot_cooldown[_equipped] > 0.0 or not arsenal.has_round(_equipped):
			return
		if not arsenal.unlimited_ammo:
			_rounds[_equipped] -= 1
		match _equipped:
			PISTOL: _shot_cooldown[_equipped] = _pistol.interval
			REVOLVER: _shot_cooldown[_equipped] = _revolver.interval
			CARBINE: _shot_cooldown[_equipped] = _carbine.interval
			SHOTGUN: _shot_cooldown[_equipped] = _shotgun.interval
			_: _shot_cooldown[_equipped] = SHOT_INTERVALS[_equipped]
		_update_ammo(_rounds[_equipped] == 0)

	aim_at(target, actor)
	var origin := muzzle.global_position
	var direction := shot_direction(target)

	var raw_degrees := _spread_degrees()
	var degrees := 0.0 if _equipped == SNIPER else maxf(0.1, raw_degrees)
	_shot_recovery_bonus[_equipped] = (degrees - raw_degrees) * 0.25
	var pellet_scale := degrees / 3.0 if _equipped == SHOTGUN else 1.0
	var spread := deg_to_rad(degrees) * float(_burst.get(_equipped, 0.0))
	_volley_shots[_equipped] = _next_shot_number()
	if spread > 0.0:
		direction = direction.rotated(_spread_rng.randf_range(-spread, spread))
	_burst[_equipped] = minf(1.0, float(_burst.get(_equipped, 0.0)) + BURST_PER_SHOT)

	var damage: int = SHOT_DAMAGE[_equipped]
	match _equipped:
		PISTOL: damage = _pistol.damage
		REVOLVER: damage = _revolver.damage
		CARBINE: damage = _carbine.damage
		AK47: damage = _ak.damage
	damage = arsenal.hit_damage(_equipped, damage)
	if indoor_hit.is_valid():
		indoor_hit.call(origin, direction, damage, pellet_scale)
	else:
		_resolve_street_shot(origin, direction, damage, pellet_scale)
	muzzle.flash(2.0 if _equipped in [UZI, GATLING] else 1.0)
	if _equipped == SHOTGUN:
		shotgun_shot.play()
		shotgun_cycle.pitch_scale = PUMP_CYCLE / float(_shotgun.interval)
		shotgun_cycle.play()
	elif _equipped == REVOLVER:
		revolver_shot.play()
		if Arsenal.has_part(arsenal.revolver_fitted, Rev.Part.FLUTED):
			_cylinder_view.turn_flutes()
	elif _equipped in [CARBINE, SNIPER]:
		carbine_shot.pitch_scale = 0.72 if _equipped == SNIPER else 1.0
		carbine_shot.play()
	elif _equipped in [AK47, GATLING]:
		ak47_shot.play()
	elif _equipped == UZI:
		uzi_shot.play()
	else:
		shot_sound.volume_db = _pistol_sound_db + linear_to_db(float(_pistol.noise))
		shot_sound.play()
	if _recoil:
		_recoil.kill()
	_recoil = sidearm.create_tween()
	var kick := 3.0 if _equipped == UZI else RECOIL_PX
	if _equipped in [SHOTGUN, SNIPER]:
		kick = 9.0
	_recoil.tween_property(self, "_pullback", kick, 0.022)
	_recoil.tween_property(self, "_pullback", 0.0, 0.105).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _targetable_drivers() -> Array[VehicleChassis]:
	if traffic:
		return traffic.vehicles_with_targetable_drivers()
	return []


func _street_contact(active: Array[NpcCombat], riders: Array[VehicleChassis], start: Vector2,
		origin: Vector2, ray: Vector2) -> GunContact.Contact:
	var length := firearm_range(_equipped, origin, ray) + start.distance_to(origin)
	return GunContact.shot_contact(player, active, start, ray, length, riders, _equipped == SNIPER)


func _resolve_street_shot(origin: Vector2, direction: Vector2, damage: int, pellet_scale: float) -> void:
	var active := GunContact.residents(player)
	gunshot_fired.emit(player.global_position)
	var riders := _targetable_drivers()
	var rider_hits: Dictionary[VehicleChassis, int] = {}
	var hits: Dictionary[NpcCombat,int] = {}
	var vehicle_hits: Dictionary[GunContact.VehicleCondition, int] = {}
	var angles: Array = PELLET_ANGLES if _equipped == SHOTGUN else [0.0]
	for angle: float in angles:
		var ray := direction.rotated(angle * pellet_scale)
		var start := GunContact.shot_start(player.to_global(player.aim_center), origin, ray)
		var reach := start.distance_to(origin)
		var hit := _street_contact(active, riders, start, origin, ray)
		if hit.rider:
			rider_hits[hit.rider] = rider_hits.get(hit.rider, 0) + damage
		elif hit.npc:
			hits[hit.npc] = hits.get(hit.npc, 0) + damage
		for struck in hit.vehicles:
			vehicle_hits[struck] = vehicle_hits.get(struck, 0) + damage
		if hit.distance > reach:
			_add_streak(origin,ray,hit.distance-reach)
	for npc in active:
		if not hits.has(npc) and npc.rig.global_position.distance_to(player.global_position) <= gunshot_radius():
			npc.hear_shot(player)
	var killed := false
	for npc in hits:
		var before := npc.behavior
		npc.take_hit(player, hits[npc], true, _equipped)
		if npc.behavior != before:
			killed = killed or npc.behavior == NpcCombat.Behavior.DEAD
	var victims: Array[Node] = []
	victims.assign(hits.keys())
	for cycle in rider_hits:
		var victim := traffic.hit_rider(cycle, player, rider_hits[cycle], true)
		victims.append(victim)
		if victim is NpcCombat:
			killed = killed or victim.behavior == NpcCombat.Behavior.DEAD
	# Resolve seats before a destroyed chassis can eject its driver.
	for struck in vehicle_hits:
		struck.take_gunfire(vehicle_hits[struck], true)
	var offense := "非法开枪" if victims.is_empty() else "持枪伤人"
	_report_attack(victims, 2 if killed else 1, "枪杀他人" if killed else offense)
	if killed:
		aim_cursor.show_hit_result(true)


func gunshot_radius() -> float:
	return NpcCombat.SHOT_RADIUS * (float(_pistol.noise) if _equipped == PISTOL else 1.0)


func firearm_range(weapon: Texture2D, origin: Vector2, direction: Vector2, space: CanvasItem = null) -> float:
	if weapon == PISTOL:
		return _pistol.reach
	if weapon == SNIPER:
		return SNIPER_RANGE
	return _streak_length(origin, direction, space)


func _streak_length(origin: Vector2, direction: Vector2, space: CanvasItem = null) -> float:
	# Leave the view even when the cursor is close or the muzzle starts offscreen.
	var canvas := space.get_canvas_transform() if space else get_canvas_transform()
	var view := get_viewport_rect()
	var far_corner_offset := (canvas * origin - view.get_center()).abs() + view.size * 0.5
	return far_corner_offset.length() / canvas.basis_xform(direction).length() + 1.0


func _add_streak(origin: Vector2, direction: Vector2, length: float) -> void:
	var streak := ShotStreak.new()
	streak.length_px = length
	shot_effects.add_child(streak)
	streak.global_transform = Transform2D(direction.angle(), origin)


func _new_charge(kind: Texture2D, at: Vector2) -> Charge:
	var charge := Charge.new()
	$Objects.add_child(charge)
	charge.arm(kind, player, at)
	charge.exploded.connect(_on_charge_exploded.bind(charge), CONNECT_ONE_SHOT)
	return charge


func _prime_grenade(target: Vector2) -> void:
	if _equipped != Arsenal.GRENADE or _grenade_aim_down:
		return
	_grenade_aim_down = true
	_grenade_target = target
	if not arsenal.use_explosive(Arsenal.GRENADE):
		return
	_held_charge = _new_charge(Arsenal.GRENADE, player.global_position)
	_throw_time = 0.0
	sidearm.texture = Arsenal.GRENADE
	aim_at(target)


func _put_away_grenade() -> void:
	if _held_charge and _held_charge.put_away(arsenal):
		_held_charge = null
		sidearm.hide()
		sidearm.texture = Arsenal.GRENADE
		player.rest_hand(CharacterRig.Hand.RIGHT)
		aim_cursor.set_fuse(-1.0)


func _release_grenade(target: Vector2, interrupted := false) -> void:
	_grenade_aim_down = false
	if interrupted:
		_throw_time = 0.0
	if _held_charge:
		if not interrupted:
			_throw_start = player.hands[CharacterRig.Hand.RIGHT].position
			_throw_direction = player.to_global(player.aim_center).direction_to(target)
			_throw_time = 0.19
		_held_charge.toss(target, interrupted)
		sidearm.hide()
		player.rest_hand(CharacterRig.Hand.RIGHT)
		_held_charge = null
		sidearm.texture = Arsenal.GRENADE
	aim_cursor.set_fuse(-1.0)


func _use_sticky() -> void:
	if _planted_charge:
		_planted_charge.detonate()
		return
	var at := player.global_position
	for truck: CashTransport in get_tree().get_nodes_in_group(&"cash_transports"):
		if not truck.rear_open and not truck.condition.wrecked and truck.rear_in_reach(at):
			if arsenal.use_explosive(Arsenal.STICKY):
				_planted_charge = _new_charge(Arsenal.STICKY, truck.get_node("RearDoor").global_position)
				_planted_charge.reparent(truck.get_node("RearDoor"))
				_update_ammo()
			return
	# Check the footprint, including a charge placed while standing against a wall.
	var shape := CircleShape2D.new()
	shape.radius = 3.0
	var query := PhysicsShapeQueryParameters2D.new()
	query.transform.origin = at
	query.shape = shape
	query.collision_mask = 1
	query.exclude = [player.get_rid()]
	if not player.get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty():
		return
	if arsenal.use_explosive(Arsenal.STICKY):
		_planted_charge = _new_charge(Arsenal.STICKY, at)
		_update_ammo()


func _blast_damage(at: Vector2, point: Vector2, data: Dictionary, owner_body: Node2D = null) -> int:
	var distance := at.distance_to(point)
	if distance >= float(data.radius):
		return 0
	if distance > 0.5:
		var cover := GunContact.obstacle(player, at, at.direction_to(point), distance)
		if not cover.is_empty() and cover.collider != owner_body:
			return 0
	return maxi(1, roundi(float(data.damage) * (1.0 - distance / float(data.radius))))


func _on_charge_exploded(at: Vector2, kind: Texture2D, charge: Charge) -> void:
	if charge == _held_charge:
		_held_charge = null
		sidearm.texture = Arsenal.GRENADE
		aim_cursor.set_fuse(-1.0)
	if charge == _planted_charge:
		_planted_charge = null
		_update_ammo()
	var data: Dictionary = Arsenal.EXPLOSIVE_DATA[kind]
	var victims: Array[Node] = [charge]
	var killed := false
	var robberies: Array[CashTransport] = []
	for npc in GunContact.residents(player):
		var damage := _blast_damage(at, npc.rig.global_position, data)
		if damage > 0:
			npc.take_hit(player, damage, true)
			victims.append(npc)
			killed = killed or npc.behavior == NpcCombat.Behavior.DEAD
		elif npc.rig.global_position.distance_squared_to(at) <= NpcCombat.SHOT_RADIUS * NpcCombat.SHOT_RADIUS:
			npc.hear_shot(player, at)
	if traffic:
		for vehicle in traffic.vehicles_with_targetable_drivers():
			var damage := _blast_damage(at, vehicle.driver_aim_point(), data, vehicle)
			if damage > 0:
				var rider := traffic.hit_rider(vehicle, player, damage, true)
				victims.append(rider)
				killed = killed or (rider is NpcCombat and rider.behavior == NpcCombat.Behavior.DEAD)
	var player_damage := _blast_damage(at, player.global_position, data, car if _driving else null)
	if player_damage > 0:
		play_player_hit(player_damage)
	for truck: CashTransport in get_tree().get_nodes_in_group(&"cash_transports"):
		if truck.rear_open or not truck.stored_garage.is_empty():
			continue
		var door := truck.nearest_rear_point(at)
		if at.distance_squared_to(door) <= CashTransport.BREACH_RANGE ** 2 and _blast_damage(at, door, data, truck) > 0:
			truck.breach()
			if not truck.robbery_reported:
				robberies.append(truck)
	var shape := CircleShape2D.new()
	shape.radius = data.radius
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = shape
	query.transform.origin = at
	query.collision_mask = GunContact.VehicleCondition.SHOT_LAYER
	query.collide_with_bodies = false
	query.collide_with_areas = true
	for hit in player.get_world_2d().direct_space_state.intersect_shape(query):
		var condition := hit.collider as GunContact.VehicleCondition
		if condition:
			var vehicle := condition.get_parent() as Node2D
			var damage := _blast_damage(at, vehicle.global_position, data, vehicle)
			condition.take_damage(damage, true)
	gunshot_fired.emit(at)
	if robberies.is_empty():
		_report_attack(victims, 2 if killed else 1, "爆炸致人死亡" if killed else "引发爆炸")
	else:
		for truck in robberies:
			truck.report_robbery(victims)
