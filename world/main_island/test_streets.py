"""Check both carriageway directions and existing destinations in the playable island.

python world/main_island/test_streets.py --godot /path/to/Godot
"""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from shapely import get_parts
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from build_commercial import public_road_outlines
from build_neighborhoods import survey_frontages
from build_scenery import Streetscape
from build_map import ROOT, ROADS, SCALE, STREETS, coastal_bridge, contours, main_street_lines, southwest_connection, strand_waterline_walk, world
from island_blocks import lane_centers, CLEAR_WALK, FURNITURE_STRIP, WALK_EDGE, BEACH_LINKS, BEACH_COURTS, BEACH_POCKETS, BAY_WALKS, OUTER_STREETS, PUBLIC_PARCELS, STRAND


def driving_routes():
    land, *_ = contours()
    approach, _ = southwest_connection(land, SCALE)
    east = coastal_bridge('', ROADS[0][2], land, SCALE)
    streets = main_street_lines()
    highway = streets["Highway"]
    # Start and finish on the island side of each closed bridge.
    through = LineString([*list(approach.coords)[::-1], *list(highway.coords)[1:], east.abutment])
    lines = [('Highway', through, ROADS[0][1], 120)]
    lines += [(name, streets[name], width, 35) for name,width,points in STREETS]
    routes = []
    for name,line,width,margin in lines:
        # Sweep all four highway lanes and both approaches to a shared link.
        centers = lane_centers(name,width)
        for index,(offset,direction) in enumerate((center*sign,sign) for center in centers for sign in (-1,1)):
            lane = line.offset_curve(offset) if offset else line
            distances = list(range(margin, int(lane.length-margin), 16)) + [lane.length-margin]
            points = [list(lane.interpolate(d).coords[0]) for d in distances[::direction]]
            routes.append([f'{name} lane {index+1}', points])
    return routes


def sidewalk_walks(godot):
    layout = survey_frontages(godot)
    blocks = list(Streetscape(layout).streets())
    district_roads = [Polygon(ring) for _, ring in public_road_outlines()]
    bays = [bay.asphalt for bay in layout.bays]
    walks = []
    # Trace both sides and the corner returns. At a pullout the walking line
    # follows the rear of the parked vehicles. Stop at the bridge abutments.
    for inset in (5, CLEAR_WALK / 2, CLEAR_WALK - 5):
        offset = FURNITURE_STRIP + inset
        bay_edges = [bay.buffer(inset) for bay in bays]
        edge = unary_union([layout.paved.buffer(offset), *bay_edges]).boundary
        public = [line.buffer(width/2 + 5 + offset + 1) for _, _, line, width in blocks]
        public.extend(road.buffer(5 + offset + 1) for road in district_roads)
        public.extend(bay.buffer(inset + 1) for bay in bays)
        routes = edge.intersection(unary_union(public)).intersection(layout.land.buffer(-7))
        for i, route in enumerate(get_parts(routes)):
            if route.length > 3:
                walks.append((f'Sidewalk {inset:g}px #{i}', list(route.segmentize(42).coords)))
    return walks


def public_walks():
    streets = main_street_lines()
    # Each added public road ends on another road, including across curved junctions.
    for name, *_ in OUTER_STREETS:
        for station in (0,-1):
            end = Point(streets[name].coords[station])
            if min(line.distance(end) for other,line in streets.items() if other != name) > 1:
                raise AssertionError(f'Disconnected end of {name}: {end}')

    walks = [('BayWoodlandWalk', world(route).tolist()) for route in BAY_WALKS]
    walks.append(('AtlanticLookoutMat', [(STRAND[0]+4720, STRAND[1]+y) for y in (1340,1408)]))
    widths = {name: width for name, width, _ in STREETS}
    for name, plan in PUBLIC_PARCELS.items():
        road = streets[plan['road']]
        gate = road.interpolate(road.project(Point(world(plan['gate']))))
        side = plan['side']
        edge = gate.y + side*(widths[plan['road']]/2 + 6 + WALK_EDGE)
        for i, (_, _, route) in enumerate(plan['paths']):
            points = [[gate.x+u*SCALE, edge+side*v*SCALE] for u,v in route]
            if i == 0:
                points.insert(0, [gate.x, gate.y])
            walks.append((name, points))
    for name, court in {**BEACH_COURTS, **BEACH_POCKETS}.items():
        walks.extend((name, world(route).tolist()) for route in court['walks'])
    walks.extend((name,world(route).tolist()) for name,_,route in BEACH_LINKS)
    # These two crossings used to hit the old south spit waterline.
    for name,route in [('WestBeachApron',[(989,386.2),(989,401)]),
                       ('SouthBeachApron',[(1032,393.3),(1032,413)])]:
        walks.append((name,world(route).tolist()))
    # Cross open sand from the established east bathing area, beyond the timber deck.
    walks.append(('EastBathersToSurfSchool', world([(1104,312),(1122,311),(1124,308),
                                                    (1130.1,305.4),(1130.1,302.85)]).tolist()))
    strand = strand_waterline_walk(contours()[0])
    for name, approach in [('NorthBathhouse',[(1108,227),(1108,228.4),(1113.6,228.4)]),
                           ('SouthSwimAccess',[(1038.4,413.6),(1041.8,413.6)]),
                           ('SurfSchool', [BEACH_COURTS['EastSurfSchool']['walks'][1][-1]]),
                           ('SouthPicnic',[(1054,389.5),(1050,393.6),(1048.5,402)])]:
        points = world(approach).tolist()
        link = strand.interpolate(strand.project(Point(points[-1])))
        walks.append((f'{name}ToWaterline', [*points, link.coords[0]]))
    for offset in (-16,0,16):
        route = strand.offset_curve(offset)
        walks.append((f'ContinuousStrand{offset}', list(route.coords)))
    return walks


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default='godot')
    args = parser.parse_args()
    with TemporaryDirectory() as directory:
        survey = Path(directory)/'routes.json'
        survey.write_text(json.dumps(driving_routes()))
        walks = Path(directory)/'walks.json'
        walks.write_text(json.dumps(public_walks() + sidewalk_walks(args.godot)))
        subprocess.run([args.godot,'--headless','--path',str(ROOT.parents[1]),'--fixed-fps','60',
                        '-s','res://world/main_island/test_commercial_access.gd','--',str(survey),str(walks)],check=True)
