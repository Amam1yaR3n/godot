"""Fit private drives to the surveyed curb, using the native garage and street paving."""

from pathlib import Path
import re

from PIL import Image, ImageDraw
from shapely import intersects_xy, prepare
from shapely.geometry import LineString, box
from shapely.ops import unary_union

from build_map import main_street_lines, ROADS, district_carriageways
from island_blocks import FURNITURE_STRIP, STREETS, WALK_EDGE

ROOT = Path(__file__).resolve().parents[2]


def street_paving():
    lines = main_street_lines()
    return unary_union(
        [
            lines[name].buffer(width / 2 + 5, quad_segs=8)
            for name, width, _ in [ROADS[0], *STREETS]
        ]
    ).union(district_carriageways().buffer(5))


def drive_shift(folder, depth):
    # Follow the orchard gate diagonally until the wheels meet the public sidewalk.
    if folder == "orchard_garage":
        return round(26 * max(0, min(60, depth - 26)) / 60)
    return 0


# Base and expansion joints of the privately maintained part of each drive.
PAVING = {
    "single_garage": ("#c4b9a4", "#ab9f88"),
    "quay_garage": ("#a9a89a", "#8b8c7f"),
    "strand_garage": ("#d2bea5", "#b59f87"),
    "civic_garage": ("#bcb8a8", "#a39d8e"),
    "csl_garage": ("#c3bba6", "#aba28f"),
    "orchard_garage": ("#cfbea3", "#b1a18b"),
}


def service_court():
    # The service lane runs along the east edge of this parcel, beside the drain.
    im = Image.new("RGBA", (183, 163))
    draw = ImageDraw.Draw(im)
    outline = [(1, 0), (162, 0), (162, 114), (182, 125), (182, 161),
               (12, 161), (0, 149), (0, 1)]
    draw.polygon(outline, "#a4a497", "#878b7f")
    for y in (26, 65, 103, 146):
        draw.line((1, y, 161 if y < 125 else 181, y), "#929488")
    for x in (45, 101, 145):
        draw.line((x, 125, x, 160), "#96988b")
    # The public channel is already installed at the foot of this court.
    draw.line((34, 135, 129, 135), "#929488")
    return im


def drive_art(folder, x, y, half, roads):
    if folder == "headland_garage":
        return service_court()

    wing = half + 9
    shift = drive_shift(folder, 350)
    local_roads = roads.intersection(box(x - 400, y - 400, x + 400, y + 400))
    sidewalk = local_roads.buffer(WALK_EDGE).difference(local_roads.buffer(FURNITURE_STRIP))
    prepare(sidewalk)
    edges = []
    for dx in range(-wing, wing + 1):
        end_x = x + dx + shift
        contact = LineString([(end_x, y + 1), (end_x, y + 350)]).intersection(local_roads)
        if contact.is_empty:
            raise ValueError(f"{folder}: no public road south of the shutter")
        edges.append(round(contact.bounds[1] - y))
    im = Image.new("RGBA", (2 * wing + 1 + shift, max(edges) + 2))
    draw = ImageDraw.Draw(im)
    base, joint = PAVING[folder]
    with Image.open(ROOT / "ground/planting_surfaces/gravel.png") as atlas:
        gravel = atlas.crop((32, 32, 64, 64)).convert("RGB")
    for i, curb in enumerate(edges):
        dx = i - wing
        for depth in range(1, curb + 2):
            distance = curb - depth
            flare = max(0, 8 - max(0, distance) // 2)
            if abs(dx) > half + flare:
                continue
            column = i + drive_shift(folder, depth)
            wx, wy = x + column - wing, y + depth
            if intersects_xy(sidewalk, wx, wy):
                continue  # Keep the street's actual pedestrian paving and its continuous joints.
            if distance <= FURNITURE_STRIP + 4:
                color = "#c8bca4"
                if abs(dx) == half + flare:
                    color = "#aa9f8c"
                if distance in (2, 3):
                    color = "#d7cbb2"
                elif distance <= 1:
                    color = "#a89f8e"
            elif folder == "orchard_garage":
                color = gravel.getpixel((wx % 32, wy % 32))
                if 15 <= abs(dx) <= 23:
                    color = tuple(c - 9 for c in color)
                if abs(dx) == half and (depth // 3) % 3 == 0:
                    continue
            else:
                color = base
                if abs(dx) == half or depth % 35 == 0:
                    color = joint
                if folder == "strand_garage" and abs(dx) > half - 4:
                    color = "#bc9a85" if depth % 9 else joint
                if folder in ("quay_garage", "civic_garage") and 8 <= depth <= 12 and abs(dx) < half - 3:
                    color = "#757f78" if depth in (8, 12) or (dx % 4 < 2) else "#9a9f94"
            draw.point((column, depth - 1), fill=color)
    return im


def render(folder, x, y, half, roads):
    output = ROOT / "buildings" / folder / "approach.png"
    drive_art(folder, x, y, half, roads).save(output, optimize=True)


def garage_sites():
    world = (ROOT / "world/main_island/IslandGameplay.tscn").read_text()
    resources = dict(
        (key, path)
        for path, key in re.findall(
            r'path="res://buildings/([^"]+_garage/[^"]+\.tscn)" id="([^"]+)"', world
        )
    )
    for key, path in resources.items():
        folder = path.split("/")[0]
        scene = (ROOT / "buildings" / path).read_text()
        placement = re.search(
            r'parent="Objects" instance=ExtResource\("'
            + key
            + r'"\)\]\nposition = Vector2\((-?\d+), (-?\d+)\)',
            world,
        )
        x, y = map(int, placement.groups())
        gate = re.search(r'id="Barrier"\]\nsize = Vector2\((\d+),', scene)
        bay = re.search(
            r"^interior = Rect2\((-?\d+), (-?\d+), (\d+), (\d+)\)", scene, re.M
        )
        left, top, width, height = map(int, bay.groups())
        walls = box(x + left - 2, y + top, x + left + width + 2, y + top + height + 1)
        yield folder, x, y, int(gate[1]) // 2, walls


def bake(layout=None):
    roads = layout.paved if layout else street_paving()
    if layout:
        from build_interiors import existing_courts
        from shapely import STRtree

        fixed = STRtree(
            [
                *(plot for *_, plot in layout.lots),
                *(path for _, _, path in layout.paths),
                *existing_courts()[1],
                *(bay.asphalt for bay in layout.bays),
            ]
        )
    for folder, x, y, half, walls in garage_sites():
        if layout:
            route = LineString([(x, y), (x, y + 350)]).intersection(roads)
            if route.is_empty:
                raise ValueError(f"{folder}: the driveway does not reach the road")
            end = route.bounds[1] - y
            center = LineString(
                [
                    (x + drive_shift(folder, depth), y + depth)
                    for depth in (0, min(26, end), min(86, end), end)
                ]
            )
            entry = center.buffer(half + 8, cap_style="flat", join_style="mitre")
            if folder != "headland_garage" and walls.distance(roads) < WALK_EDGE + 4:
                raise ValueError(
                    f"{folder}: garage walls intrude into the public sidewalk"
                )
            if (
                roads.intersects(walls)
                or fixed.query(walls.union(entry), predicate="intersects").size
            ):
                raise ValueError(
                    f"{folder}: garage walls or driveway overlap another lot or access route"
                )
        render(folder, x, y, half, roads)


if __name__ == "__main__":
    bake()
