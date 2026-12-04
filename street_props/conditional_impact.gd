extends RefCounted

enum { WATER, MAST, DISPLAY, DROP, PIVOT, DOOR, BEND, ENCLOSURE, PERCH, NET, BORDER, SEEDLING, BRANCH }

# Minimum mass-adjusted closing speed in world pixels per second. Display states
# are mounted on the signal pole and receive its impact rather than their own.
const PROFILES := {
	"res://street_props/traffic/Hydrant.tscn": [WATER, 100],
	"res://street_props/beach/FootRinse.tscn": [WATER, 68],
	"res://street_props/park_furniture/DrinkingFountain.tscn": [WATER, 86],
	"res://street_props/traffic/MastArmSignal.tscn": [MAST, 152],
	"res://street_props/commercial/PedestrianSignal.tscn": [DISPLAY, 0],
	"res://street_props/commercial/WalkSignal.tscn": [DISPLAY, 0],
	"res://street_props/commercial/StopHandSignal.tscn": [DISPLAY, 0],
	"res://street_props/community_life/StreetPayphone.tscn": [DROP, 75],
	"res://street_props/commercial/ParkingPayStation.tscn": [DROP, 93],
	"res://street_props/commercial/CycleHireTerminal.tscn": [DROP, 105],
	"res://street_props/commercial/VehicleCharger.tscn": [DROP, 86],
	"res://street_props/commercial/ArrivalScreenFront.tscn": [DROP, 94],
	"res://street_props/commercial/ArrivalScreenSide.tscn": [DROP, 94],
	"res://street_props/community_life/ArcadePhotoBooth.tscn": [DROP, 103],
	"res://street_props/working_dock/TrailerWinch.tscn": [DROP, 81],
	"res://street_props/community_life/CatchScale.tscn": [DROP, 103],
	"res://street_props/community_life/DockDavit.tscn": [DROP, 124],
	"res://street_props/community_life/ViewingScope.tscn": [PIVOT, 90],
	"res://street_props/service/SafetyBollard.tscn": [PIVOT, 148],
	"res://street_props/commercial/ParcelLockers.tscn": [DOOR, 98],
	"res://street_props/neighborhood_utilities/TelecomCabinet.tscn": [DOOR, 102],
	"res://street_props/bus_stop_flag/LeanRail.tscn": [BEND, 110],
	"res://street_props/front_yard/BinEnclosure.tscn": [ENCLOSURE, 62],
	"res://street_props/tidal_details/PelicanPerch.tscn": [PERCH, 93],
	"res://street_props/community_life/ParkTableTennis.tscn": [NET, 60],
	"res://street_props/community_life/BocceLane.tscn": [BORDER, 34],
	"res://vegetation/red_mangrove/MangroveSeedling.tscn": [SEEDLING, 17],
	"res://vegetation/italian_cypress/ItalianCypress.tscn": [BRANCH, 90],
	"res://vegetation/sea_grape/SeaGrape.tscn": [BRANCH, 39],
	"res://vegetation/silk_tree/SilkTree.tscn": [BRANCH, 120],
}

const STATE := &"conditional_damage"
const HYDRANT_FLOW_MS := 7000
const TAP_FLOW_MS := 2700
const ART := "res://street_props/impact_poses/conditional/"
const BORROWED_ART := {"ArrivalScreenSide":"ArrivalScreenFront"}
const SHORE_ASSETS := ["PelicanPerch","TrailerWinch","MangroveSeedling","SeaGrape","SilkTree","ItalianCypress"]
const PANELS := [&"WestWall",&"EastWall",&"BackWall"]
static var patches := {}


# The same surveyed waterline used by the car includes gangways and dock decks.
# Reconstruct the closed outline once per map from its ordered physics chains.
static func on_vehicle_ground(prop: Node2D) -> bool:
	var scene := prop.get_tree().current_scene
	var shore := scene.get_node_or_null("City/Waterline") as StaticBody2D if scene else null
	if not shore:
		return true
	if not shore.has_meta(&"vehicle_shore_outline"):
		var coast := PackedVector2Array()
		for section in shore.get_children():
			if section is CollisionPolygon2D:
				coast = section.transform * section.polygon
				break
			if section is CollisionShape2D and section.shape is ConcavePolygonShape2D:
				var segments: PackedVector2Array = section.shape.segments
				for i in range(0,segments.size(),2):
					coast.append(section.transform * segments[i])
		shore.set_meta(&"vehicle_shore_outline",coast)
	var polygon: PackedVector2Array = shore.get_meta(&"vehicle_shore_outline")
	return polygon.is_empty() or Geometry2D.is_point_in_polygon(shore.to_local(prop.global_position),polygon)


