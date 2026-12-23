extends Node
## Opt in with ?benchmark=1 in the Web release. Reports are written to the browser console.
## Each lap uses the same addresses, clock and controls. Traffic and collisions stay live.
const LAP := ["day_walk", "night_drive", "night_return", "police", "shop"]
const DURATION := [5.0, 8.0, 8.0, 8.0, 5.0]
const STORE := Vector2(-244, 4753)
var game: Node2D
var starter: VehicleChassis
var pursued := false
var slowest_ms := 0.0
var slowest_at := {}
var stage := -1
var elapsed := 0.0
var total := 0.0
var previous := 0
var samples := PackedFloat64Array()
var peak_memory := 0
var entered_shop := false
var visited_shop := false
var cells := {}
var peak_trips := 0
var peak_shadows := 0
var peak_speed := 0.0
var transition_ms := 0.0
var skip_interval := false
var backgrounded := false
var visibility_callback: JavaScriptObject


func _ready() -> void:
	game = get_parent()
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 200
	if OS.has_feature("web"):
		var document := JavaScriptBridge.get_interface("document")
		visibility_callback = JavaScriptBridge.create_callback(_visibility_changed)
		document.addEventListener("visibilitychange", visibility_callback)
		backgrounded = document.hidden


func _visibility_changed(_args: Array) -> void:
	backgrounded = JavaScriptBridge.get_interface("document").hidden
	skip_interval = true


func _exit_tree() -> void:
	if visibility_callback:
		JavaScriptBridge.get_interface("document").removeEventListener("visibilitychange", visibility_callback)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED or what == NOTIFICATION_APPLICATION_PAUSED:
		skip_interval = true


func _process(_delta: float) -> void:
	if backgrounded:
		return
	var now := Time.get_ticks_usec()
	if previous == 0:
		previous = now
		starter = game.car
		if OS.has_feature("web"):
			JavaScriptBridge.eval("window.keyLentoFirstFrame()", true)
		_begin_stage()
		return
	var ms := (now - previous) * 0.001
	previous = now
	if skip_interval:
		skip_interval = false
		if OS.has_feature("web"):
			JavaScriptBridge.get_interface("window").keyLentoReportResume()
		return
	if samples.is_empty():
		transition_ms = ms
	samples.append(ms)
	elapsed += ms / 1000
	total += ms / 1000
	peak_memory = maxi(peak_memory, OS.get_static_memory_usage())
	var focus: CharacterBody2D = game.car if game._driving else game.player
	cells[Vector2i((focus.global_position / game.get_node("SceneryChunks").cell_size).floor())] = true
	peak_speed = maxf(peak_speed, focus.velocity.length())
	var wanted: Node = game.get_node("Wanted")
	pursued = pursued or wanted.phase == wanted.Phase.PURSUIT
	if ms > slowest_ms:
		slowest_ms = ms
		var chunks: Node = game.get_node("SceneryChunks")
		slowest_at = {"position": str(focus.global_position.round()), "regions": chunks.active.size(),
			"detail_requests": chunks.requests.size(), "trips": game.traffic.trips.size(),
			"shadows": game.get_node("TerrainLighting")._casting.size()}
	peak_trips = maxi(peak_trips, game.traffic.trips.size())
	peak_shadows = maxi(peak_shadows, game.get_node("TerrainLighting")._casting.size())
	if LAP[stage] == "shop" and not game._door_fade:
		if game._shop:
			visited_shop = true
			if elapsed >= 2.5:
				game._leave_shop()
		elif not entered_shop:
			var door: Node = game._store_door()
			if door:
				if not door.opened:
					door.toggle()
				elif door.progress >= 1.0:
					game._enter_shop(door)
					entered_shop = true
	if elapsed >= DURATION[stage] and not game._door_fade and not game._shop:
		_report()
		if stage == LAP.size() - 1 and total >= 600:
			set_process(false)
			if OS.has_feature("web"):
				JavaScriptBridge.get_interface("window").keyLentoFinishBenchmark()
			print("MOBILE_BENCHMARK complete")
		else:
			_begin_stage()


