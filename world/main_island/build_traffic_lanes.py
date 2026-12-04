"""Bake directed lanes from the same surveyed curves used to paint the island."""
import json
from collections import defaultdict

from shapely.geometry import LineString, Point
from shapely.ops import substring

from build_traffic_signals import bake_signals
from island_blocks import HIGHWAY_MEDIAN_OFFSET, lane_centers
from build_map import (ROOT, ROADS, SCALE, STREETS, coastal_bridge, contours,
                       main_street_lines, southwest_connection)


def bake():
    roads = main_street_lines()
    land, *_ = contours()
    approach, _ = southwest_connection(land, SCALE)
    east = coastal_bridge('', ROADS[0][2], land, SCALE)
    roads['Highway'] = LineString([*list(approach.coords)[::-1],
                                   *list(roads['Highway'].coords)[1:], east.abutment])
    cuts = {name: {0, line.length} for name, line in roads.items()}
    for i, (name, line) in enumerate(roads.items()):
        for other, cross in list(roads.items())[i+1:]:
            meeting = line.intersection(cross)
            for point in getattr(meeting, 'geoms', [meeting]):
                if isinstance(point, Point) and not point.is_empty:
                    cuts[name].add(line.project(point))
                    cuts[other].add(cross.project(point))
            # Surveyed T-junction endpoints can differ by a fraction of a pixel.
            for a, b, other_name in [(line, cross, other), (cross, line, name)]:
                for xy in (a.coords[0], a.coords[-1]):
                    point = Point(xy)
                    if b.distance(point) < 0.5:
                        cuts[other_name].add(b.project(point))

    lanes = []
    road_names = []
    outgoing = defaultdict(list)
    for name, width, _ in [ROADS[0], *STREETS]:
        line = roads[name]
        offset = lane_centers(name, width)[0]
        stations = sorted(cuts[name])
        for start, end in zip(stations, stations[1:]):
            if end - start < 4:
                continue
            segment = substring(line, start, end)
            for direction in (1, -1):
                # Short, narrow residential links carry a single stream of cars.
                if not offset and direction < 0:
                    continue
                axis = segment if direction == 1 else segment.reverse()
                entry, exit_ = (tuple(round(v) for v in xy)
                                for xy in [axis.coords[0], axis.coords[-1]])
                lane = axis.offset_curve(offset) if offset else axis
                trim = min(26, lane.length * 0.15)
                lane = substring(lane, trim, lane.length - trim).simplify(0.7)
                points = [[round(x, 1), round(y, 1)] for x, y in lane.coords]
                outgoing[entry].append(len(lanes))
                # Positive offset points toward the curb in screen coordinates.
                inner = -width / 2 - offset
                if name == 'Highway':
                    inner = HIGHWAY_MEDIAN_OFFSET - offset
                road_names.append(name)
                lanes.append((entry, exit_, points, [inner, width / 2 - offset]))

    # Only spawn on lanes with a continuing trip. Never need to turn around at a barrier.
    links = [[i for i in outgoing[end] if lanes[i][1] != start] for start, end, _, _ in lanes]
    live = set(range(len(lanes)))
    while True:
        continuing = {i for i in live if any(j in live for j in links[i])}
        if continuing == live:
            break
        live = continuing
    indices = {old: new for new, old in enumerate(sorted(live))}
    data = [[lanes[i][2], lanes[i][1], [indices[j] for j in links[i] if j in live], lanes[i][3]] for i in sorted(live)]
    bake_signals(data, [road_names[i] for i in sorted(live)])
    (ROOT / 'traffic_lanes.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    bake()
