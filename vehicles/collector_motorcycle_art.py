"""Shared wheel, rider and atlas construction for the island's collectible motorcycles."""

from pathlib import Path
import sys

from vehicle_art import Model, motorcycle_wheel, road_vehicle
from draw_beach import tube
from driver_art import bake_rider
from draw_rider_covers import bake as bake_resident_cover

CARBON = ("#34323a", "#4b4850", "#625f63")
METAL = ("#68686a", "#a3a29c", "#d9d4c5")
GOLD = ("#967046", "#c69a59", "#e9c97e")
LEATHER = ("#363239", "#48414a", "#65585d")
GLASS = ("#344047", "#54616b", "#83909a")


def shell(m, sections, material, ink, x_center=0):
    """Connect beveled transverse sections (fore/aft, half width, bottom, crown)."""
    m.part(ink)
    rings = []
    for y, w, bottom, crown in sections:
        h = crown - bottom
        profile = [
            (-0.64, 0),
            (-1, 0.23),
            (-0.94, 0.68),
            (-0.58, 0.94),
            (0, 1),
            (0.58, 0.94),
            (0.94, 0.68),
            (1, 0.23),
            (0.64, 0),
        ]
        rings.append([(x_center + u * w, y, bottom + v * h) for u, v in profile])
    for a, b in zip(rings, rings[1:]):
        m.solid(a, b, material)
    m.part()


def side_face(m, side, points, material):
    m.face([(side * x, y, z) for x, y, z in points], material)


def running_gear(phase, axles, radius, grip, fork_top, fork_finish=GOLD):
    m = Model()
    rear, front = axles
    for axle, width in [(rear, 5.4), (front, 3.9)]:
        motorcycle_wheel(m, axle, radius, width, phase)
    for side in (-1, 1):
        tube(m, (side * 2.9, rear, radius), (side * 3.4, -3, 11.2), 1.15, CARBON)
        tube(
            m,
            (side * 2.7, front, radius),
            (side * 3.2, fork_top, 22.5),
            0.93,
            fork_finish,
        )
        tube(
            m,
            (side * 2.7, front, radius),
            (side * 2.85, front - 1.45, radius + 5),
            0.7,
            METAL,
        )
        tube(
            m,
            (side * 2.4, fork_top, 22.5),
            (side * (grip[0] - 2), grip[1] + 0.6, grip[2]),
            0.62,
            METAL,
        )
        tube(
            m,
            (side * (grip[0] - 2), grip[1] + 0.6, grip[2]),
            (side * grip[0], *grip[1:]),
            0.8,
            CARBON,
        )
        m.cylinder((side * 3.4 - 0.45, 0, 11), 4, 4, 0.9, "x", METAL, 12)
    return m


def finish(
    directory,
    scene,
    make_model,
    *,
    axles,
    radius,
    seat,
    grip,
    lean,
    lamp,
    width,
    limits,
    speed,
    accel,
    braking,
    turn,
    inks,
):
    model = make_model(0)
    road_vehicle(
        directory,
        scene,
        model,
        (0, axles, radius, 4.1),
        half_width=width,
        rear=limits[0],
        front=limits[1],
        lamp=lamp,
        door_y=seat[1],
        speed=speed,
        acceleration=accel,
        brake=braking,
        turn=turn,
        inks=inks,
        density=2,
        frame_size=(80, 120),
        pose_model=make_model,
        compact_rolling=True,
        enclosed=False,
        single_lamp=lamp[0] == 0,
        authored_contacts=True,
        driver_scene="Rider.tscn",
    )
    bake_rider(
        directory,
        model,
        inks,
        seat=seat,
        grip=grip,
        poses=[(lean, 0)],
        above_anchor=110,
    )
    bake_resident_cover(directory, model, seat, grip, "rider.png", "art/rolling.png")
    base = "res://vehicles/" + directory.name + "/"
    rider = directory / "Rider.tscn"
    rider.write_text(f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://vehicles/VisibleDriver.tscn" id="rig"]
[ext_resource type="Texture2D" path="{base}rider.png" id="body"]
[ext_resource type="Texture2D" path="{base}foreground.png" id="cover"]
[ext_resource type="Texture2D" path="{base}resident_foreground.png" id="resident_cover"]

[node name="Rider" instance=ExtResource("rig")]
resident_cover = ExtResource("resident_cover")
saddle = Vector3{seat}
seated_lean = {round(lean * 0.3, 2)}
body_texture = ExtResource("body")
grip_center = Vector3{grip}

[node name="Foreground" parent="." index="1"]
texture = ExtResource("cover")
hframes = 1
''')
    sys.path.insert(
        0, str(Path(__file__).resolve().parents[1] / "characters" / "armor")
    )
    from draw_rider_maps import bake as bake_armor

    bake_armor(rider, directory / "rider.png", 1)