static func hit(prop: Node2D, incoming: Vector2, speed: float, world_point: Vector2, shape: Node = null) -> bool:
	var profile: Array = PROFILES[prop.scene_file_path]
	var kind: int = profile[0]
	if kind == DISPLAY or speed < profile[1]:
		return false
	var name_ := prop.scene_file_path.get_file().get_basename()
	var local := prop.to_local(world_point)
	var side := -1 if local.x < 0 else 1
	var index := 0
	var damage: Dictionary = prop.get_meta(STATE,{})
	match kind:
		BRANCH, BEND:
			index = int(local.x>=0)
			if kind == BEND and not damage.is_empty():
				return false
		DOOR:
			if name_=="ParcelLockers":
				# Bottom doors and the reader have different physical widths.
				for seam: float in [-17,-5,7,20]:
					if local.x>seam:
						index += 1
		ENCLOSURE:
			index = PANELS.find(shape.name) if shape else -1
			if index<0:
				return false
		NET:
			if absf(local.x)>7:
				return false
		BORDER:
			if absf(local.y)>15 and absf(local.y)<25 and absf(local.x)<=98:
				index = clampi(floori((local.x+100)/50),0,3) + (4 if local.y>0 else 0)
			elif absf(local.x)>=96 and absf(local.x)<=102 and absf(local.y)<=20:
				index = 8 if local.x<0 else 9
			else:
				return false
		SEEDLING:
			if local.length_squared()>49:
				return false
	if damage.has(index) or (name_ in SHORE_ASSETS and not on_vehicle_ground(prop)):
		return false
	var direction := prop.to_local(prop.global_position+incoming).normalized()
	var state := {"travel":direction*clampf(speed*.08,4.0,23.0),"side":side}
	if kind==WATER:
		state["water_until"] = Time.get_ticks_msec()+(HYDRANT_FLOW_MS if name_=="Hydrant" else TAP_FLOW_MS)
	if kind==MAST:
		for child in prop.get_children():
			if child is Node2D and "walk" in child:
				state["walk"] = child.walk
	apply(prop,index,state,true)
	return true


static func _sprite(prop: Node2D) -> Sprite2D:
	return prop.get_node("Tree" if prop.has_node("Tree") else "Art") as Sprite2D


static func _patch(asset: String, view: int, index: int, size: Vector2i) -> Dictionary:
	var key := "%s_%d_%d"%[asset,view,index]
	if not patches.has(key):
		var texture: Texture2D = load(ART+asset+".png")
		var im := texture.get_image()
		var rect := Rect2i(Vector2i(view,index*3)*size,size)
		var mask := im.get_region(rect)
		rect.position.y += size.y
		var replacement := im.get_region(rect)
		rect.position.y += size.y
		var loose := im.get_region(rect)
		var bounds := loose.get_used_rect()
		patches[key] = {"mask":mask,"replace":replacement,"rect":mask.get_used_rect(),
				"bits":ImageTexture.create_from_image(loose.get_region(bounds)) if bounds.has_area() else null,
				"center":Vector2(bounds.position)+Vector2(bounds.size)*.5}
	return patches[key]


static func _body(prop: Node2D, art: Sprite2D, size: Vector2i) -> Sprite2D:
	var body := prop.get_node_or_null("DamagedBody") as Sprite2D
	if body:
		return body
	var cells := Rect2i(art.frame_coords*size,size)
	var pixels := art.texture.get_image().get_region(cells)
	var overhead := prop.get_node_or_null("Overhead") as Sprite2D
	if overhead:
		pixels.blend_rect(overhead.texture.get_image(),cells,Vector2i.ZERO)
		overhead.hide()
	body = Sprite2D.new()
	body.name = "DamagedBody"
	body.centered = false
	body.position = art.position + art.get_rect().position
	body.set_meta(&"pixels",pixels)
	prop.add_child(body)
	art.hide()
	return body


