extends RefCounted

const SPEED := {
	"res://street_props/beach/RopeFence.tscn": 64,
	"res://street_props/boundaries/QuayRopePanel.tscn": 64,
	"res://street_props/commercial/ShortFestoon.tscn": 55.2,
	"res://street_props/commercial/LongFestoon.tscn": 55.2,
}

const STATE := &"structural_damage"
const PORTS := ["EW","NS","NE","ES","SW","WN","E","S","W","N"]


static func _anchors(prop: StaticBody2D) -> PackedVector2Array:
	var points := PackedVector2Array()
	if prop.has_node("Lamp"):
		return PackedVector2Array([prop.get_node("Foot0").position,prop.get_node("Foot1").position])
	if "length_variant" in prop:
		var step: Vector2 = [Vector2(32,0),Vector2(-32,0),Vector2(0,19),Vector2(0,-19)][prop.facing]
		for i in 2+prop.length_variant:
			points.append(step*i)
	else:
		var step := Vector2(0,20) if prop.piece==1 else Vector2(32,0)
		for i in (prop.run_modules if prop.piece<=1 else 1):
			points.append(i*step)
	return points


static func _links(prop: StaticBody2D, anchors: PackedVector2Array) -> Array:
	var ends := []
	if "piece" in prop:
		var directions := {"W":Vector2(-16,0),"E":Vector2(16,0),"N":Vector2(0,-10),"S":Vector2(0,10)}
		for letter in PORTS[prop.piece]:
			var start: bool = letter in ["W","N"]
			if anchors.size()>1 and not (prop.connected_ends & (1 if start else 2)):
				continue
			var base := 0 if start else anchors.size()-1
			ends.append([base,anchors[base]+Vector2(directions[letter])*(.5 if prop.half_span else 1.0)])
	return ends


# The two halves of a quay rope can belong to separate streamed placements.
# A negative state key records a lowered join without removing its other post.
static func _release_join(prop: StaticBody2D, index: int, travel: Vector2, remember: Callable) -> void:
	var rig := prop.get_node("FallingPosts") as PostRig
	for end: Array in rig.ends:
		if end[0]!=index:
			continue
		var join := prop.to_global(end[1])
		for other in prop.get_parent().get_children():
			if other==prop or other.scene_file_path!=prop.scene_file_path:
				continue
			var anchors := _anchors(other)
			var links := _links(other,anchors)
			for j in links.size():
				var link: Array = links[j]
				if other.to_global(link[1]).distance_squared_to(join)>.1:
					continue
				var away: Vector2 = other.to_global(anchors[link[0]])-join
				if away.dot(prop.to_global(rig.anchors[index])-join)>=0:
					continue
				apply(other,-1-j,travel,true)
				remember.call(other,other.get_meta(STATE))


static func hit(prop: StaticBody2D, incoming: Vector2, speed: float, point: Vector2, remember: Callable) -> float:
	if speed < SPEED[prop.scene_file_path]:
		return -1.0
	var points := _anchors(prop)
	var local := prop.to_local(point)
	var nearest := 0
	for i in points.size():
		if points[i].distance_squared_to(local)<points[nearest].distance_squared_to(local):
			nearest = i
	if prop.get_meta(STATE,{}).has(nearest):
		return -1.0
	var travel := prop.to_local(prop.global_position+incoming).normalized()
	apply(prop,nearest,travel,true)
	if "piece" in prop:
		_release_join(prop,nearest,travel,remember)
	return minf(16,speed*.22)


static func apply(prop: StaticBody2D, index: int, travel: Vector2, animate: bool) -> void:
	var damage: Dictionary = prop.get_meta(STATE,{})
	damage[index] = travel
	prop.set_meta(STATE,damage)
	var rig := prop.get_node_or_null("FallingPosts") as PostRig
	if not rig:
		rig = PostRig.new()
		rig.name = "FallingPosts"
		rig.anchors = _anchors(prop)
		rig.lit_wire = prop.has_node("Lamp")
		rig.height = 68 if rig.lit_wire else (19 if "length_variant" in prop else (8 if prop.knee_high else 15))
		rig.beach_rope = "length_variant" in prop
		rig.ends = _links(prop,rig.anchors)
		if rig.lit_wire:
			rig.post_art = prop.get_node("Art").texture
			rig.post_origin = prop.get_node("Art").offset
		for child in prop.get_children():
			if child is CollisionShape2D or child is CollisionPolygon2D:
				child.disabled = true
				child.hide()
			elif child is PointLight2D:
				child.set_strength(0)
				child.emission = null
				if child.is_in_group(&"street_beacons"):
					child.remove_from_group(&"street_beacons")
				child.hide()
			elif child is CanvasItem:
				child.hide()
		prop.add_child(rig)
	rig.directions[index] = travel
	rig.progress[index] = 0.0 if animate else 1.0
	rig.contacts(prop,damage)
	if animate:
		prop.create_tween().tween_method(func(t: float):
			rig.progress[index] = t
			rig.queue_redraw(),0.0,1.0,.43)
	rig.queue_redraw()


