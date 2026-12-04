extends RefCounted
## Temporary pose on the frozen world rig. Keep the existing gait, seated pose
## and equipment grips intact so an interrupted action can resume on close.

const SCREEN := preload("res://ui/phone/handheld_screen.png")
const BACK := preload("res://characters/items/everyday/mobile_phone_back.png")
const SIDE := preload("res://characters/items/everyday/mobile_phone_side.png")

var hand: Sprite2D
var grip: Marker2D
var phone := Sprite2D.new()
var stowed: Array[CanvasItem] = []
var original_position: Vector2
var original_grip: Transform2D
var originally_behind: bool
var pocket: Vector2
var raised: Vector2
var reading_behind: bool


func _init(rig: CharacterRig, facing: CharacterRig.Facing, riding: bool) -> void:
	var which := CharacterRig.Hand.LEFT if facing == CharacterRig.Facing.LEFT else CharacterRig.Hand.RIGHT
	hand = rig.hands[which]
	grip = rig.grip(which)
	original_position = hand.position
	original_grip = grip.transform
	originally_behind = hand.show_behind_parent
	for palm: CharacterRig.Hand in [CharacterRig.Hand.LEFT, CharacterRig.Hand.RIGHT]:
		for item in rig.grip(palm).get_children():
			if item is CanvasItem and item.visible:
				stowed.append(item)
				item.hide()

	var profile := facing in [CharacterRig.Facing.LEFT, CharacterRig.Facing.RIGHT]
	var sign_x := -1 if facing in [CharacterRig.Facing.FRONT, CharacterRig.Facing.LEFT] else 1
	reading_behind = facing == CharacterRig.Facing.BACK
	pocket = Vector2(sign_x * 19, -12)
	raised = Vector2(sign_x * (23 if profile or reading_behind else 14), -30)
	if riding:
		# Rider sheets use their own origin. Start from the actual handlebar grip.
		pocket = original_position + Vector2(-sign_x * 4, 6)
		raised = original_position + Vector2(sign_x * 4, -12)
	grip.rotation = 0
	phone.name = "HandheldPhone"
	phone.texture = SIDE if profile else (SCREEN if reading_behind else BACK)
	phone.flip_h = facing == CharacterRig.Facing.LEFT
	phone.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	phone.region_enabled = true
	grip.add_child(phone)
	phone.scale = Vector2.ONE * (2.0 / 3.0) / grip.global_scale.abs()
	set_lift(0.0)


func set_lift(progress: float) -> void:
	var lift := smoothstep(0.20, 1.0, progress)
	var reach := original_position.lerp(pocket, smoothstep(0.0, 0.23, progress))
	hand.position = reach.lerp(raised, lift).round()
	hand.show_behind_parent = reading_behind if progress > 0.2 else originally_behind
	var extent := phone.texture.get_size()
	var height := roundf(extent.y * smoothstep(0.20, 0.60, progress))
	phone.visible = height > 0
	phone.region_rect = Rect2(0, 0, extent.x, height)
	phone.offset.y = -height * 0.5 + 2.0
	phone.rotation = lerpf(0.30 * signf(pocket.x), 0.0, lift)


func finish() -> void:
	phone.free()
	hand.position = original_position
	hand.show_behind_parent = originally_behind
	grip.transform = original_grip
	for item in stowed:
		if is_instance_valid(item):
			item.show()
