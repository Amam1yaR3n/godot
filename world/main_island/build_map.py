"""Rebuild the main island, street blocks and minimap using the imported Godot project.
Requires NumPy, Pillow and Shapely 2. Each survey unit is one 32 px ground tile.
"""
from dataclasses import dataclass
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from math import ceil
import numpy as np
from PIL import Image, ImageDraw
from shapely.affinity import scale as scale_geometry
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import split, substring, unary_union
from build_commercial import chart_surfaces, districts
from island_blocks import STREETS, HARBOR_BANK, BEACH_BAY, STRAND_SANDBANK, STRAND_SOUTH_APRON, LAGOON_STRAND, JUNCTIONS
from island_blocks import HIGHWAY_WIDTH, HIGHWAY_MEDIAN_OFFSET, HIGHWAY_EDGE_INSET, MARKED_STREETS, ACCESS_LANE_MAX_WIDTH, BAKERY_PARKING
from harbor_layout import GANGWAY, PONTOON, deck_on_map

ROOT = Path(__file__).resolve().parent
SCALE = 32
ORIGIN = np.array([650, 480])
# Walk clockwise from the southwest tip up the bay shore, then down the beach.
# The third coordinate controls the width of the sandy strand at each headland.
COAST = [
    (103,790,5),(105,751,5),(120,720,4),(153,702,4),(213,700,3),
    (258,692,3),(308,694,3),(347,689,4),(373,673,4),(404,650,4),
    (434,638,4),(478,635,3),(509,637,3),(532,626,4),(542,602,5),
    (542,565,5),(551,533,3),(548,510,3),(555,486,3),(577,463,4),
    (580,445,3),(608,425,4),(621,407,3),(645,390,4),(671,385,3),
    (695,393,4),(731,386,3),(779,385,3),(798,377,3),(807,349,4),
    (807,309,3),(816,283,4),(813,249,3),(815,222,3),(830,197,4),
    (853,180,5),(883,174,7),(914,153,7),(950,147,6),(978,149,4),
    (1008,140,4),(1032,138,5),(1068,146,6),(1096,164,9),(1109,196,10),
    (1111,238,9),(1108,287,8),(1099,323,7),(1079,352,5),(1054,377,5),
    (1040,410,6),(1030,448,9),(1006,481,12),(975,501,14),(929,511,15),
    (878,515,17),(827,518,16),(791,528,13),(765,554,12),(743,582,11),
    (739,614,13),(742,651,18),(736,685,24),(716,710,24),(682,739,21),
    (645,762,18),(601,772,15),(562,785,13),(521,807,13),(483,829,14),
    (431,850,17),(372,858,15),(323,856,13),(271,853,11),(217,859,9),
    (168,855,8),(132,846,7),(111,826,6),
]

# Long straight frontages fit unrotated buildings. Round only the corners so
# the straight portions stay exactly on their horizontal or vertical baseline.
MOUTH = (1014,160)
ROADS = [
    ('Highway',HIGHWAY_WIDTH,[(168,775),(454,775),(529,700),(623,700),(623,518),
                    (693,448),(918,448),(918,226),(970,226),MOUTH]),
    ('BayWest',87,[(168,775),(168,729),(355,729),(412,672),(571,672),
                   (571,565),(623,565)]),
    ('SouthBeach',96,[(168,775),(168,822),(399,822),(442,807),(544,748),
                      (651,748),(695,704),(695,610)]),
    ('WestCross',80,[(296,729),(296,822)]),
    ('PalmCross',80,[(430,672),(430,775)]),
    ('BeachCross',84,[(556,672),(556,748)]),
    ('DuneCross',82,[(623,655),(695,655)]),
    ('CentralCross',82,[(623,590),(695,590)]),
    ('BayPromenade',90,[(623,540),(595,540),(595,475),(658,412),
                        (857,412),(857,207),(888,188),(951,188),(951,226)]),
    ('Atlantic',96,[(695,610),(695,551),(754,492),(966,492),(991,467),
                    (991,369),(1037,323),(1037,239),(1006,208),(982,208)]),
    ('Headland',90,[(857,263),(918,263)]),
    ('BayCross',82,[(767,412),(767,492)]),
    ('EastCross',82,[(825,412),(825,492)]),
    ('NorthCross',82,[(857,307),(1037,307)]),
    ('CapeCross',82,[(918,279),(1037,279)]),
    ('EastApproach',82,[(918,405),(991,405)]),
]
# The west end of the highway bends through the open headland before reaching the sea.
SOUTHWEST_APPROACH = [ROADS[0][2][0], (153, 775), (115, 794)]

# Include the offshore southwest span up to the western chart edge.
BOUNDS = (-55,-8,1170,915)