static func apply(prop: Node2D, index: int, state: Dictionary, animate: bool) -> void:
	var damage: Dictionary = prop.get_meta(STATE,{})
	if damage.has(index):
		return
	damage[index] = state
	prop.set_meta(STATE,damage)
	var name_ := prop.scene_file_path.get_file().get_basename()
	var kind: int = PROFILES[prop.scene_file_path][0]
	if kind==DISPLAY and prop.has_method("disable_display"):
		prop.disable_display(state.get("walk",prop.walk))
		# Only the selected housing falls. The other scene is its alternate artwork.
		var face: Node2D = prop.get_node("Walk" if prop.walk else "Stop")
		apply(face,0,state,animate)
		return
	var art := _sprite(prop)
	var size := Vector2i(art.texture.get_size())/Vector2i(art.hframes,art.vframes)
	var patch := _patch(BORROWED_ART.get(name_,name_),art.frame,index,size)
	var body := _body(prop,art,size)
	var pixels: Image = body.get_meta(&"pixels")
	pixels.blit_rect_mask(patch.replace,patch.mask,patch.rect,patch.rect.position)
	body.texture = ImageTexture.create_from_image(pixels)
	if patch.bits:
		_move_fitting(prop,body.position+Vector2(patch.center),patch.bits,kind,name_,index,state,animate)
	if kind==DISPLAY:
		# Retain the brackets and crossing button on the deformed shaft.
		var origin := body.position
		var pivot := Vector2(0,-6)
		var angle := _mast_angle(state)
		var bend := func(t: float):
			body.rotation = angle*smoothstep(0,1,t)
			body.position = (pivot+(origin-pivot).rotated(body.rotation)).round()
		if animate:
			prop.create_tween().tween_method(bend,0.0,1.0,.48)
		else:
			bend.call(1)
	if kind==MAST:
		for attachment in prop.get_children():
			if PROFILES.get(attachment.scene_file_path,[-1])[0]==DISPLAY:
				apply(attachment,0,state,animate)
	if kind==WATER:
		if int(state.water_until)>Time.get_ticks_msec():
			var jet := WaterJet.new()
			jet.name = "WaterJet"
			jet.hydrant = name_=="Hydrant"
			jet.until_ms = state.water_until
			jet.direction = Vector2(state.travel).normalized()
			jet.position.y = {"Hydrant":-7,"FootRinse":-6,"DrinkingFountain":-10}[name_]
			prop.add_child(jet)
	if kind==ENCLOSURE:
		prop.get_node(NodePath(PANELS[index])).disabled = true
	if kind==PERCH:
		var bird := prop.get_node("Pelican") as Sprite2D
		if animate:
			var flight := prop.create_tween()
			flight.tween_property(bird,"position",bird.position+Vector2(-48,-42),.43)
			flight.tween_callback(bird.hide)
			flight.tween_callback(bird.set_process.bind(false))
		else:
			bird.hide()
			bird.set_process(false)
	if prop.has_node("Lamp"):
		var lamp := prop.get_node("Lamp")
		lamp.set_strength(0.0)
		lamp.emission = null
		if lamp.is_in_group(&"street_beacons"):
			lamp.remove_from_group(&"street_beacons")
	if kind in [WATER,MAST,SEEDLING] and prop.has_node("SunShadow"):
		prop.get_node("SunShadow").hide()
	if kind==BEND and animate:
		var recoil := prop.create_tween()
		recoil.tween_property(body,"position",body.position+Vector2(state.travel).normalized()*1.5,.06)
		recoil.tween_property(body,"position",body.position,.13)
	if kind in [WATER,DROP,DISPLAY] or name_=="ViewingScope" or (name_=="ParcelLockers" and index==2):
		prop.add_to_group(&"out_of_service")


static func _mast_angle(state: Dictionary) -> float:
	var travel: Vector2 = state.travel
	return .20*(signf(travel.x) if absf(travel.x)>.1 else float(state.side))


