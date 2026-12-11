extends SceneTree
## Run with Godot --headless --path . --script res://art_tools/bake_cabin_glass.gd
const MODELS := ["res://vehicles/sheriff_cruiser/SheriffCruiser.tscn",
	"res://vehicles/armored_cruiser/ArmoredCruiser.tscn", "res://vehicles/cash_truck/CashTruck.tscn"]
const OUTPUT := "res://vehicles/sheriff_cruiser/cabin_glass.res"

func _initialize() -> void:
	var layouts := {}
	for path in MODELS:
		var car: Node = load(path).instantiate()
		var sprite := car.get_node("Sprite") as Sprite2D
		var cabin = sprite.get_node("DriverView")
		var size := Vector2i(sprite.get_rect().size)
		var source := Image.new()
		if source.load_png_from_buffer(FileAccess.get_file_as_bytes(sprite.texture.resource_path)) != OK:
			push_error("Cannot read cabin artwork: " + sprite.texture.resource_path)
			car.free()
			quit(1)
			return
		layouts[[sprite.texture.resource_path, size, cabin.seat_chin]] = cabin.scan_glass(source, size)
		car.free()
	if "--check" in OS.get_cmdline_user_args():
		quit(int(layouts != load(OUTPUT).get_meta(&"layouts")))
		return
	var resource := Resource.new()
	resource.set_meta(&"layouts", layouts)
	quit(int(ResourceSaver.save(resource, OUTPUT, ResourceSaver.FLAG_COMPRESS) != OK))
