"""Place original-size stamps against surveyed map furniture and shop entrances."""

import base64
import json
import struct
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / "street_props/street_wear"
sys.path.insert(0, str(ART))
from draw_wear import atlas

ATLAS = "res://street_props/street_wear/wear.png"
BIN = "res://street_props/litter_bin/StreetLitterBin.tscn"
# Offsets are from the anchor to each item's ground contact, in facing-map pixels.
SETS = {
    "WalkupCoffeeFront": [
        [("cup_lid", -28, 45), ("flyer", 67, 35)],
        [("cup_flat", -11, 44), ("newspaper", -44, 45)],
    ],
    "GullBurgerFront": [
        [("fries", -67, 42), ("wrapper", -61, 46)],
        [("food_bag", 78, 40), ("cup_flat", -88, 32)],
    ],
    "CubanBakeryFront": [[("carton", 105, 38), ("broom", 103, 31), ("mat", 80, 48)]],
    "ProduceMarketBack": [
        [("sweep", -50, 29), ("tomato", -44, 31), ("crates", -93, 30)],
        [("leaf", -43, 27), ("peel", -75, 18), ("crates", -89, 32)],
    ],
    "SloopTavernFront": [[("two_cans", -64, 43), ("smoke", -47, 41)]],
    "AutoRepairFront": [
        [
            ("oil", -119, 48),
            ("wheels", -49, 56),
            ("tires", -139, 38),
            ("pan", -119, 46),
            ("can_flat", -117, 56),
        ]
    ],
    "DrivewayApron": [[("curb_scuff", 0, 4)], [], [], [("curb_chip", 11, 2)], [], [], [], []],
    "WalkupCoffeeBack": [[("carton", 45, 32), ("bottles", 63, 30), ("soggy_box", 78, 37)]],
    "WrackLine": [[("wrack", 7, 5)], [], [], [("bottle_flat", 10, 2)], [], [], []],
    "StreetTreeSoil": [[("tree_seam", 8, 8)], [], [], [], [], [], []],
    "HandTruck": [[("wheels", 10, 5)], [], [("soggy_box", -12, 5)], []],
    "CarportBungalowFront": [
        [("oil", 77, 66)],
        [],
        [("slab_crack", 91, 68)],
        [],
        [],
        [("pot_ring", 43, 49)],
        [],
    ],
    "RemovablePost": [[("curb_scuff", 11, 5)], [], [], []],
    "PedestrianGate": [[("worn_turf", 0, 8)]],
    "StreetLitterBin": [[("wet_paper", 10, 7)], [], [("can", 9, 3)], [], [("flyer", -8, 6)], [], []],
    "BusStopFlag": [[("newspaper", -16, 5), ("cup", 12, 11)]],
    "ShortBench": [[("cup", -9, 6)], [], [("cig_pack", 12, 8)]],
    "FootRinse": [
        [("wash", 0, 9), ("sand", 14, 18), ("feet", 26, 28), ("bottle_flat", 21, 7)],
        [("wash", 0, 7), ("feet", -15, 20)],
        [("wash", 2, 8), ("wet_bag", -18, 9)],
    ],
    "FishCleaningTable": [[("twine", 26, 5), ("drag", -22, 8), ("driftwood", -32, 11)]],
    "CrabPot": [[("kelp", -13, 6)], [], []],
    "BeachUmbrella": [[], [("bottle", 16, 8)], [], [], []],
    "RopeFence": [[], [], [("wrack", 9, 16)], [], []],
    "CommercialDumpster": [
        [("bags", 35, 6), ("wet_paper", 45, 11), ("wheels", -2, 14), ("box_open", -34, 1)],
        [("carton", -38, 3), ("split_sack", 35, 6), ("bottles", -38, -5)],
    ],
    "WheelieBin": [[("sack", 14, 4)], [], [], [("pot_ring", -21, 3)], [], [("carton", 19, 5)], [], []],
    "GardenHose": [[("pot_ring", 16, 6)], [], []],
    "OpenCafeTable": [[], [("wrapper", -5, 8)], [], [("lid", 9, 3)]],
    "NewspaperBox": [[("newspaper", 2, 9)], [], [("wet_paper", 11, 5)]],
}
NEW_BINS = {
    "WalkupCoffeeFront": (-58, 39),
    "GullBurgerFront": (-84, 37),
    "CubanBakeryFront": (-108, 39),
    "AutoRepairFront": (147, 57),
    "StreetBench": (32, 2),
    "BusStopFlag": (-25, 2),
}


