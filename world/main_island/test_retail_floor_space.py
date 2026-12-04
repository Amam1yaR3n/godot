"""Fit sample furnishings inside the shipped retail shells, in game-world pixels."""
from itertools import combinations
from pathlib import Path
import re

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

BUILDINGS = Path(__file__).resolve().parents[2] / "buildings"
# Each entry lists display counter origins (48 x 16), one cashier (40 x 24),
# and a safe (24 x 24). These are scale checks for exterior art.
LAYOUTS = {
    "magpie_silver/MagpieSilverFront": (
        [(-29, -100), (45, -59), (-29, -59)],
        (-93, -100), (69, -36)),
    "morrow_trinkets/MorrowTrinketsFront": (
        [(50, -105), (-98, -64), (50, -64), (50, -23)],
        (-50, -105), (-50, -28)),
    "shell_gallery/ShellGalleryFront": (
        [(106, -106), (32, -106), (106, -65), (32, -65), (106, -24),
         (32, -24)],
        (-13, -106), (27, 3)),
    "orla_gold/OrlaGoldFront": (
        [(-114, -122), (66, -122), (-114, -81), (66, -81), (-114, -40),
         (66, -40)],
        (-58, -28), (-34, -122)),
    "taven/TavenFront": (
        [(-136, -100), (-62, -100), (88, -100), (14, -100), (-136, -59),
         (-62, -59), (88, -59), (14, -59), (-62, -18), (88, -18),
         (14, -18)],
        (-136, -6), (-136, -36)),
    "cove_savings/BluffSavingsFront": (
        [(-105, -96), (7, -96), (-105, -55), (7, -55)],
        (-17, -6), (31, -6)),
    "cove_savings/CoveSavingsFront": (
        [(-141, -96), (7, -96), (-141, -55), (7, -55), (7, -14)],
        (-61, -96), (-21, -6)),
    "bay_exchange/BayExchangeFront": (
        [(-135, -96), (79, -96), (5, -96), (-135, -55), (79, -55),
         (-135, -14), (79, -14)],
        (-135, 10), (-55, -96)),
    "city_bank/CityBankFront": (
        [(-166, -125), (-92, -125), (118, -125), (44, -125), (-166, -84),
         (118, -84), (44, -84), (-166, -43), (118, -43), (44, -43),
         (-166, -2), (118, -2), (44, -2)],
        (-54, 17), (-110, 17)),
}
LAYOUTS["cove_savings/HighwaySavingsFront"] = LAYOUTS["cove_savings/CoveSavingsFront"]


def rectangle(origin, width, depth):
    x, y = origin
    return box(x, y, x + width, y + depth)


def test_retail_floor_space():
    for name, (counters, cashier, safe) in LAYOUTS.items():
        scene = (BUILDINGS / (name + ".tscn")).read_text()
        halls, doors = [], []
        for section in scene.split("[node ")[1:]:
            header, _, body = section.partition("\n")
            # Only enclosed rooms count. Bay Exchange's facade piers and the
            # exterior planters at City Bank sit outside the usable floor.
            if 'parent="Footprint"' in header and not any(s in header for s in ("FlowerBox", "Pier")):
                coords = re.search(r"polygon = PackedVector2Array\(([^)]+)\)", body)[1]
                points = [float(v) for v in coords.split(",")]
                halls.append(Polygon(zip(points[::2], points[1::2])))
            if 'parent="." instance=ExtResource(' in header and "Entrance" in header:
                coords = re.search(r"position = Vector2\(([^)]+)\)", body)[1]
                doors.append(tuple(map(float, coords.split(","))))
        floor = unary_union(halls)
        fixtures = [rectangle(p, 48, 16) for p in counters]
        fixtures += [rectangle(cashier, 40, 24), rectangle(safe, 24, 24)]
        assert all(floor.buffer(-3).covers(p) for p in fixtures), name
        assert all(a.disjoint(b) for a, b in combinations(fixtures, 2)), name

        # A circle of diameter 24 must reach the middle of at least one face
        # on every fitting from each street entrance. CharacterRig's diameter is 18.
        clearance = 12
        walk = floor.buffer(-clearance, join_style="mitre").difference(
            unary_union(fixtures).buffer(clearance, join_style="mitre"))
        assert doors, name
        for x, y in doors:
            start = Point(x, y - clearance - 2)
            connected = next((part for part in getattr(walk, "geoms", [walk])
                              if part.covers(start)), None)
            assert connected is not None, (name, start)
            for fitting in fixtures:
                l, t, r, b = fitting.bounds
                cx, cy = (l + r) / 2, (t + b) / 2
                d = clearance + 0.01
                positions = [(cx, t - d), (cx, b + d), (l - d, cy), (r + d, cy)]
                assert any(connected.covers(Point(p)) for p in positions), (name, fitting)


if __name__ == "__main__":
    test_retail_floor_space()