# The compact test map needs full-size lots for the commercial buildings.
# These coordinates are in its game pixels. The neck meets BayWest by the cinema.
COMMERCIAL_STREETS = [
    ('ArcadeDrive', 88, [(-616,768),(-616,76),(-2130,76),(-2130,-508),(-616,-508),(-616,76)]),
    ('ServiceLane', 56, [(-2130,-210),(-616,-210)]),
    ('PalmWalk', 64, [(-824,-508),(-824,76)]),
    ('SouthFrontage', 62, [(-2130,76),(-2130,383),(-616,383)]),
]


def commercial_headland():
    quay = Polygon([(-2260,-660),(-2110,-745),(-1680,-800),(-1390,-784),
                    (-1030,-735),(-610,-692),(-462,-547),(-462,340),
                    (-550,526),(-795,588),(-1210,601),(-1780,552),(-2130,470),(-2254,291)])
    neck = LineString([(-616,380),(-616,716)]).buffer(67)
    return quay.union(neck).buffer(28,join_style='round').buffer(-28)


def road_centerline(points, layout_scale):
    """Quadratic corner fillets with a limited setback on each adjacent leg."""
    pts = np.asarray(points, dtype=float)
    samples = [pts[0]]
    for before, corner, after in zip(pts, pts[1:], pts[2:]):
        incoming, outgoing = corner-before, after-corner
        a, b = np.linalg.norm(incoming), np.linalg.norm(outgoing)
        setback = min(10.0, a*.32, b*.32)
        start = corner - incoming * (setback/a)
        end = corner + outgoing * (setback/b)
        t = np.linspace(0, 1, 13)[:, None]
        samples.extend((1-t)**2*start + 2*(1-t)*t*corner + t**2*end)
    return LineString(world([*samples, pts[-1]], layout_scale)).simplify(.35)


def main_street_lines():
    roads = [ROADS[0], *STREETS]
    lines = {name:road_centerline(points,SCALE) for name,_,points in roads}
    for name,contacts in JUNCTIONS.items():
        points = list(lines[name].coords)
        for index,other in contacts:
            street = lines[other]
            at = street.interpolate(street.project(Point(points[index])))
            points[index] = at.coords[0]
        lines[name] = LineString(points)
    return lines


def district_carriageways():
    return unary_union([Polygon(points) for district in districts() for _,points in district.roads])


def world(p, layout_scale=SCALE):
    return (np.asarray(p) - ORIGIN) * layout_scale

def curve(points, closed=False):
    """Interpolating Hermite spline; short segments limit the adjacent tangents."""
    pts = np.array(points, dtype=float)
    result = []
    for i in range(len(pts) if closed else len(pts)-1):
        a,b = pts[i],pts[(i+1)%len(pts)]
        prev = pts[i-1] if i or closed else a
        after = pts[(i+2)%len(pts)] if closed or i+2<len(pts) else b
        length = np.linalg.norm((b-a)[:2])
        def tangent(v):
            return v * length / max(np.linalg.norm(v[:2]), 1e-6)
        m,n = tangent(b-prev),tangent(after-a)
        t = np.linspace(0,1,max(3,ceil(length/.8)),endpoint=False)[:,None]
        result.extend((2*t**3-3*t**2+1)*a + (t**3-2*t**2+t)*m
                      + (-2*t**3+3*t**2)*b + (t**3-t**2)*n)
    return np.vstack([result,pts[0] if closed else pts[-1]])

def shoreline_survey(coast, ripples=(141,307,617)):
    samples = curve(coast,True)[:-1]
    base = world(samples[:,:2])
    tangent = np.roll(base,-1,axis=0)-np.roll(base,1,axis=0)
    normal = np.column_stack((-tangent[:,1],tangent[:,0]))
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    segment = np.linalg.norm(base-np.roll(base,1,axis=0),axis=1)
    phase = np.cumsum(segment)/sum(segment)*2*np.pi
    long, medium, short = ripples
    bank = base + normal*(12*np.sin(long*phase)+5*np.sin(medium*phase)+2*np.sin(short*phase))[:,None]
    return samples[:,2], bank, normal, phase


def coastal_survey(full_size=True):
    coast = COAST
    if full_size:
        start = COAST.index((153,702,4))+1
        top = COAST.index((1111,238,9))
        bottom = COAST.index((1040,410,6))+1
        coast = COAST[:start] + HARBOR_BANK + COAST[COAST.index((308,694,3)):top] + BEACH_BAY + COAST[bottom:]
        beach_start = coast.index(BEACH_BAY[0])
        coast = [(x,y,d if beach_start <= i < beach_start+len(BEACH_BAY) else min(d,1.3))
                 for i,(x,y,d) in enumerate(coast)]
    depths,bank,normal,phase = shoreline_survey(coast)
    def inset(amount):
        return Polygon(bank + normal*np.asarray(amount)[:,None]).buffer(0).simplify(2)
    land = Polygon(bank).buffer(0).simplify(2)
    if full_size:
        # The two bridge crossings are fixed even though the other shores have
        # changed length (and therefore changed the phase of the shoreline ripples).
        original = Polygon(shoreline_survey(COAST)[1]).buffer(0).simplify(2)
        fixed = unary_union([box(*world((90,775)),*world((128,824))),
                             box(*world((994,110)),*world((1055,167)))])
        land = land.difference(fixed).union(original.intersection(fixed))
    grass = inset(depths*SCALE + 13*np.sin(84*phase)+8*np.sin(173*phase)).intersection(land.buffer(-12))
    shelf = inset(-165-42*np.sin(29*phase)-22*np.sin(57*phase))
    shallows = inset(-72-15*np.sin(51*phase))
    if full_size:
        _, edge, normal, phase = shoreline_survey([(x,y,0) for x,y in STRAND_SANDBANK], (17,37,73))
        bank = Polygon(edge).buffer(0).simplify(2)
        land = land.union(bank)
        shelf = shelf.union(Polygon(edge-normal*(165+28*np.sin(23*phase))[:,None]).buffer(0).simplify(2))
        shallows = shallows.union(Polygon(edge-normal*(72+12*np.sin(19*phase))[:,None]).buffer(0).simplify(2))
    return land, grass, shelf, shallows


