"""Bake pedestrian routes from the same island survey as the visible paving."""
import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely import STRtree, get_parts
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from build_commercial import districts, public_road_outlines
from build_map import ROOT, strand_waterline_walk, world
from build_scenery import Streetscape
from island_blocks import BEACH_LINKS, BAY_WALKS, BEACH_COURTS, BEACH_POCKETS, CLEAR_WALK, FURNITURE_STRIP


def sidewalk_lines(layout):
    offset = FURNITURE_STRIP + CLEAR_WALK/2
    bays = [bay.asphalt.buffer(CLEAR_WALK/2) for bay in layout.bays]
    edge = unary_union([layout.paved.buffer(offset), *bays]).boundary
    public = [line.buffer(width/2 + 6 + offset) for _, _, line, width in Streetscape(layout).streets()]
    public.extend(Polygon(ring).buffer(6 + offset) for _, ring in public_road_outlines())
    public.extend(bay.buffer(1) for bay in bays)
    return get_parts(edge.intersection(unary_union(public)).intersection(layout.land.buffer(-7)))


def shop_obstacles(sites, godot):
    windows = []
    for site in sites:
        slabs = [box(x,y,x+32*len(rows[0]),y+32*len(rows))
                 for _,x,y,source,rows in site.layers if source==41]
        if slabs:
            x0,y0,x1,y1 = unary_union(slabs).buffer(160).bounds
            windows.append([x0,y0,x1-x0,y1-y0])
    with TemporaryDirectory() as temp:
        bounds, output = Path(temp)/'districts.json', Path(temp)/'footprints.json'
        bounds.write_text(json.dumps(windows))
        subprocess.run([godot,'--headless','--path',str(ROOT.parents[1]),'-s',
                        'res://world/main_island/survey_shop_obstacles.gd','--',str(bounds),str(output)],
                       check=True, timeout=60)
        # Foot radius plus room for rounding and simplification in the route bake.
        return STRtree([Polygon(p).buffer(8) for p in json.loads(output.read_text())])


def shop_walks(layout, sites, obstacles):
    for district in sites:
        for label, x, y, source, rows in district.layers:
            if source != 41 or label in ("MarketWalk", "ArcadePromenade", "StationApproach"):
                continue
            w, h = len(rows[0])*32, len(rows)*32
            if max(w,h) < 128:
                continue
            slab = box(x,y,x+w,y+h)
            fixed = obstacles.geometries[obstacles.query(slab)]
            blocked = unary_union([*fixed,layout.paved.intersection(slab.buffer(8)).buffer(6)])
            # Prefer the middle of the walk. On furnished frontages use the
            # parallel line with the most continuous space for pedestrians.
            best, longest = [], 0
            for offset in (0,-4,4,-8,8,-12,12,-16,16,-24,24,-32,32):
                if abs(offset) >= min(w,h)/2-4:
                    continue
                if w >= h:
                    path = [(x+12,y+h/2+offset),(x+w-12,y+h/2+offset)]
                else:
                    path = [(x+w/2+offset,y+12),(x+w/2+offset,y+h-12)]
                pieces = [p for p in get_parts(LineString(path).difference(blocked)) if p.length >= 100]
                length = sum(p.length for p in pieces)
                if length > longest:
                    best, longest = pieces, length
            for path in best:
                yield "shops", path


def routes(layout, godot):
    for line in sidewalk_lines(layout):
        yield "street", line
    sites = districts()
    yield from shop_walks(layout, sites, shop_obstacles(sites,godot))
    # Longer journeys along the connected market, transit and beachfront paving.
    yield "shops", LineString([(-11232,9580),(-11232,9313),(-11156,9264),(-11004,9264),
                               (-10954,9304),(-10905,9312),(-10807,9279),(-10795,9263)])
    yield "shops", LineString([(-10538,8546),(-9810,8546),(-9770,8567),(-9736,8573),
                               (-9700,8535),(-9530,8535),(-9480,8550),(-9262,8550)])
    yield "shops", LineString([(-9970,8768),(-9970,8713),(-10016,8713),
                               (-10016,8546),(-10160,8546),(-10438,8546)])
    yield "beach", LineString([(10714,-5260),(10784,-5260),(10784,-4950),
                               (11160,-4950),(11160,-4710),(11018,-4710),(11018,-4491)])
    yield "beach", strand_waterline_walk(layout.land)
    for _, _, plan in BEACH_LINKS:
        yield "beach", LineString(world(plan))
    for plan in BAY_WALKS:
        yield "shore", LineString(world(plan))
    for court in {**BEACH_COURTS, **BEACH_POCKETS}.values():
        for plan in court["walks"]:
            yield "beach", LineString(world(plan))


def bake_walkways(layout, godot):
    packed = []
    for area, line in routes(layout, godot):
        if line.length < 100 or line.geom_type not in ("LineString", "LinearRing"):
            continue
        line = line.simplify(1.2).segmentize(72)
        points = []
        for x, y in line.coords:
            point = [round(x), round(y)]
            if not points or point != points[-1]:
                points.append(point)
        packed.append([area, points])
    (ROOT/"pedestrian_routes.json").write_text(json.dumps(packed, separators=(',', ':'))+'\n')
    print(f"{len(packed)} routes, {sum(len(points) for _,points in packed)} stations")


if __name__ == "__main__":
    from build_neighborhoods import survey_frontages
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    args = parser.parse_args()
    bake_walkways(survey_frontages(args.godot), args.godot)
