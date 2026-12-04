"""Mount the shared, bottom-anchored prop in a generated Godot scene."""

RESOURCE = '[ext_resource type="PackedScene" path="res://buildings/shop_fittings/weapon_case/WeaponCase.tscn" id="weapon_case"]'


def place_weapon_case(scene, parent, x, y, frame=0, shelf=False):
    # Godot external dependencies precede both local shapes and the first node.
    end = scene.index("\n[", scene.rindex("[ext_resource "))
    resource = (
        RESOURCE.replace("/WeaponCase.tscn", "/ShelvedWeaponCase.tscn")
        if shelf
        else RESOURCE
    )
    node = (
        f'[node name="WeaponCase" parent="{parent}" instance=ExtResource("weapon_case")]\n'
        f"position = Vector2({x}, {y})\nframe = {frame}\n"
    )
    return (
        scene[:end].rstrip()
        + "\n\n"
        + resource
        + "\n"
        + scene[end:].rstrip()
        + "\n\n"
        + node
    )