# Surveyed public picnic routes and the Reed Lane takeout frontage.
PUBLIC_BIN_SITES = (
    ("LagoonPath", 9030, 454),
    ("SouthDuneDeck", 12041, -1444),
    ("NorthDuneBench", 14769, -7257),
    ("ReedLaneTakeout", -3066, 7621),
    ("CitrusNursery", -6834, 5471),
    ("HeadlandGrove", 7671, -9510),
    ("BayWoodland", 2406, 131),
    ("CanalCommon", -2900, 6452),
    ("OrchardGreen", 5012, -103),
    ("KeepersCommon", 6587, -7481),
    ("CapeHouseGardens", 7951, -2756),
    ("InletGardens", -526, -156),
    ("LagoonCourts", 8790, -629),
    ("BluffCommon", 690, -1297),
    ("SlipwayNetCourt", -15727, 10078),
)


def instances(filename):
    scene = (HERE / (filename + ".tscn")).read_text()
    origin = {".": (0, 0)}
    for block in re.split(r"\n(?=\[node )", scene)[1:]:
        header = block.splitlines()[0]
        parent = re.search(r' parent="([^"]+)"', header)
        if not parent:
            continue
        parent = parent[1]
        if parent not in origin:  # A child override inside an instanced prop.
            continue
        name = re.search(r' name="([^"]+)"', header)[1]
        pos = re.search(r"^position = Vector2\(([^,]+),\s*([^)]+)\)", block, re.M)
        x, y = origin[parent]
        if pos:
            x += float(pos[1])
            y += float(pos[2])
        path = name if parent == "." else parent + "/" + name
        origin[path] = (x, y)
        kind = re.search(r' instance=ExtResource\("([^"]+)"\)', header)
        if kind:
            yield kind[1], name, round(x), round(y)


# Ground beneath dense canopies, roofs and the shaded side of the gallery drain.
# These positions were completely occluded in the walking camera.
OCCLUDED_GROUND = {
    (715, 4758),
    (-12008, 8479),
    (-12389, 10713),
    (-3187, 5002),
    (9078, -5528),
    (-10634, 9640),
    (1880, 4197),
    (1169, 1982),
    (692, -2312),
    (8916, -1685),
    (3223, 1011),
    (2207, 4667),
    (-2130, 2018),
    (11301, -4974),
}