func _begin_stage() -> void:
	stage = (stage + 1) % LAP.size()
	for action in [&"move_left", &"move_right", &"sprint"]:
		Input.action_release(action)
	elapsed = 0.0
	samples.clear()
	cells.clear()
	peak_memory = 0
	peak_speed = 0
	slowest_ms = 0
	pursued = false
	peak_trips = 0
	peak_shadows = 0
	match LAP[stage]:
		"day_walk":
			game.get_node("StreetEvening").day_seconds = 0
			game.get_node("StreetEvening").apply_hour(12)
			game.player.global_position = Vector2(110, 4512)
			Input.action_press("move_right")
		"night_drive":
			game.get_node("StreetEvening").apply_hour(23)
			var sports_car := (load("res://vehicles/midengine_supercar/MidengineSupercar.tscn") as PackedScene).instantiate() as VehicleChassis
			sports_car.position = Vector2(186, 4503)
			sports_car.heading = 0
			game.get_node("Objects").add_child(sports_car)
			game._board_vehicle(sports_car, true)
			Input.action_press("move_right")
			Input.action_press("sprint")
		"night_return":
			Input.action_press("move_left")
			Input.action_press("sprint")
		"police":
			var wanted: Node = game.get_node("Wanted")
			wanted._accept_report(3, game.car.global_position)
			var view := get_viewport().canvas_transform.affine_inverse() * get_viewport().get_visible_rect()
			var unit = game.traffic.dispatch_cruiser(game.car.global_position, view)
			if unit:
				# Begin with a responding cruiser on the same road and in sight.
				unit.car.global_position = game.car.global_position - Vector2(125, 0)
				wanted._add_cruiser(unit, true)
			Input.action_press("move_right")
			Input.action_press("sprint")
		"shop":
			game.get_node("Wanted")._clear()
			var sports_car: Node = game.car
			if game._driving:
				game._leave_vehicle(STORE)
			else:
				game.player.global_position = STORE
			game.car = starter
			sports_car.queue_free()
			entered_shop = false
			visited_shop = false
	game.camera.reset_smoothing()
	game.camera.force_update_scroll()


func _report() -> void:
	samples.sort()
	var long_frames := 0
	var late_frames := 0
	for ms in samples:
		if ms > 20.0:
			late_frames += 1
		if ms > 50.0:
			long_frames += 1
	var n := samples.size()
	var report := {"stage": LAP[stage], "frames": n, "fps": snappedf(n / elapsed, 0.1),
		"physics_hz": Engine.physics_ticks_per_second, "over_20_ms": late_frames,
		"p95_ms": samples[ceili(n * 0.95) - 1], "p99_ms": samples[ceili(n * 0.99) - 1],
		"slowest_at": slowest_at, "transition_ms": transition_ms, "max_ms": samples[-1], "over_50_ms": long_frames, "cells": cells.size(),
		"peak_speed": roundi(peak_speed), "peak_trips": peak_trips, "peak_shadows": peak_shadows,
		"engine_bytes": peak_memory if peak_memory > 0 else null}
	if LAP[stage] == "police":
		report["pursuit"] = pursued
	if OS.has_feature("web"):
		# Linear WASM memory grows monotonically. This excludes graphics and browser memory.
		var browser := JavaScriptBridge.get_interface("window")
		report["wasm_bytes"] = browser.keyLentoWasmBytes()
		var canvas = browser.document.getElementById("canvas")
		report["canvas"] = [int(canvas.width), int(canvas.height)]
	if LAP[stage] == "shop":
		report["visited_shop"] = visited_shop
	var json := JSON.stringify(report)
	if OS.has_feature("web"):
		JavaScriptBridge.get_interface("window").keyLentoRecordStage(json)
	print("MOBILE_BENCHMARK ", json)