static func _move_fitting(prop: Node2D, center: Vector2, texture: Texture2D, kind: int,
		name_: String, index: int, state: Dictionary, animate: bool) -> void:
	var piece := Sprite2D.new()
	piece.name = "DamagedPart%d"%index
	piece.texture = texture
	prop.add_child(piece)
	var travel: Vector2 = state.travel
	var sign_ := -1.0 if travel.x<-.1 else (1.0 if travel.x>.1 else float(state.side))
	var pivot := center
	var angle := sign_*.98
	var end := Vector2(center.x,1)+travel
	var anchored := kind in [PIVOT,MAST,DOOR,SEEDLING]
	var door := kind==DOOR
	if kind==MAST:
		pivot = Vector2(0,-6)
		angle = _mast_angle(state)
		piece.z_index = 1
	elif kind==PIVOT:
		pivot = Vector2(5,-28) if name_=="ViewingScope" else Vector2(0,-8)
		angle = sign_*(.58 if name_=="ViewingScope" else .30)
	elif door:
		pivot = center-Vector2(texture.get_width()*.5,0)
		angle = .18
	elif kind==SEEDLING:
		pivot = Vector2(0,-3)
		angle = sign_*1.38
	elif kind==WATER:
		# The cap or basin glances off the fixed stem as it rolls clear.
		end.x += sign_*maxf(0,20-absf(travel.x))
		end.y = 2+travel.y*.32
		angle = sign_*1.8
	elif kind==BRANCH:
		end = Vector2(center.x*.75,2)+travel*.65
		angle = sign_*(.80+index*.28)
	elif kind==BORDER:
		end = center+travel*.52
		angle = sign_*.27
	elif kind==NET:
		end = Vector2(4*sign_,-19)
		angle = sign_*1.46
	elif kind==DISPLAY:
		angle = sign_*1.23
	elif name_=="CatchScale" or name_=="DockDavit":
		end = Vector2(center.x,0)+travel*.40
	elif name_=="VehicleCharger":
		angle = sign_*.72
	if anchored:
		end = pivot
		piece.offset = center-pivot
	var shadow: Polygon2D
	if not anchored and kind not in [NET,BORDER]:
		shadow = Polygon2D.new()
		var extent := texture.get_size()
		var width := maxf(2,(absf(cos(angle))*extent.x+absf(sin(angle))*extent.y)*.42)
		var depth := clampf(width*.24,1,3.5)
		var contact := PackedVector2Array()
		for i in 8:
			contact.append((Vector2.from_angle(i*TAU/8)*Vector2(width,depth)).round())
		shadow.polygon = contact
		shadow.color = Color("#554f453c")
		shadow.z_as_relative = false
		shadow.z_index = 1
		shadow.position = (end + Vector2(1,(absf(sin(angle))*extent.x+absf(cos(angle))*extent.y)*.38)).round()
		prop.add_child(shadow)
	var pose := func(t: float):
		var slide := 1.0-pow(1.0-t,2)
		var drop := t*t
		var at := pivot.lerp(end,slide)
		if not anchored:
			at.y = lerpf(pivot.y,end.y,drop)-sin(t*PI)*3
		piece.position = at.round()
		piece.rotation = angle*smoothstep(0,1,t)
		if shadow:
			shadow.modulate.a = smoothstep(.50,.96,t)
		if door:
			piece.scale.x = lerpf(1.0,.42,slide)
		if t>=.9 and not anchored and kind!=NET:
			piece.z_as_relative = false
			piece.z_index = 2
	pose.call(0)
	if animate:
		prop.create_tween().tween_method(pose,0.0,1.0,.48)
	else:
		pose.call(1)


