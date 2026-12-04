"""Bake pedestrian routes from the same island survey as the visible paving."""
import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely import STRtree, get_parts
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union

from build_commercial import districts, public_road_outlines
from build_traffic_signals import CENTERS, all_crossings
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
    sidewalks = list(sidewalk_lines(layout))
    walk_index = STRtree(sidewalks)
    for line in sidewalks:
        yield "street", line
    sites = districts()
    yield from shop_walks(layout, sites, shop_obstacles(sites,godot))
    junctions = {name: center for center,name in CENTERS.items()}
    for name,_,(x,y),horizontal,width,_ in all_crossings():
        if name in ("OldMarket","MarketCross"):  # Existing market walks traverse these zebras.
            continue
        tx,ty = (1,0) if horizontal else (0,1)
        nx,ny = ty,tx
        if name == "ExchangeAvenue":
            yield "shops", LineString([(-2030,3902),(x,3902),(x,4028),(-1870,4097),(-1870,4322)])
            continue
        if name is None:
            # Follow the actual public sidewalk before and after the zebra,
            # including bends around parking bays and junctions.
            approaches = []
            for side in (-1,1):
                landing = Point(x+nx*side*(width/2+42), y+ny*side*(width/2+42))
                walk = sidewalks[walk_index.nearest(landing)]
                at = walk.project(landing)
                step = 240 if at < walk.length/2 else -240
                end = min(walk.length,max(0,at+step))
                approaches.append(list(substring(walk,at,end).coords))
            yield "street", LineString([*reversed(approaches[0]),(x-nx*(width/2+16),y-ny*(width/2+16)),
                                        (x+nx*(width/2+16),y+ny*(width/2+16)),*approaches[1]])
            continue
        cx,cy = junctions[name]
        outward = 1 if (x-cx)*tx+(y-cy)*ty > 0 else -1
        landing = width/2 + 36
        points = [(x+tx*along+nx*across,y+ty*along+ny*across)
                  for along,across in [(96*outward,-landing),(0,-landing),(0,landing),(96*outward,landing)]]
        yield "street", LineString(points)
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


def connect_sidewalks(packed):
    lines = [LineString(row[1]) for row in packed]
    sidewalks = [i for i,row in enumerate(packed) if len(row) == 2]
    index = STRtree([lines[i] for i in sidewalks])
    turns = [[] for _ in packed]
    for i,row in enumerate(packed):
        if len(row) < 3:
            continue
        crossing = lines[i]
        for end, toward in [(0,1), (crossing.length,-1)]:
            point = crossing.interpolate(end)
            j = sidewalks[index.nearest(point)]
            walk = lines[j]
            if point.distance(walk) > 10:
                continue
            at = walk.project(point)
            # Keep the walker's direction when the routes share a sidewalk.
            a = walk.interpolate(max(0,at-4))
            b = walk.interpolate(min(walk.length,at+4))
            ahead = crossing.interpolate(end+8*toward)
            direction = 1 if (b.x-a.x)*(ahead.x-point.x)+(b.y-a.y)*(ahead.y-point.y) >= 0 else -1
            turns[j].append([round(at),direction,i,round(end),toward])
            turns[i].append([round(end),-toward,j,round(at),-direction])
    for row, links in zip(packed,turns):
        if links:
            if len(row) == 2:
                row.append([])
            row.append(links)


def bake_walkways(layout, godot):
    packed = []
    gates = []
    for _,_,(x,y),horizontal,width,offset in all_crossings():
        half = width/2 + 12
        dx,dy = (16,half) if horizontal else (half,16)
        gates.append((box(x-dx,y-dy,x+dx,y+dy),horizontal,width,offset))
    for area, line in routes(layout, godot):
        if line.length < 100 or line.geom_type not in ("LineString", "LinearRing"):
            continue
        line = line.simplify(1.2).segmentize(72)
        points = []
        for x, y in line.coords:
            point = [round(x), round(y)]
            if not points or point != points[-1]:
                points.append(point)
        route = LineString(points)
        intervals = []
        for bounds,horizontal,width,offset in gates:
            if not route.intersects(bounds):
                continue
            for part in get_parts(route.intersection(bounds)):
                if part.geom_type != "LineString":
                    continue
                a,b = part.coords[0],part.coords[-1]
                axis = 1 if horizontal else 0
                if abs(a[axis]-b[axis]) < width+22:
                    continue
                start,end = sorted(route.project(Point(p)) for p in (a,b))
                intervals.append([round(start,1),round(end,1),offset])
        packed.append([area,points,sorted(intervals)] if intervals else [area,points])
    covered = {entry[2] for row in packed if len(row)>2 for entry in row[2]}
    missing = {gate[3] for gate in gates} - covered
    if missing:
        raise ValueError(f"Painted crossings without a complete pedestrian route: {sorted(missing)}")
    connect_sidewalks(packed)
    (ROOT/"pedestrian_routes.json").write_text(json.dumps(packed, separators=(',', ':'))+'\n')
    print(f"{len(packed)} routes, {sum(len(row[1]) for row in packed)} stations")


if __name__ == "__main__":
    from build_neighborhoods import survey_frontages
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    args = parser.parse_args()
    bake_walkways(survey_frontages(args.godot), args.godot)