class PostRig extends Node2D:
	var anchors: PackedVector2Array
	var ends := []
	var directions := {}
	var progress := {}
	var height: int
	var lit_wire := false
	var beach_rope := false
	var post_art: Texture2D
	var post_origin := Vector2.ZERO
	var feet: Array[CollisionShape2D] = []

	func contacts(prop: StaticBody2D, damage: Dictionary) -> void:
		for foot in feet:
			foot.disabled = true
			foot.queue_free()
		feet.clear()
		for i in anchors.size():
			if damage.has(i):
				continue
			contact(prop,anchors[i],anchors[i])
			if not lit_wire and i+1<anchors.size() and not damage.has(i+1):
				contact(prop,anchors[i],anchors[i+1])
		for j in ends.size():
			var end: Array = ends[j]
			if not damage.has(end[0]) and not damage.has(-1-j):
				contact(prop,anchors[end[0]],end[1])

	func contact(prop: StaticBody2D, a: Vector2, b: Vector2) -> void:
		var rect := RectangleShape2D.new()
		rect.size = (a-b).abs()+Vector2(5,4)
		var foot := CollisionShape2D.new()
		foot.shape = rect
		foot.position = (a+b)*.5
		prop.add_child(foot)
		feet.append(foot)

	func shaft(i: int, fraction: float) -> Vector2:
		var t: float = progress.get(i,0.0)
		var direction: Vector2 = directions.get(i,Vector2.ZERO)
		var lay := Vector2(direction.x if absf(direction.x)>.36 else .6,direction.y*.55).normalized()
		return height*fraction*(Vector2.UP*cos(t*PI*.5)+lay*sin(t*PI*.5))

	func tip(i: int, fraction: float) -> Vector2:
		return anchors[i]+shaft(i,fraction)

	func cable(a: Vector2, b: Vector2, ground_a: Vector2, ground_b: Vector2, bulbs: int) -> void:
		var n := maxi(1,ceili(a.distance_to(b)))
		var last := a.round()
		var sag := 10.0 if lit_wire and bulbs==7 else (6.0 if lit_wire else 3.0)
		for j in range(1,n+1):
			var t := float(j)/n
			var at := a.lerp(b,t)
			at.y = minf(ground_a.lerp(ground_b,t).y,at.y+4*t*(1-t)*sag)
			at = at.round()
			draw_line(last,at,Color("#4b5049") if lit_wire else Color("#82715b"),1)
			if not lit_wire:
				draw_line(last+Vector2.DOWN,at+Vector2.DOWN,Color("#c5ad88"),1)
			if bulbs>0 and floori((j-.5)*(bulbs+1)/n)!=floori((j+.5)*(bulbs+1)/n) and j<n:
				draw_line(at,at+Vector2(0,4),Color("#414541"))
				draw_circle(at+Vector2(0,5),2,Color("#777360"))
			last = at

	func _draw() -> void:
		var ink := Color("#505952") if lit_wire else Color("#6d6052")
		for i in anchors.size():
			var low := anchors[i]
			var high := tip(i,1.0)
			if lit_wire:
				draw_set_transform(low,Vector2.UP.angle_to(high-low),Vector2(1,low.distance_to(high)/height))
				var strip := Rect2(Vector2(anchors[i].x-4,post_origin.y)-post_origin,Vector2(8,post_art.get_height()))
				draw_texture_rect_region(post_art,Rect2(Vector2(-4,post_origin.y),strip.size),strip)
				draw_set_transform(Vector2.ZERO)
			else:
				draw_line(low,high,ink,5)
				draw_line(low-Vector2.RIGHT,high-Vector2.RIGHT,Color("#c4aa82"),2)
				draw_rect(Rect2(high.round()-Vector2(2,1),Vector2(4,2)),ink)
			if i+1<anchors.size():
				var fraction := .75 if beach_rope else .92
				cable(tip(i,fraction),tip(i+1,fraction),anchors[i],anchors[i+1],(7 if anchors[i].distance_to(anchors[i+1])>100 else 4) if lit_wire else 0)
				if not lit_wire and not beach_rope:
					cable(tip(i,.48),tip(i+1,.48),anchors[i],anchors[i+1],0)
		for j in ends.size():
			var end: Array = ends[j]
			for fraction in [.92,.48]:
				var mid: Vector2 = end[1]+(shaft(end[0],fraction)+shaft(-1-j,fraction))*.5
				mid.y = minf(end[1].y,mid.y+2)
				cable(tip(end[0],fraction),mid,anchors[end[0]],end[1],0)