def place_paving(stamp):
    # Use the installed tile coordinates so cuts, leaves and worn paint land on their carrier.
    fittings = {
        "GalleryDrain": [("drain_leaves", 51, 18), ("bottle_flat", 70, 18)],
        "DeckDrain": [("coastal_drain", 42, 18)],
        "BankDrain": [("drain_leaves", 57, 19)],
        "ExchangeCover": [("curb_chip", 6, 20)],
        "NorthLandingCuts": [("curb_chip", 5, 27)],
        "ExchangeCurbCuts": [("curb_new", 16, 25)],
        "CustomerParking": [("oil", 71, 19), ("old_stripe", 102, 27), ("curb_scuff", 145, 24)],
        "LoadingWear": [("wheels", 18, 23)],
        "MallFrontWalk": [("slab", 48, 31)],
        "ShopWalk": [("slab_crack", 61, 15)],
        "MarketWalk": [("slab", 81, 31)],
        "MarketTreeGrate": [("tree_seam", 27, 28)],
        "ShowroomTreeGrate": [("grass_crack", 36, 7)],
        "GardenBrickEdging": [("shortcut", 5, 6)],
        "LawnValve": [("worn_turf", 12, 10)],
        "BusBoardingPad": [("flyer", 21, 23)],
        "ShadedPlanting": [("worn_turf", 12, 8)],
    }
    for source in ("CommercialPaving", "StreetSurfaces"):
        layer = (HERE / (source + ".tscn")).read_text()
        crossings = 0
        for match in re.finditer(
            r'\[node name="([^"]+)" type="TileMapLayer"[^\n]*\]\nposition = Vector2\(([^,]+), ([^)]+)\)\n[^\n]*\ntile_map_data = PackedByteArray\("([^"]+)"',
            layer,
        ):
            name, x, y, data = match.groups()
            x, y = round(float(x)), round(float(y))
            for key, dx, dy in fittings.get(name, ()):
                stamp(key, x + dx, y + dy)
            if not re.fullmatch(r"Crosswalk\d+", name):
                continue
            crossings += 1
            if crossings % 4 != 2 and name != "Crosswalk829":
                continue
            cells = list(struct.iter_unpack("<hhHHHH", base64.b64decode(data)[2:]))
            cx, cy, _, _, _, turn = cells[len(cells) // 2]
            if turn:
                stamp("wheel_wear_v", x + 32 * cx + 15, y + 32 * cy + 26)
            else:
                stamp("wheel_wear", x + 32 * cx + 16, y + 32 * cy + 17)

    lanes = json.loads((HERE / "traffic_lanes.json").read_text())
    # Only long straight runs have room for a transverse service trench.
    last = []
    for i, (line, *_) in enumerate(lanes):
        if i % 9 != 3 or len(line) != 2:
            continue
        (a, b), (c, d) = line
        if abs(a - c) > 1 and abs(b - d) > 1 or abs(c - a) + abs(d - b) < 210:
            continue
        x, y = round(a + (c - a) * 0.41), round(b + (d - b) * 0.41)
        if any((x - px) ** 2 + (y - py) ** 2 < 280**2 for px, py in last):
            continue
        last.append((x, y))
        if len(last) % 3:
            stamp("trench_v" if abs(c - a) > 1 else "trench", x, y)
    # Surveyed approaches at the starting block and the Retail Cross benchmark.
    for key, x, y in (
        ("trench_v", 133, 4503),
        ("slab_crack", -11106, 9258),
        ("wheel_wear", 224, 4474),
        ("bin_print", -12028, 8885),
        ("board", -10942, 6890),
        ("drag_v", -10938, 6876),
        ("twine", -10953, 6881),
    ):
        stamp(key, x, y)


def build():
    rects = atlas()
    nodes = ['[node name="StreetWear" type="Node2D"]\ny_sort_enabled = true\ntexture_filter = 1']
    counts = Counter()
    serial = Counter()

    def stamp(name, x, y):
        if (x, y) in OCCLUDED_GROUND:
            return
        sx, sy, w, h = rects[name]
        z = (
            2
            if name
            in {
                "sack",
                "split_sack",
                "bags",
                "carton",
                "soggy_box",
                "box_open",
                "broom",
                "crates",
                "bottles",
                "tires",
                "snag_bag",
            }
            else 1
        )
        serial[name] += 1
        nodes.append(
            f'[node name="{name.title().replace("_", "")}{serial[name]}" type="Sprite2D" parent="."]\n'
            f"position = Vector2({x}, {y})\nz_index = {z}\ncentered = false\noffset = Vector2({-w // 2}, {1 - h})\n"
            f'texture = ExtResource("sheet")\nregion_enabled = true\nregion_rect = Rect2({sx}, {sy}, {w}, {h})'
        )

    bin_sites = [
        (x, y) for kind, _, x, y in instances("StreetScenery") if kind in ("StreetLitterBin", "DualStreamBin")
    ]
    for file in ("Neighborhoods", "CommercialDistricts", "StreetScenery"):
        for kind, node_name, x, y in instances(file):
            i = counts[kind]
            counts[kind] += 1
            # Keep the authored wear on surviving bins when an earlier numbered bin is removed.
            if kind in ("CommercialDumpster", "WheelieBin") and node_name.removeprefix(kind).isdigit():
                i = int(node_name.removeprefix(kind)) - 1
            if kind in SETS:
                variants = SETS[kind]
                for name, dx, dy in variants[i % len(variants)]:
                    stamp(name, x + dx, y + dy)
            if kind in NEW_BINS:
                dx, dy = NEW_BINS[kind]
                if kind == "CubanBakeryFront" and (x, y) == (-11098, 9164):
                    dx, dy = -64, 64
                # Use the other end of these benches to clear surveyed tree wells and shop walls.
                if kind == "StreetBench" and (x, y) in {
                    (-9955, 8575),
                    (-2258, 4783),
                    (-290, 4822),
                    (1612, 4960),
                    (1986, 4335),
                }:
                    dx = -32
                    if (x, y) == (1612, 4960):
                        dy = 14
                if any((x + dx - bx) ** 2 + (y + dy - by) ** 2 < 190**2 for bx, by in bin_sites):
                    continue
                bin_sites.append((x + dx, y + dy))
                serial["PublicBin"] += 1
                nodes.append(
                    f'[node name="PublicBin{serial["PublicBin"]}" parent="." instance=ExtResource("bin")]\n'
                    f"position = Vector2({x + dx}, {y + dy})"
                )
    for n, (x, y) in enumerate(((-579, 3997), (8264, -5231)), 1):
        for kind, dx, dy, face in (("table", -52, 42, 0), ("chair", -26, 45, 2)):
            nodes.append(
                f'[node name="{kind.title()}{n}" parent="." instance=ExtResource("{kind}")]\n'
                f"position = Vector2({x + dx}, {y + dy})\nfacing = {face}"
            )
    for name, x, y in PUBLIC_BIN_SITES:
        nodes.append(
            f'[node name="{name}Bin" parent="." instance=ExtResource("bin")]\n'
            f"position = Vector2({x}, {y})"
        )
    place_paving(stamp)
    head = [
        "[gd_scene format=3]",
        f'[ext_resource type="Texture2D" path="{ATLAS}" id="sheet"]',
        f'[ext_resource type="PackedScene" path="{BIN}" id="bin"]',
    ]
    for key, path in (("table", "yard_life/FamilyPatioTable"), ("chair", "residential/FoldingPatioChair")):
        head.append(f'[ext_resource type="PackedScene" path="res://street_props/{path}.tscn" id="{key}"]')
    (HERE / "StreetWear.tscn").write_text("\n\n".join(head + nodes) + "\n")
    print(len(nodes) - 1, "street wear placements")


if __name__ == "__main__":
    build()