def strand_grass(land, grass):
    # Continue the beach along the existing northern and southern banks.
    # Taper into the old sand at both joins, away from the main bathing basin.
    for start, end, widths in (
        (STRAND_NORTH, (1115,223), (32,220,315,255,25)),
        ((993,401), (1006,480), (30,215,310,250,32)),
    ):
        reach = coast_section(land.exterior,start,end)
        grass = grass.difference(strand_ribbon(reach,widths))
    return grass


def southern_beach_apron():
    return unary_union([Polygon(world(curve(bank,True))).simplify(1.5)
                        for bank in (STRAND_SOUTH_APRON, LAGOON_STRAND)])


def contours(full_size=True):
    land,grass,shelf,shallows = coastal_survey(full_size)
    if full_size:
        grass = strand_grass(land,grass)
        apron = southern_beach_apron()
        land = land.union(apron)
        shelf = shelf.union(apron.buffer(166,quad_segs=5))
        shallows = shallows.union(apron.buffer(73,quad_segs=5))
    return land,grass,shelf,shallows


STRAND_NORTH = (1068,146)
LAGOON_MOUTH = (1055.25,482.1)
STRAND_SOUTH = (742,636)


def coast_section(rim, start, end):
    return substring(rim,rim.project(Point(world(start))),rim.project(Point(world(end))))


def strand_ribbon(line, widths):
    # Join neighboring cross-sections, so width varies along the surveyed curve.
    count = max(2,ceil(line.length/80))
    distances = np.linspace(0,line.length,count+1)
    radii = np.interp(distances,np.linspace(0,line.length,len(widths)),widths)
    caps = [line.interpolate(d).buffer(w,quad_segs=4) for d,w in zip(distances,radii)]
    return unary_union([a.union(b).convex_hull for a,b in zip(caps,caps[1:])]).simplify(2)


def strand_waterline_walk(land):
    # Follow the dry side of the real coast around the point and back into the cove.
    rim = land.buffer(-40, quad_segs=3).exterior
    walk = coast_section(rim,STRAND_NORTH,STRAND_SOUTH).simplify(1.5)
    if walk.distance(Point(world((1136,302)))) > 2*SCALE:
        raise ValueError('The strand walk must go around the eastern headland')
    return walk


def polygons(geometry):
    if geometry.is_empty or geometry.area == 0:
        return
    if geometry.geom_type != 'Polygon':
        for part in geometry.geoms:
            yield from polygons(part)
    elif geometry.interiors:
        # Polygon2D accepts simple outlines. Split rings without introducing a seam.
        y = Polygon(geometry.interiors[0]).representative_point().y
        x0,_,x1,_ = geometry.bounds
        for part in split(geometry,LineString([(x0-1,y),(x1+1,y)])).geoms:
            yield from polygons(part)
    elif geometry.area > 1:
        yield geometry

def coords(points):
    return ', '.join(f'{v:.1f}'.removesuffix('.0') for point in points for v in point)

def colour(hexcode):
    rgb = bytes.fromhex(hexcode)
    return 'Color(' + ', '.join(f'{c/255:.5f}' for c in rgb) + ', 1)'

def read_buildings(godot, game):
    with TemporaryDirectory() as directory:
        output = Path(directory) / 'footprints.json'
        subprocess.run([godot, '--headless', '--path', str(ROOT.parents[1]), '-s',
                        'res://world/main_island/chart_buildings.gd', '--', game, str(output)],
                       check=True, timeout=60)
        return json.loads(output.read_text())


@dataclass
class Bridge:
    prefix: str
    span: LineString
    abutment: np.ndarray
    direction: np.ndarray

    @property
    def across(self):
        return np.array([-self.direction[1], self.direction[0]])

    @property
    def gate(self):
        return self.abutment - self.direction * 43


