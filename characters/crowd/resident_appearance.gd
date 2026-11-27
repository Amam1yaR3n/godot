@tool
class_name ResidentAppearance
extends Resource

const CATALOG := preload("res://characters/crowd/parts.json")
enum Swimwear { HALTER, STRIPED, ONE_PIECE, SHORTS }
const SWIM_DYES := [
	["#79483e", "#ce7861", "#e39b7c", "#a95d50", "#ffe1ae", "#c89e76"],
	["#345855", "#56867d", "#79a499", "#446c68", "#efe0bb", "#c0af90"],
	["#384660", "#536789", "#778da3", "#455773", "#ead4a6", "#b7a687"],
	["#704c39", "#c28652", "#daa06b", "#a06847", "#f0d4a4", "#c0a178"],
]
const FIELDS := ["body_shape", "shirt_style", "shirt_color", "accent_color", "hair_style", "hair_color", "skin_color"]

## Leave a part empty to draw it from the resident's seed.
@export var body_shape := "":
	set(value):
		body_shape = value
		emit_changed()
@export var shirt_style := "":
	set(value):
		shirt_style = value
		emit_changed()
@export var shirt_color := "":
	set(value):
		shirt_color = value
		emit_changed()
@export var accent_color := "":
	set(value):
		accent_color = value
		emit_changed()
@export var hair_style := "":
	set(value):
		hair_style = value
		emit_changed()
@export var hair_color := "":
	set(value):
		hair_color = value
		emit_changed()
@export var skin_color := "":
	set(value):
		skin_color = value
		emit_changed()
@export var face_shape := "":
	set(value):
		face_shape = value
		emit_changed()
@export_enum("随机", "小", "标准", "大") var head_size := 0:
	set(value):
		head_size = value
		emit_changed()


func _validate_property(property: Dictionary) -> void:
	var choices := PackedStringArray([""])
	if property.name == "face_shape":
		choices.append_array(PackedStringArray(CATALOG.data.faces))
	elif property.name in FIELDS:
		for part in CATALOG.data.parts:
			choices.append(part.id)
	else:
		return
	property.hint = PROPERTY_HINT_ENUM
	property.hint_string = ",".join(choices)


func resolve(appearance_seed: int, beach := false) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = appearance_seed
	var parts: Array = CATALOG.data.parts
	var result := {}
	for field: String in FIELDS:
		# Consume the same draw for locked fields so locking one does not reroll the others.
		var index := rng.randi_range(0, parts.size()-1)
		var locked: String = get(field)
		if not locked.is_empty():
			for i in parts.size():
				if parts[i].id == locked:
					index = i
					break
		result[field] = index
	var faces: Array = CATALOG.data.faces
	var face := rng.randi_range(0, faces.size()-1)
	result.face_shape = faces.find(face_shape) if face_shape in faces else face
	var sizes := [-1, 0, 0, 0, 1]
	var size_pick: int = sizes[rng.randi_range(0,sizes.size()-1)]
	result.head_size = size_pick if head_size == 0 else head_size-2
	if beach and shirt_style.is_empty() and rng.randf() < 0.55:
		result.swimwear = rng.randi_range(0, Swimwear.size()-1)
		if shirt_color.is_empty() and accent_color.is_empty():
			result.swim_dye = result.swimwear if rng.randf() < 0.65 else rng.randi_range(0, SWIM_DYES.size()-1)
	return result