class WaterJet extends Node2D:
	var hydrant := false
	var until_ms: int
	var duration := 2.7
	var age := 0.0
	var direction: Vector2

	func _process(_delta: float) -> void:
		duration = (until_ms-Time.get_ticks_msec())*.001
		age = (HYDRANT_FLOW_MS if hydrant else TAP_FLOW_MS)*.001-duration
		if duration<=0:
			queue_free()
		else:
			queue_redraw()

	func _draw() -> void:
		if hydrant:
			_draw_hydrant()
			return
		var pressure := minf(duration/.48,1.0)
		var side := direction.x if absf(direction.x)>.3 else .55
		for stream in 3:
			var reach := Vector2(side*(11+stream*3),4+direction.y*6)
			var last := Vector2.ZERO
			for i in range(1,14):
				var t := float(i)/13
				var p := reach*t*pressure
				p.y -= (15+stream*2.3)*4*t*(1-t)*pressure
				p.y += 9*t
				p = p.round()
				if t<.65 or posmod(i+int(age*15)+stream,4)!=0:
					draw_line(last,p,[Color("#9fbfbe"),Color("#c0d8cd"),Color("#80abae")][stream],1)
				last = p
			var splash := last+Vector2(sin(age*18+stream)*4,-absf(cos(age*20+stream))*3)
			draw_rect(Rect2(splash.round(),Vector2(2,1)),Color("#b5cfc6"))

	# A broken main pushes a thick jet upward. It separates into drops near
	# the crest, then hits the pavement in a widening fan.
	func _draw_hydrant() -> void:
		var pressure := smoothstep(0,1.35,duration)*lerpf(.38,1.0,smoothstep(0,.16,age))
		var wind := direction.x*9+5
		var crest := (63+2*sin(age*7))*pressure
		var beat := floori(age*18)
		var column := maxi(1,roundi(crest*.90))
		for y in column:
			var u := float(y)/column
			var x := roundi(wind*u*u*.25+sin(age*10+u*9)*u*1.6)
			var radius := maxi(1,roundi((2.6-u*.8)*pressure))
			draw_rect(Rect2(x-radius,-y,radius*2+1,1),Color("#89b6bb"))
			if posmod(y-beat,9)<6:
				draw_rect(Rect2(x-radius+1,-y,radius,1),Color("#c6e3dc"))
		for i in 7:
			var spread := float(i-3)
			var reach := Vector2(wind+spread*6.8,8+(i%3)*2+direction.y*3)
			var last := Vector2.ZERO
			for j in range(1,26):
				var t := float(j)/25
				var point := Vector2(reach.x*t*t*pressure+wind*t*.35*pressure,reach.y*t)
				point.y -= 4*t*(1-t)*crest*(1.0-absf(spread)*.07)
				point.x += sin(t*7+age*11+i)*t*1.5*pressure
				point = point.round()
				var continuous := t<.47 or (i==3 and t<.62)
				if continuous or posmod(j+beat+i*3,5)<2:
					var tone: Color = [Color("#77a7ad"),Color("#a5c9c9"),Color("#d4e7dc")][i%3]
					draw_line(last,point,tone,2 if t<.52 else 1)
				last = point
			var spray := last+Vector2(sin(age*13+i*2.4)*(4+i%3),-absf(cos(age*16+i))*3)*pressure
			draw_rect(Rect2(spray.round(),Vector2(2,1)),Color("#a7c8c5"))
			var ripple := 1+posmod(beat+i*2,6)
			draw_line(last+Vector2(-ripple,1),last+Vector2(-ripple+2,1),Color("#99bcb8"))
			draw_line(last+Vector2(ripple,0),last+Vector2(ripple+1,0),Color("#c3d9cd"))
		# Moving highlights run up the pressurized core. Keep the edges broken
		# into native-pixel clusters instead of an even translucent column.
		for band in 9:
			var u := fposmod(age*1.75+band/9.0,1.0)
			var p := Vector2(wind*.23*u, -u*crest*.88)
			p.x += sin(u*9+age*8)*(1.4+u)*pressure
			draw_rect(Rect2(p.round()-Vector2(1,0),Vector2(2,2 if band%3==0 else 1)),Color("#d2e7df"))
		for i in 10:
			var cycle := fposmod(age*(1.1+(i%3)*.17)+i*.37,1.0)
			var drift := Vector2((i-4.5)*1.9+wind*.45,-crest+absf(i-4.5)*1.9)
			drift.x += (i-4.5)*cycle*1.8
			drift.y += cycle*cycle*28-5*sin(cycle*PI)
			draw_rect(Rect2(Vector2(drift.x*pressure,drift.y).round(),Vector2(1,1+i%2)),Color("#bddad1"))