def coastal_bridge(prefix, approach, land, layout_scale):
    mouth = world(approach[-1], layout_scale)
    tangent = mouth - world(approach[-2], layout_scale)
    direction = tangent / np.linalg.norm(tangent)
    ray = LineString([mouth, mouth + direction * 48 * layout_scale])
    shore = ray.intersection(land.boundary)
    if shore.geom_type != 'Point' or shore.is_empty:
        raise ValueError(f'Expected a single shoreline crossing at {approach[-1]}')
    abutment = np.array(shore.coords[0])
    span = LineString([abutment, abutment + direction * (5900 * layout_scale / SCALE)])
    return Bridge(prefix, span, abutment, direction)


def southwest_connection(land, layout_scale):
    bridge = coastal_bridge('Southwest', SOUTHWEST_APPROACH, land, layout_scale)
    road = road_centerline(SOUTHWEST_APPROACH, layout_scale)
    return LineString([*road.coords, bridge.abutment]), bridge


def draw_bridge_deck(bridge, half_width, surface):
    deck = bridge.span.buffer(half_width + 15, cap_style='flat')
    for i, distance in enumerate(np.arange(96, bridge.span.length, 275)):
        center = bridge.abutment + bridge.direction * distance
        offset = bridge.across * (half_width + 24)
        pier = LineString([center-offset, center+offset]).buffer(7, cap_style='flat')
        surface(f'{bridge.prefix}PierShadow{i}_', Polygon(np.asarray(pier.exterior.coords)+[11,21]), '549c9d')
        surface(f'{bridge.prefix}Pier{i}_', pier, '819590')
    surface(bridge.prefix+'DeckShadow', Polygon(np.asarray(deck.exterior.coords)+[9,15]), '488a95')
    surface(bridge.prefix+'Deck', deck, 'a8aba3')


def draw_bridge_rails(bridge, half_width, surface):
    for i, distance in enumerate(np.arange(0, bridge.span.length, 275)):
        center = bridge.abutment + bridge.direction * distance
        offset = bridge.across * (half_width + 6)
        seam = LineString([center-offset, center+offset])
        surface(f'{bridge.prefix}DeckJoint{i}_', seam.buffer(1, cap_style='flat'), '798d96')
    for side in (-1, 1):
        rail = bridge.span.offset_curve(side * (half_width + 11))
        surface(f'{bridge.prefix}Parapet{side+1}', rail.buffer(4, cap_style='flat'), '788989')
        surface(f'{bridge.prefix}Cap{side+1}', rail.buffer(2, cap_style='flat'), 'e0dfce')


def close_bridge(scene, bridge, half_width):
    # The solid span starts at the row of concrete blocks and covers both parapets.
    name = bridge.prefix + 'ClosedBridge'
    blocked = LineString([bridge.gate, bridge.span.coords[-1]]).buffer(half_width + 19, cap_style='flat')
    scene.extend([f'[node name="{name}" type="StaticBody2D" parent="."]', '',
                  f'[node name="Span" type="CollisionPolygon2D" parent="{name}"]',
                  f'polygon = PackedVector2Array({coords(blocked.exterior.coords[:-1])})', ''])
    extent = half_width + 9
    # Step the striped faces closer together on a mostly north/south closure.
    spacing = 18 if abs(bridge.across[1]) > abs(bridge.across[0]) else 30
    count = ceil(2 * extent / spacing) + 1
    for i, t in enumerate(np.linspace(-extent, extent, count)):
        pos = bridge.gate + bridge.across*t - bridge.direction*2
        scene.extend([f'[node name="Barrier{i+1}" parent="{name}" instance=ExtResource("block")]',
                      f'position = Vector2({coords([pos])})', ''])


def draw_minimap(land, grass, shelf, paths, widths, bridges, ocean, units_per_hud_pixel,
                 output, buildings, forecourts=()):
    # Rasterize from the world contours at the default 4× window density.
    x0, y0, x1, y1 = ocean.bounds
    width = ceil((x1-x0)*4/units_per_hud_pixel)
    units_per_pixel = (x1-x0)/width
    height = ceil((y1-y0)/units_per_pixel)
    image = Image.new("RGB", (width, height), "#508f99")
    draw = ImageDraw.Draw(image)
    origin = np.array([x0, y0])

    def texels(points):
        pixels = np.rint((np.asarray(points)-origin)/units_per_pixel).astype(int)
        return [tuple(point) for point in pixels]

    for shape, color in [(shelf, "#83bbb4"), (land, "#e8cfa5"), (grass, "#9eb58f")]:
        for part in polygons(shape):
            draw.polygon(texels(part.exterior.coords), fill=color)

    # Project the surveyed footprint at the same scale as the streets. Pillow
    # includes the terminal pixel, while the right and bottom bounds are exclusive.
    for bounds in buildings:
        (left, top), (right, bottom) = texels(np.reshape(bounds, (2, 2)))
        if right > left and bottom > top:
            draw.rectangle((left, top, right - 1, bottom - 1), fill="#987e6c")

    # Public paving and roads stay visible wherever map pixels coincide.
    for outline, color in forecourts:
        points = texels(outline)
        draw.polygon(points, fill=color)

    # Widen small roads slightly so both the junctions and verges survive HUD sampling.
    for outline in (True, False):
        for line, road_width in zip(paths, widths):
            ink = "#5c6963" if outline else "#fff0d2"
            pixels = round(road_width/units_per_pixel) + (4 if outline else 0)
            points = texels(line.coords)
            draw.line(points, fill=ink, width=pixels, joint="curve")
    closure_offset = widths[0] + 12
    for bridge in bridges:
        offset = bridge.across * closure_offset
        closure = texels([bridge.gate-offset, bridge.gate+offset])
        draw.line(closure, fill="#624b42", width=10)
        draw.line(closure, fill="#dd8b66", width=5)
    image.save(output, optimize=True)


