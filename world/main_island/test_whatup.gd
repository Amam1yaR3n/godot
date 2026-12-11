extends "res://world/main_island/test_estate.gd"

const WhatUp := preload("res://ui/phone/whatup.gd")


func check_contacts(visible_names: Array) -> void:
	var map := game.minimap
	var chart := map.places
	var tile := chart.icon_labels.find("接头地点")
	check(map.legend._counts[tile] == visible_names.size(), "Legend counts only discovered contacts")
	check(map.legend._personal_tiles.has(tile) == (not visible_names.is_empty()), "Contact legend appears after the first pin")
	for title: String in [WhatUp.PLACE, WhatUp.Ines.PLACE, WhatUp.Ines.ELIAS_PLACE]:
		var place := chart.locations[chart.place_names.find(title)]
		check(chart.hidden_contacts.has(place) != visible_names.has(title) and map.markers.overview_badges.has(place) == visible_names.has(title), "Map visibility for " + title)


func run() -> void:
	save_path = OS.get_temp_dir().path_join("whatup_%d.cfg" % OS.get_process_id())
	start()
	var chat := phone.apps.whatup
	check_contacts([])
	var door := game._lobby_door
	check(game._leaving_hospital and door and door.opened, "Hospital discharge starts at the opening lobby door")
	var bike := game.car
	check(game.vehicle_registry.owns(bike) and bike.is_in_group(&"pedal_cycles"), "Owned starter bicycle")
	for tick in 100:
		if not game._leaving_hospital:
			break
		await physics_frame
	check(not game._leaving_hospital and game.player.visible and game.player.global_position.is_equal_approx(game.get_node("City/PlayerStart").global_position), "Walk out to the hospital pavement")
	check(game.player.global_position.distance_to(bike.global_position) < 40 and door and not door.opened, "Bike beside the exit, door closes behind player")
	var badge := game.get_node("HUD/PhoneButton/Unread") as Polygon2D
	check(chat.status == WhatUp.Status.UNREAD and badge.is_visible_in_tree() and not game.get_node("HUD/GarageNotice").visible, "Incoming message shows just the phone badge")
	await capture("whatup_hospital_in_game.png")
	game._open_phone()
	await frames(28)
	tap(phone.apps._slot_center(phone.apps.HOME_APPS.find(phone.apps.WHATUP)))
	await frames(20)
	check(chat.visible and not chat.in_thread, "Launcher opens inbox")
	tap(WhatUp.ROW.get_center())
	check(chat.in_thread and chat.status == WhatUp.Status.READ and badge.visible, "Reading Mateo keeps the other invite unread")
	check(not game.minimap.waypoint().is_finite(), "Reading alone does not set destination")
	# Leave before the location arrives, then check delivery while back on the street.
	check(chat.target(WhatUp.CARD.get_center()) < 0, "Location is not actionable before it arrives")
	tap(Vector2(21, 38))
	tap(WhatUp.INES_ROW.get_center())
	check(chat.ines_thread and not badge.visible, "Reading both invites clears the badge")
	check_contacts([])
	tap(WhatUp.CARD.get_center())
	check(chat.ines_pinned and game.minimap.places.place_names[game.minimap.legend.destination] == WhatUp.Ines.PLACE, "Invite navigates to the record shop")
	check_contacts([WhatUp.Ines.PLACE])
	await capture("ines_invite_in_game.png", "--capture-ines")
	tap(Vector2(21, 38))
	phone._animate(true)
	await frames(105)
	check(badge.is_visible_in_tree() and chat.status == WhatUp.Status.UNREAD, "New arrival restores the street badge")
	game.free()
	start()
	chat = phone.apps.whatup
	check_contacts([WhatUp.Ines.PLACE])
	check(chat.status == WhatUp.Status.UNREAD and game.get_node("HUD/PhoneButton/Unread").visible and not game._leaving_hospital and game.vehicle_registry.registered_vehicles().size() == 1, "Reload preserves unread badge and a single bicycle")
	game._open_phone()
	await frames(40)
	tap(phone.apps._slot_center(phone.apps.HOME_APPS.find(phone.apps.WHATUP)))
	await frames(24)
	tap(WhatUp.ROW.get_center())
	await capture("whatup_thread_in_game.png")
	tap(WhatUp.CARD.get_center())
	var place := game.minimap.places.place_names.find(WhatUp.PLACE)
	var loc := game.minimap.places.locations[place]
	check(chat.pinned and game.minimap.legend.destination == place and game.minimap.waypoint() == Vector2(loc.x, loc.y), "Location card sets the functional contact entrance")
	tap(WhatUp.CARD.get_center())
	check(chat.pinned, "Tapping the pin again keeps the destination")
	check_contacts([WhatUp.PLACE, WhatUp.Ines.PLACE])
	tap(Vector2(21, 38))
	check(not chat.in_thread and chat.visible, "Chat back returns to inbox")
	phone._animate(true)
	await frames(35)
	check(not paused and game.minimap.destination_marker.visible, "Waypoint appears on street radar")
	bike = game.car
	game.touch.move_finger = 0
	for tick in 90:
		if bike.can_board(game.player.global_position):
			break
		game.touch.movement = game.player.global_position.direction_to(bike.to_global(bike.door_offset()))
		await physics_frame
	game.touch.move_finger = -1
	game.touch.movement = Vector2.ZERO
	game._touch_action(&"touch_vehicle")
	check(game._driving and game.car == bike, "Walk to the hospital bicycle and mount it")
	game.free()
	start()
	check(game.vehicle_registry.intro_message == WhatUp.Status.READ and not game.get_node("HUD/PhoneButton/Unread").visible, "Read state survives restart")
	game.free()
	var legacy := ConfigFile.new()
	check(legacy.load(save_path) == OK, "Load existing checkpoint")
	legacy.erase_section_key("contact", "ines_job")
	check(legacy.save(save_path) == OK, "Create checkpoint from before the record shop invite")
	start()
	check(phone.apps.whatup.ines_stage == WhatUp.Ines.Stage.INVITED_UNREAD and phone.apps.whatup.status == WhatUp.Status.READ, "Existing player receives only the new invite")
	game.free()
	# A completed legacy save gets the referral even if its free jewelry tip was already claimed.
	check(legacy.load(save_path) == OK, "Read completed-save fixture")
	legacy.set_value("contact", "ines_job", WhatUp.Ines.Stage.FREE_TIP_CLAIMED)
	legacy.erase_section_key("contact", "elias_referral_read")
	check(legacy.save(save_path) == OK, "Save legacy contact progression")
	start()
	chat = phone.apps.whatup
	check(chat.ines_unread() and game.get_node("HUD/PhoneButton/Unread").visible, "Qualifying legacy save has an unread referral")
	game._open_phone()
	await frames(40)
	tap(phone.apps._slot_center(phone.apps.HOME_APPS.find(phone.apps.WHATUP)))
	await frames(24)
	tap(WhatUp.INES_ROW.get_center())
	check(chat.page == 5 and not chat.ines_unread(), "Opening Ines reads the introduction")
	check_contacts([WhatUp.PLACE, WhatUp.Ines.PLACE])
	tap(WhatUp.CARD.get_center())
	check(chat.elias_pinned and game.minimap.waypoint() == Vector2(14995, -7085), "Referral pin points to the functional Rewind entrance")
	await capture("ines_elias_referral_in_game.png", "--capture-elias")
	tap(Vector2(25, 254))
	check(chat.page == 4 and chat._ines_pin_name() == WhatUp.Ines.PLACE, "Previous message keeps the jewelry reward and Side B pin")
	game.free()
	start()
	check_contacts([WhatUp.PLACE, WhatUp.Ines.PLACE, WhatUp.Ines.ELIAS_PLACE])
	check(not phone.apps.whatup.ines_unread() and game.vehicle_registry.elias_referral_read, "Read referral stays read across reload")
	game.minimap.toggle()
	var legend := game.minimap.legend
	legend.locate_index(game._elias_place)
	check(legend._stores.size() == 3 and legend.selected_place == game._elias_place, "All three unlocked contacts are selectable in the legend")
	game.minimap.toggle()
	game.free()
	check(legacy.load(save_path) == OK, "Load save for pre-discovery migration")
	legacy.erase_section_key("contact", "mapped_contacts")
	check(legacy.save(save_path) == OK, "Create checkpoint without location history")
	start()
	check_contacts([])
	game.free()
	var audio_deadline := Time.get_ticks_msec() + 400
	while Time.get_ticks_msec() < audio_deadline:
		await process_frame
	DirAccess.remove_absolute(save_path)
	print("WhatUp ", "FAILED" if failed else "verified")
	quit(int(failed))
