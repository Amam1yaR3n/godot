@tool
extends "res://characters/npc_weapon_rig.gd"

const Wardrobe := preload("res://characters/crowd/wardrobe.gd")
const Appearance := preload("res://characters/crowd/resident_appearance.gd")
const RigScene := preload("res://characters/CharacterRig.tscn")

@export var appearance: Appearance:
	set(value):
		if appearance and appearance.changed.is_connected(_change_look):
			appearance.changed.disconnect(_change_look)
		appearance = value
		if appearance:
			appearance.changed.connect(_change_look)
		_change_look()
@export var appearance_seed := 1:
	set(value):
		appearance_seed = value
		_change_look()
@export_tool_button("重新随机外观") var randomize_look := _randomize_look

var look: Dictionary
var _preview: CharacterRig


func _randomize_look() -> void:
	appearance_seed = randi()
	notify_property_list_changed()
	if Engine.is_editor_hint():
		Engine.get_singleton("EditorInterface").call("mark_scene_as_unsaved")


func _ready() -> void:
	if appearance == null:
		appearance = Appearance.new()
	if look.is_empty():
		look = appearance.resolve(appearance_seed)
	if Engine.is_editor_hint():
		# Unowned preview pixels stay out of the saved scene and its inherited rig.
		_preview = RigScene.instantiate()
		_preview.collision_layer = 0
		_preview.collision_mask = 0
		_preview.get_node("Feet").disabled = true
		_preview.get_node("SunShadow").hide()
		_preview.get_node("ContactShadow").hide()
		Wardrobe.apply(_preview, look)
		add_child(_preview, false, Node.INTERNAL_MODE_BACK)
	else:
		Wardrobe.apply(self, look)
	super()


func _change_look() -> void:
	if not is_node_ready() or not appearance:
		return
	look = appearance.resolve(appearance_seed)
	var rig := _preview if Engine.is_editor_hint() else self
	if rig:
		Wardrobe.apply(rig, look)
		rig.refresh_artwork()