DOCK_DECKS = json.loads((ROOT.parents[1]/'street_props/marina/coastal_decks.json').read_text())


def dock_footprint(kind, x, y):
    return unary_union([box(x+l, y+t, x+r, y+b) for l,t,r,b in DOCK_DECKS[kind]])


def marina_dock(land):
    # The left-facing skiff scene has a 169 px deck. Its inland planks overlap
    # the bank, its ladder is at the west end, and the deck sits 8 px above water.
    y = world((221.5,719))[1]
    cut = LineString([world((216,719)),world((228,719))]).intersection(land.boundary)
    if cut.geom_type != 'Point':
        raise ValueError('No single west bank at the marina landing')
    x = round(cut.x)-91
    return np.array([x,y]), dock_footprint('SmallBoatDock', x, y)


# Shore survey hints, snapped to the actual full-size coastline at bake time.
# The older skiff berth is drawn about its center; the new plans start at shore.
COASTAL_LANDINGS = [
    ('HeadlandFishingPier', 'AnglingPier', (1124.8,265.3)),
    ('MangroveFishingPier', 'AnglingPier', (738,647)),
    ('HarborNetLanding', 'NetWharf', (308,694)),
    ('BayNetLanding', 'NetWharf', (479,633)),
    ('BathingBeachLaunch', 'PaddleFloat', (1051,410)),
    ('SouthIslandLaunch', 'PaddleFloat', (370,855)),
    ('LagoonLaunch', 'PaddleFloat', (891,564)),
    ('WestCoveMooring', 'SmallBoatDock', (813.25,245.4)),
    ('WestHarborMooring', 'SmallBoatDock', (106,747.3)),
]


def coastal_landings(land):
    shore = land.exterior
    for name, kind, site in COASTAL_LANDINGS:
        bank = shore.interpolate(shore.project(Point(world(site))))
        x, y = round(bank.x), round(bank.y)
        facing = None
        if kind == 'SmallBoatDock':
            x -= 91
            facing = 2
        deck = dock_footprint(kind, x, y)
        if deck.intersection(land).area < 200 or deck.difference(land).area < deck.area / 2:
            raise ValueError(f'{name} needs an onshore entrance and an offshore berth')
        yield name, kind, (x,y), facing, deck


