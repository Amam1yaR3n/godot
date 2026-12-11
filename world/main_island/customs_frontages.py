"""Surveyed Apex shop plots and their curb connections, in world pixels."""

from shapely.geometry import Point, Polygon, box
from shapely.ops import split
from shapely.affinity import translate

from island_blocks import FURNITURE_STRIP, WALK_EDGE

# scene, street, building origin, existing decorative frontage reused by the tenant
BRANCHES = [
    ("ApexHarbor", "Highway", (-12314, 9221), None),
    ("ApexLagoon", "GroveLane", (6179, -411), None),
    ("ApexCentral", "LibraryAvenue", (1962, 3330), "CornerOffices"),
    ("ApexRidge", "RidgeRoad", (7633, -6877), None),
]


def driveway(origin, paved):
    x, y = origin
    # The shutter and customer entrance share the paved threshold. Keep the
    # through sidewalk intact; fill the planting strip down to the carriageway.
    plot = box(x - 92, y + 36, x + 88, y + 400)
    near = paved.intersection(plot)
    if near.is_empty:
        raise ValueError(f"No road in front of Apex at {origin}")
    private = min(split(plot, near.boundary).geoms, key=lambda p: p.centroid.y)
    sidewalk = paved.buffer(WALK_EDGE).difference(paved.buffer(FURNITURE_STRIP))
    return private.difference(sidewalk)


def fit_branches(layout):
    for family, street, origin, previous in BRANCHES:
        site = translate(box(*layout.models["ApexCustomsFront"][1]), *origin)
        if previous:
            index = next(
                i for i, lot in enumerate(layout.lots) if lot[2] == origin and lot[0] == previous
            )
            layout.lots[index] = (family, "Front", origin, 0, site)
            # The office entrance previously had its own walk across this forecourt.
            threshold = Point(origin[0], origin[1] + 48)
            layout.paths = [
                (block, tile, path)
                for block, tile, path in layout.paths
                if block != street or not path.covers(threshold)
            ]
            layout.reserve(site.buffer(8))
        else:
            layout.block = street
            layout.record(family, "Front", origin, site, Polygon(), "walk")
        apron = driveway(origin, layout.paved)
        for piece in getattr(apron, "geoms", [apron]):
            layout.paths.append((street, "walk", piece))
            layout.reserve(piece)
        layout.driveways.append(
            box(origin[0] - 92, origin[1] + 30, origin[0] + 88, apron.bounds[3] + 2)
        )
