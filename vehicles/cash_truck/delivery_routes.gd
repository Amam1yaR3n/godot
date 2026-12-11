extends RefCounted
## Routes use world coordinates outside and native room coordinates after the threshold.
const LANES := preload("res://world/main_island/traffic_lanes.json")
const CITY := Vector2(-1836,4704)
const BAY := Vector2(-1869,3808)
const BLUFF := Vector2(439,-1079)
const MEADOW := Vector2(-10010,11300)
const HIGHWAY := Vector2(8871,-6922)
const DOORS := [CITY, BAY, BLUFF, MEADOW, HIGHWAY]

const CURBS := {CITY: Vector2(-1806,4825), BAY: Vector2(-1867,3932),
	BLUFF: Vector2(439,-975), MEADOW: Vector2(-10010,11409), HIGHWAY: Vector2(8611,-6868)}

const HALLS := {
	CITY: [Vector2(432,502),Vector2(432,313),Vector2(990,313),Vector2(990,254),Vector2(900,254),Vector2(900,192)],
	BAY: [Vector2(304,342),Vector2(304,205),Vector2(374,168),Vector2(576,168)],
	BLUFF: [Vector2(208,283),Vector2(208,122),Vector2(64,122)],
	MEADOW: [Vector2(240,283),Vector2(286,167),Vector2(322,154),Vector2(416,154)],
	HIGHWAY: [Vector2(272,251),Vector2(239,177),Vector2(204,122),Vector2(96,122)],
}
const VAULTS := {CITY: Rect2(288,0,320,160), BAY: Rect2(512,0,128,128),
	BLUFF: Rect2(0,0,128,96), MEADOW: Rect2(352,0,128,128), HIGHWAY: Rect2(0,0,160,96)}
const DOOR_X := {CITY:448, BAY:576, BLUFF:64, MEADOW:416, HIGHWAY:96}

static func _lane(path: PackedVector2Array, index: int) -> void:
	for xy: Array in LANES.data[index][0]:
		path.append(Vector2(xy[0], xy[1]))

static func inbound(door: Vector2) -> PackedVector2Array:
	var path := PackedVector2Array()
	match door:
		CITY:
			path.append_array([Vector2(-889,1540), Vector2(-889,4785), Vector2(-940,4844), Vector2(-1110,4837), Vector2(-1690,4837)])
		BAY:
			for index in [38,36,34,32]:
				_lane(path,index)
			path.append_array([Vector2(-925,3942),Vector2(-1750,3942)])
		BLUFF:
			_lane(path,188)
			for xy: Array in LANES.data[190][0]:
				if xy[0] > 300:
					break
				path.append(Vector2(xy[0],xy[1]))
		MEADOW:
			path.append_array([Vector2(-13720,11408)])
		HIGHWAY:
			path.append_array([Vector2(8601,-3000), Vector2(8601,-6746)])
	path.append(CURBS[door])
	return path

static func outbound(door: Vector2) -> PackedVector2Array:
	match door:
		CITY:
			return PackedVector2Array([Vector2(-2350,4837),Vector2(-2404,4888),Vector2(-2404,5165),
				Vector2(-2335,5228),Vector2(-955,5228),Vector2(-940,5300),Vector2(-940,6500)])
		BAY:
			return PackedVector2Array([Vector2(-2030,3942),Vector2(-2890,3942),Vector2(-2967,3994),Vector2(-2967,5260)])
		HIGHWAY:
			return PackedVector2Array([Vector2(8601,-7000),Vector2(8601,-7430),Vector2(8601,-7790)])
	var path := PackedVector2Array()
	var index := 190 if door == BLUFF else 163
	for xy: Array in LANES.data[index][0]:
		if xy[0] > door.x:
			path.append(Vector2(xy[0],xy[1]))
	if door == BLUFF:
		_lane(path,38)
	return path

static func street(door: Vector2) -> PackedVector2Array:
	match door:
		CITY:
			return PackedVector2Array([Vector2(-1809,4792), Vector2(-1809,4750), Vector2(door.x,4732), door+Vector2.DOWN*8])
		HIGHWAY:
			return PackedVector2Array([Vector2(8660,-6850),Vector2(door.x,-6850),door+Vector2.DOWN*8])
		MEADOW:
			return PackedVector2Array([Vector2(door.x,11392),door+Vector2.DOWN*8])
		_:
			return PackedVector2Array([Vector2(door.x,door.y+45),door+Vector2.DOWN*8])