def build(scene_path, layout_scale, units_per_hud_pixel, buildings, parcel_chart=(), car_start=None):
    ratio = layout_scale / SCALE
    scene = ['[gd_scene format=3]', '',
        '[ext_resource type="Shader" path="res://world/main_island/ground.gdshader" id="ground"]',
        '[ext_resource type="Script" path="res://world/main_island/road_paint.gd" id="paint"]',
        '[ext_resource type="PackedScene" path="res://street_props/bridge/ClosureBlock.tscn" id="block"]','',
        '[sub_resource type="ShaderMaterial" id="Surface"]','shader = ExtResource("ground")','',
        '[node name="MainIsland" type="Node2D"]','texture_filter = 1','',
        '[node name="Ground" type="Node2D" parent="."]','material = SubResource("Surface")','']
    # Interior atlas cells are fully opaque. Keep the surveyed coast and road polygons
    # for the outlines, and tile their interiors in native pixels.
    terrain = {
        'Grass': ('lawn', 0, 6, 3, 'ffffff'),
        'Sand': ('dry_sand', 0, 4, 4, 'ffffff'),
        'WetSand': ('wet_sand', 0, 4, 4, 'ffffff'),
        'Ocean': ('water', 0, 5, 4, 'ffffff'),
        'Shoal': ('water', 0, 7, 4, 'ffffff'),
        'Asphalt': ('coastal_streets', 13, 5, 1, 'ffffff'),
        'LaneSurface': ('coastal_streets', 8, 2, 1, 'e8d8be'),
    } if layout_scale == SCALE else {}
    if terrain:
        resources = ['[ext_resource type="Shader" path="res://world/main_island/frontage_paving.gdshader" id="tile"]',
                     '[ext_resource type="Shader" path="res://vegetation/st_augustine_grass/turf.gdshader" id="turf"]',
                     '[ext_resource type="Texture2D" path="res://vegetation/st_augustine_grass/runners.png" id="runners"]',
                     '[ext_resource type="Texture2D" path="res://vegetation/common_yarrow/turf.png" id="common_yarrow"]',
                     '[ext_resource type="Texture2D" path="res://vegetation/white_clover/turf.png" id="white_clover"]',
                     '[ext_resource type="Texture2D" path="res://vegetation/bermuda_grass/turf.png" id="bermuda_grass"]',
                     '[ext_resource type="Shader" path="res://world/main_island/windblown_sand.gdshader" id="wind"]',
                     '[ext_resource type="Shader" path="res://world/main_island/beach_swash.gdshader" id="swash"]',
                     '[ext_resource type="Shader" path="res://world/main_island/coastal_margin.gdshader" id="margin"]',
                     '[ext_resource type="PackedScene" path="res://street_props/beach_life/IntertidalFloor.tscn" id="intertidal_floor"]',
                     '[ext_resource type="Script" path="res://world/main_island/beach_tide.gd" id="tide_clock"]']
        for texture in sorted({t[0] for t in terrain.values()}):
            resources.append(f'[ext_resource type="Texture2D" path="res://ground/{texture}.png" id="{texture}"]')
        scene[2:2] = resources
        index = scene.index('[node name="MainIsland" type="Node2D"]')
        materials = ['[sub_resource type="ShaderMaterial" id="WindSand"]','shader = ExtResource("wind")','',
                     '[sub_resource type="ShaderMaterial" id="CoastalMargin"]','shader = ExtResource("margin")','']
        for key, (_, x, y, variants, _) in terrain.items():
            materials.extend([f'[sub_resource type="ShaderMaterial" id="Tile{key}"]',
                              *(['shader = ExtResource("turf")',
                                 *(f'shader_parameter/{name} = ExtResource("{name}")'
                                   for name in ('runners', 'common_yarrow', 'white_clover', 'bermuda_grass'))]
                                if key == 'Grass' else ['shader = ExtResource("tile")']),
                              f'shader_parameter/tile_origin = Vector2({32*x}, {32*y})',
                              f'shader_parameter/variants = {variants}.0',''])
        scene[index:index] = materials

    def surface(name, geom, hexcode):
        for i,part in enumerate(polygons(geom)):
            scene.extend([f'[node name="{name}{i or ""}" type="Polygon2D" parent="Ground"]',
                *([f'material = SubResource("Tile{name}")',f'texture = ExtResource("{terrain[name][0]}")',
                   f'color = {colour(terrain[name][4])}'] if name in terrain else
                  ['use_parent_material = true',f'color = {colour(hexcode)}']),
                f'polygon = PackedVector2Array({coords(part.exterior.coords[:-1])})',''])
    def margin(name, shape, width, midtone):
        if not terrain:
            return
        boundary = shape.boundary
        for i,ring in enumerate(getattr(boundary,'geoms',[boundary])):
            scene.extend([f'[node name="{name}{i}" type="Line2D" parent="Ground"]',
                          'material = SubResource("CoastalMargin")','texture_mode = 2','closed = true',
                          f'width = {width}.0',f'default_color = {colour(midtone)}',
                          f'points = PackedVector2Array({coords(ring.coords[:-1])})',''])

    land, grass, shelf, shallows = contours(layout_scale == SCALE)
    if ratio != 1:
        land, grass, shelf, shallows = (scale_geometry(shape, ratio, ratio, origin=(0, 0))
                                       for shape in (land, grass, shelf, shallows))
        # A strip of level ground behind the Rio keeps the auditorium and rear exits on land.
        cinema_bank = Polygon([(-978,682),(-955,622),(-930,589),(-763,589),
                               (-728,611),(-703,666),(-735,715),(-957,726)]).buffer(9)
        # Level ground north of the commercial district fits all three views of the gas station.
        review_point = Polygon([(-2008,-739),(-1956,-1114),(-1844,-1268),
                                (-1726,-1326),(-1368,-1330),(-1180,-1276),
                                (-1112,-1170),(-1086,-730)]).buffer(22)
        quay = commercial_headland().union(cinema_bank).union(review_point)
        land = land.union(quay)
        grass = grass.union(quay.buffer(-13))
        shelf = shelf.union(quay.buffer(26))
        shallows = shallows.union(quay.buffer(12))
    x0,y0,x1,y1 = BOUNDS
    ocean = box(*world((x0,y0),layout_scale),*world((x1,y1),layout_scale))
    surface('Ocean',ocean,'489eac')
    surface('Shelf',shelf,'60b6b8')
    margin('OuterSoundings',shelf,42,'54aab2')
    surface('Shoal',shallows,'7dcfc2')
    margin('InnerSoundings',shallows,32,'6ec3bd')
    surface('Swash',land.buffer(5),'d9ebd6')
    surface('WetSand',land,'d9b899')
    compact = layout_scale < SCALE
    dry = land.buffer(-24)
    if not compact:
        tide = coast_section(land.exterior,STRAND_NORTH,STRAND_SOUTH)
        index = scene.index('[node name="MainIsland" type="Node2D"]')
        scene[index:index] = ['[sub_resource type="ShaderMaterial" id="BeachSwash"]', 'resource_local_to_scene = true',
                              'shader = ExtResource("swash")',
                              f'shader_parameter/shore_length = {tide.length:.2f}', '']
        # Keep the wet band aligned with the existing intertidal art on the
        # bathing shore. The broad lagoon coves have their own tidal widths.
        mouth = tide.project(Point(world(LAGOON_MOUTH)))
        bathing = strand_ribbon(substring(tide,0,mouth),(24,52,76,42,96,60,112,70,52,88,37,24))
        lagoon = strand_ribbon(substring(tide,mouth,tide.length),(24,64,94,47,80,108,63,40,24))
        dry = dry.difference(bathing.union(lagoon))
    surface('Sand',dry,'efd6b1')
    margin('DryingSand',dry,12,'e4c7a4')
    if not compact:
        exposed = Polygon(world(STRAND_SANDBANK)).union(southern_beach_apron()).union(tide.buffer(450))
        for i,part in enumerate(polygons(dry.difference(grass).intersection(exposed))):
            scene.extend([f'[node name="SandRelief{i}" type="Polygon2D" parent="Ground"]',
                          'material = SubResource("WindSand")',
                          f'polygon = PackedVector2Array({coords(part.exterior.coords[:-1])})',''])
        scene.extend(['[node name="IntertidalFloor" parent="Ground" instance=ExtResource("intertidal_floor")]','',
                      '[node name="BeachSwash" type="Line2D" parent="Ground" groups=["beach_tide"]]',
                      'script = ExtResource("tide_clock")', 'material = SubResource("BeachSwash")', 'width = 112.0',
                      'texture_mode = 2', f'points = PackedVector2Array({coords(tide.coords)})', ''])
    surface('DuneEdge',grass.buffer(3),'b9bc91')
    surface('Grass',grass,'abcd9e')
    margin('DuneRoots',grass,10,'b8c397')

    roads = [ROADS[0], *STREETS] if layout_scale == SCALE else ROADS
    paths = list(main_street_lines().values()) if layout_scale == SCALE else [road_centerline(p,layout_scale) for _,_,p in roads]
    widths = [w for _,w,_ in roads]
    if compact:
        # Single shared carriageways on short links, two lanes on the longer roads.
        widths = [80 if w >= 87 else 60 for w in widths]
        widths[0] = 112
        for name, width, points in COMMERCIAL_STREETS:
            survey = np.asarray(points) / layout_scale + ORIGIN
            roads = [*roads, (name, width, survey)]
            paths.append(road_centerline(survey, layout_scale))
            widths.append(width)
    highway_half = widths[0]/2
    shoulder = 3 if compact else 5
    northeast = coastal_bridge('', ROADS[0][2], land, layout_scale)
    approach, southwest = southwest_connection(land, layout_scale)
    bridges = [northeast, southwest]
    paths[0] = LineString([*paths[0].coords, northeast.abutment])
    paths.append(approach)
    widths.append(widths[0])
    street_count = len(paths)
    for bridge in bridges:
        paths.append(bridge.span)
        widths.append(widths[0])

    highway_sections = {0, *range(street_count - 1, len(paths))}

    courts = Polygon() if compact else district_carriageways()

    def paving(extra):
        areas = [line.buffer(w/2+extra,quad_segs=8,
                             cap_style='round' if not compact and i<street_count else 'flat')
                 for i,(line,w) in enumerate(zip(paths,widths))]
        if not courts.is_empty:
            areas.append(courts.buffer(extra,quad_segs=4) if extra else courts)
        return unary_union(areas).simplify(.4)
    for bridge in bridges:
        draw_bridge_deck(bridge, highway_half, surface)
    surface('Shoulder',paving(shoulder),'c6baa5')
    surface('RoadEdge',paving(1.5),'718593')
    surface('Asphalt',paving(0),'91a2af')
    # Small access lanes are unmarked, with warmer paving between their shoulders.
    lanes = [line.buffer(w/2,cap_style='flat') for line,w in zip(paths,widths) if w <= ACCESS_LANE_MAX_WIDTH and not compact]
    if lanes:
        major = unary_union([line.buffer(w/2,cap_style='flat') for line,w in zip(paths,widths) if w > ACCESS_LANE_MAX_WIDTH])
        surface('LaneSurface',unary_union(lanes).difference(major),'a7a498')
    for bridge in bridges:
        draw_bridge_rails(bridge, highway_half, surface)

    paint = {'Median':[], 'Lane':[], 'Edge':[]}
    for i,(line,w) in enumerate(zip(paths,widths)):
        # At joins, trim every stripe to the other road's actual paving footprint.
        others = unary_union([l.buffer(ow/2+shoulder) for k,(l,ow) in enumerate(zip(paths,widths))
                              if k!=i and l.intersects(line.buffer(w)) and not (i in highway_sections and k in highway_sections)])
        if not courts.is_empty:
            others = others.union(courts.buffer(14))
        def stripe(offset, kind, dashed=False):
            visible = line.offset_curve(offset).difference(others)
            parts = list(visible.geoms) if visible.geom_type=='MultiLineString' else [visible]
            for part in parts:
                if part.is_empty:
                    continue
                if dashed:
                    for start in np.arange(0,part.length,64):
                        end = min(start+27,part.length)
                        paint[kind].extend([part.interpolate(start).coords[0],part.interpolate(end).coords[0]])
                else:
                    pts = list(part.coords)
                    for a,b in zip(pts,pts[1:]):
                        paint[kind].extend((a,b))
        if i in highway_sections:
            for sign in [-1,1]:
                stripe(sign*HIGHWAY_MEDIAN_OFFSET,'Median')
                if not compact:
                    stripe(sign*w/4,'Lane',True)
                stripe(sign*(highway_half-(6 if compact else HIGHWAY_EDGE_INSET)),'Edge')
        elif (not compact and roads[i][0] in MARKED_STREETS) or (compact and w >= 80):
            stripe(0,'Median',True)
    scene.extend(['[node name="RoadPaint" type="Node2D" parent="."]','script = ExtResource("paint")'])
    for key,pts in paint.items():
        scene.append(f'{key.lower()} = PackedVector2Array({coords(pts)})')
    dock_decks = [] if compact else [deck for *_,deck in coastal_landings(land)]
    walkable = land if compact else unary_union([
        land, marina_dock(land)[1], box(*deck_on_map(GANGWAY)), box(*deck_on_map(PONTOON)), *dock_decks
    ])
    coast = list(walkable.exterior.coords)
    scene.extend(['','[node name="Waterline" type="StaticBody2D" parent="."]','visible = false',''])
    if compact:
        scene.extend(['[node name="Coast" type="CollisionPolygon2D" parent="Waterline"]','build_mode = 1',
                      f'polygon = PackedVector2Array({coords(coast[:-1])})',''])
    else:
        # Short open chains give each section of coast a local physics bounding box.
        # Adjacent chains share their endpoint, including at the ferry and beach.
        shapes = []
        for i in range(0,len(coast)-1,24):
            chain = coast[i:i+25]
            segments = [point for pair in zip(chain,chain[1:]) for point in pair]
            key = f'Coast{i//24}'
            shapes.extend([f'[sub_resource type="ConcavePolygonShape2D" id="{key}"]',
                           f'segments = PackedVector2Array({coords(segments)})',''])
            scene.extend([f'[node name="{key}" type="CollisionShape2D" parent="Waterline"]',
                          f'shape = SubResource("{key}")',''])
        index = scene.index('[node name="MainIsland" type="Node2D"]')
        scene[index:index] = shapes
    for bridge in bridges:
        close_bridge(scene, bridge, highway_half)
    if compact:
        # The post-office parking strip opens onto the north side of the highway.
        car_start = np.array([-1597,1110])
        player_offset = np.array([-17,-20])
    else:
        # Park at the bakery on the north curb, facing west with the storefront at the player's back.
        if car_start is None:
            car_start = world(BAKERY_PARKING,layout_scale) - [0,highway_half+26]
        car_start = np.asarray(car_start)
        player_offset = np.array([0,-26])
    for name,point in [('CarStart',car_start), ('PlayerStart',car_start+player_offset)]:
        scene.extend([f'[node name="{name}" type="Marker2D" parent="."]',f'position = Vector2({coords([point])})',''])
    for i,line in enumerate(paths[:street_count]):
        if not land.buffer(1).covers(line):
            name = roads[i][0] if i < len(roads) else 'Southwest approach'
            raise ValueError(f'{name} leaves island by {line.difference(land).length:.0f} px')
    chart_decks = [(deck.exterior.coords, "#b9a384") for deck in dock_decks]
    draw_minimap(land, grass, shelf, paths, widths, bridges, ocean,
                 units_per_hud_pixel, scene_path.with_name("minimap.png"), buildings,
                 [*chart_surfaces(), *parcel_chart, *chart_decks] if not compact else ())
    scene_path.write_text('\n'.join(scene)+'\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default='godot', help='Godot executable for reading placed buildings')
    parser.add_argument('--test-island', action='store_true', help='Also rebuild the compact island')
    args = parser.parse_args()
    from build_commercial import write as write_districts
    from build_neighborhoods import build_frontages, write_overview
    write_districts()
    from build_surface_joins import build_joins
    from build_traffic_lanes import bake as bake_traffic
    bake_traffic()
    layout = build_frontages(args.godot, bake_joins=False)
    build(ROOT/'MainIsland.tscn', SCALE, 80, read_buildings(args.godot, 'res://world/main_island/FullIsland.tscn'), layout.parcel_chart, layout.car_start)
    build_joins()
    write_overview(layout.lots, layout.models)
    if args.test_island:
        build(ROOT.parent/'test_island'/'SmallIsland.tscn', SCALE/8, 20,
          read_buildings(args.godot, 'res://world/test_island/SmallIslandTest.tscn'))
