"""Build the full-size island's street frontages. Run after importing the project:
python build_neighborhoods.py --godot /path/to/godot  (same Python dependencies as build_map.py).
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union
from shapely.prepared import prep

from build_map import (BOUNDS, ROADS, ROOT, SCALE, colour, coastal_survey, strand_grass, southern_beach_apron,
                       coords, polygons, coastal_bridge, main_street_lines, district_carriageways, southwest_connection, world)
from PIL import Image, ImageDraw, ImageFont
from build_scenery import build_scenery, CROSSINGS
from build_pedestrian_routes import bake_walkways
from build_interiors import existing_courts
from customs_frontages import fit_branches
from build_commercial import districts
from island_blocks import FURNITURE_STRIP, CLEAR_WALK, WALK_EDGE, STREETS, OUTER_STREETS, STREET_PROFILES, TENANCIES, HIGH_STREET, PARKING, GREENS, BEACH_COURTS, PUBLIC_PARCELS, BAY_WALKS, BAY_CLEARINGS

DIRECTION = {'S': (0, 1), 'W': (-1, 0), 'E': (1, 0), 'N': (0, -1)}
EAST_SIDE = {'AutoRepair', 'CountySheriff', 'FireRescue', 'GasStation', 'LifeguardTower', 'SouvenirShop'}
HOMES = {'ConchCottage', 'CarportBungalow', 'MobileHome', 'CourtyardApartments'}
# Surveyed entrances keep the larger branches clear of neighboring homes and the ring road.
SAVINGS_ADDRESSES = {'BluffLane': (473,-1102), 'SaltmeadowRoad': (-9976,11277),
                     'Highway': (8905,-6945)}
SAVINGS_SCENES = {"BluffLane": "BluffSavingsFront", "Highway": "HighwaySavingsFront",
                  "SaltmeadowRoad": "CoveSavingsFront"}
RETAIL_FRONTAGES = [
    ('CivicRoad', 'OrlaGold', (-38, 5135), 0),
    ('PalmBeachLane', 'MorrowTrinkets', (12567, -8513), 11),
    ('SaltmeadowRoad', 'MagpieSilver', (-7510, 10714), -70),
]

SAND_BUILDINGS = {'BeachSnackKiosk', 'BeachPicnicPavilion', 'LifeguardTower', 'BeachBathhouse'}

# Distinctive destinations serve a catchment. Compact homes and attached shops
# can repeat along a street; a boatyard, post office or bathhouse has a specific site.
DESTINATIONS = {
    'OldChapel':1, 'PalmNursery':1, 'MarinaOffice':1, 'HarborIcePlant':1,
    'DockFishMarket':2, 'BeachBathhouse':1, 'DecoBeachHotel':1, 'IslandPostOffice':2,
    'CommunityClinic':2, 'IslandBusStation':2, 'CoastalBarbershop':3, 'BikeRental':3,
    'KayakRental':2, 'BeachSnackKiosk':3, 'BeachPicnicPavilion':2, 'SurfShop':3,
    'CornerBooks':2, 'ProduceMarket':2, 'CubanBakery':3, 'SouvenirShop':3, 'Motel':3, 'AutoRepair':2,
}
HOUSING = {
    'quay': 'ConchCottage HardwareFlats CarportBungalow',
    'oldtown': 'HardwareFlats ShopfrontFlats CourtyardApartments',
    'gardens': 'ConchCottage MobileHome CarportBungalow',
    'marsh': 'MobileHome ConchCottage CarportBungalow',
    'center': 'ShopfrontFlats UrbanTownhouses CourtyardRentals',
    'civic': 'UrbanTownhouses ShopfrontFlats CourtyardApartments',
    'grove': 'CarportBungalow CourtyardApartments MobileHome',
    'strand': 'ConchCottage ShopfrontFlats CourtyardRentals',
    'cape': 'CarportBungalow ConchCottage CourtyardApartments',
}

# Interior overrides for individually placed street addresses.
AREA_INTERIORS = {
    ("SaltmeadowRoad", "BayPantry"): "bay_pantry/interior/BayPantryInterior",
    ("BayGardens", "ProduceMarket"): "produce_market/interior/GroveInterior",
    ("CitrusRoad", "GullBurger"): "gull_burger/interior/GullBurgerInterior",
    ("HarborRoad", "RedRoost"): "red_roost/interior/RedRoostInterior",
    ("MarketCross", "CubanBakery"): "cuban_bakery/interior/LaMigaInterior",
}
# Placement coordinates keep each interior with its street address when more lots are added.
BRANCH_INTERIORS = {
    ("BayGardens", "BayPantry", (-4894, 7328)): "bay_pantry/interior/garden/GardenPantry",
    ("CollegeDrive", "BayPantry", (3136, 956)): "bay_pantry/interior/college/CollegePantry",
    ("HarborRoad", "BayPantry", (-15198, 9169)): "bay_pantry/interior/harbor/HarborPantry",
    ("HeadlandRoad", "BayPantry", (6469, -8910)): "bay_pantry/interior/beach/BeachPantry",
    ("Highway", "BayPantry", (8515, -8266)): "bay_pantry/interior/highway/HighwayPantry",
    ("NorthGardens", "BayPantry", (757, 179)): "bay_pantry/interior/garden/GardenPantry",
    ("PalmBeachLane", "BayPantry", (12705, -8441)): "bay_pantry/interior/beach/BeachPantry",
    ("SouthBankRoad", "BayPantry", (-4385, 9575)): "bay_pantry/interior/south_bank/SouthBankPantry",
    ("ExchangeStreet", "CornerMart", (-2209, 3788)): "corner_mart/interior/exchange/ExchangeMart",
    ("ExchangeStreet", "CubanBakery", (-1271, 3781)): "cuban_bakery/interior/exchange/ExchangeBakery",
    ("MarketHighStreet", "Diner", (-11989, 9700)): "diner/interior/market/MarketDiner",
    ("MarketHighStreet", "Diner", (-8814, 9178)): "diner/interior/market/MarketDiner",
    ("BeachHighStreet", "GullBurger", (8264, -5231)): "gull_burger/interior/windward/WindwardGull",
    ("HeadlandRoad", "GullBurger", (5697, -7123)): "gull_burger/interior/windward/WindwardGull",
    ("Highway", "GullBurger", (7468, -1247)): "gull_burger/interior/highway/HighwayGull",
    ("WindwardRoad", "GullBurger", (13263, -9844)): "gull_burger/interior/windward/WindwardGull",
    ("MarketHighStreet", "MarlinLiquors", (-10098, 9175)): "marlin_liquors/interior/market/MarketMarlin",
    ("DuneCoffeeCourt", "PalmPress", (15018, -6480)): "palm_press/interior/dunes/DunePalm",
    ("CitrusRoad", "ProduceMarket", (-7008, 6305)): "produce_market/interior/citrus_road/CitrusRoadGrove",
    ("MarketHighStreet", "ProduceMarket", (-9349, 9661)): "produce_market/interior/wholesale/WholesaleGrove",
    ("BayTerrace", "RedRoost", (5067, -1661)): "red_roost/interior/boardwalk/BoardwalkRoost",
    ("BeachHighStreet", "RedRoost", (8868, -6690)): "red_roost/interior/boardwalk/BoardwalkRoost",
    ("BeachStreet", "RedRoost", (11990, -6283)): "red_roost/interior/boardwalk/BoardwalkRoost",
    ("CollegeDrive", "RedRoost", (2082, 1599)): "red_roost/interior/college/CollegeRoost",
    ("CollegeDrive", "RedRoost", (3143, 1110)): "red_roost/interior/college/CollegeRoost",
    ("InletRoad", "SloopTavern", (-174, -2118)): "sloop_tavern/interior/inlet/InletSloop",
    ("EsplanadeDining", "TideTerrace", (11936, -2592)): "tide_terrace/interior/esplanade/EsplanadeTerrace",
    ("BayGardens", "WalkupCoffee", (-7944, 8394)): "walkup_coffee/interior/garden/GardenCopper",
    ("EsplanadeCoffee", "WalkupCoffee", (11424, -2848)): "walkup_coffee/interior/esplanade/PromenadeCopper",
}

# Actual facade swatches in the native atlases. Glass, linework and signage retain their ink.
PAINT = {
    'BayPantry': ('97b6a9','638881'),
    'RedRoost': ('c6b9a5','b25951'), 'GullBurger': ('ce8873','b96553'),
    'CoveSavings': ('e0ceb1','c4b49c'), 'Dayshift': ('b5b5ac','7f959a'),
    'WalkupCoffee': ('e4c38d','cea063'),
    'ConchCottage': ('adc4ac','7f9c8d'), 'CarportBungalow': ('d8c8b0','bcae9c'),
    'MobileHome': ('80a69b','658b84'), 'CourtyardApartments': ('e5c9a2','c8b293'),
    'CanalVilla': ('e5dfca','c7bfac'), 'CanalStiltHouse': ('a3c9bd','85ada5'),
    'CommunityClinic': ('ce8971','e5aa8e'), 'IslandPostOffice': ('e5c8ab','dba98e'),
    'CubanBakery': ('d99886','e9ac97'), 'BikeRental': ('b7b2bf','9893a4'),
    'HardwareFlats': ('acbabc','92a1a1'), 'ShopRow': ('65887c','94b1a1'),
    'Motel': ('e3b29c','d79b88'), 'Laundromat': ('b0c3b4','8ea99c'),
    'CoastalBarbershop': ('c48b73','936c5c'), 'BeachSnackKiosk': ('86aa99','a9bbaa'),
    'SurfShop': ('8eaca3','d09279'), 'DockFishMarket': ('a6c3ae','779d8e'),
    'Diner': ('bf6957','dc9176'), 'AutoRepair': ('ebd5ad','bca68a'),
    'GasStation': ('d98672','efad8c'), 'FireRescue': ('e6c9a5','c4a98e'),
    'BoatRepairShed': ('9badad','c3cfca'), 'BeachPicnicPavilion': ('809e8b','a4b6a0'),
    'IslandBusStation': ('eee0c2','ce927a'), 'KayakRental': ('708f83','93b5a3'),
    'SouvenirShop': ('ecd4a8','fff0cd'), 'ProduceMarket': ('e4c99e','cbb18c'),
}
# Optional paint number on a surveyed address, 1–3 in HUES. Unspecified branches keep their brand palette.
BRANCH_PAINT = {
    'MarlinLiquors': ('c6b9a5','8d9da2'), 'LumaSalon': ('c6b9a5','baaa9c'),
    'CoralCorner': ('e6ceb0','c6b9a5'), 'UpstairsGym': ('91a297','899e8e'),
    'SloopTavern': ('958491','7b7480'),
}
HUES = [('d7a993','b88776'), ('a5babc','819b9c'), ('dac69b','baa47f')]

# x offset along a front elevation and width of its approach, before turning the lot.
ENTRY = {'MobileHome': (65,26), 'CarportBungalow': (78,84), 'ConchCottage': (0,33),
         'CoralCorner': (36,42), 'UpstairsGym': (-30,48),
         'BayPantry': (39,42), 'GullBurger': (34,50), 'RedRoost': (-55,44), 'PalmPress': (-41,46),
         'BayviewHospital': (1,186), 'PixelPier': (-45,36), 'HeronPutt': (-71,35),
         'EightBall': (27,36), 'SloopTavern': (-33,34), 'HeadlandRange': (29,36),
         'SideBRecords': (26,38), 'BrassBallPawn': (31,40), 'CoveSavings': (-34,40),
         'ApexCustoms': (4,176), 'RidgeArms': (37,40), 'PhaseElectronics': (44,46),
         'LumaSalon': (-48,40), 'Reworn': (-15,36), 'Dayshift': (-48,42), 'MarlinLiquors': (23,50),
         'CanalStiltHouse': (96,30), 'CanalVilla': (28,56), 'GasStation': (43,95),
         'AutoRepair': (15,120), 'FireRescue': (28,96), 'CourtyardApartments': (0,64)}
TILES = {'walk': ('sidewalk',0,0,'d9cdbb'), 'deck': ('boardwalk',0,0,'e0cfaf'),
         'yard': ('city_sidewalk',0,192,'c5bcb0'), 'parking': ('coastal_streets',416,160,'eff4ed')}


@dataclass
class Street:
    line: LineString
    width: float


@dataclass
class ParkingBay:
    block: str
    curb: tuple
    vertical: bool
    side: int
    pitch: int
    vehicles: tuple

    def point(self, along, depth):
        across = self.side * depth
        dx, dy = (across, along) if self.vertical else (along, across)
        return self.curb[0] + dx, self.curb[1] + dy

    @property
    def length(self):
        return len(self.vehicles) * self.pitch

    @cached_property
    def asphalt(self):
        h = self.length / 2
        return Polygon([self.point(a,b) for a,b in ((-h-45,0),(h+45,0),(h,55),(-h,55))])

    @cached_property
    def walk(self):
        h = self.length / 2
        rear = 55 + CLEAR_WALK + 5
        return Polygon([self.point(a,b) for a,b in ((-h-65,0),(h+65,0),(h+65,WALK_EDGE),
                                                    (h+22,rear),(-h-22,rear),(-h-65,WALK_EDGE))])

    @property
    def heading(self):
        if self.vertical:
            return 6 if self.side > 0 else 2
        return 0 if self.side > 0 else 4

    def stalls(self):
        for i, name in enumerate(self.vehicles):
            along = i*self.pitch + self.pitch//2 - round(self.length/2)
            # Centre the combination, including the trailer behind the hitch.
            if name == 'BoatTow':
                along += 55 if self.heading in (0,2) else -55
            yield name, *self.point(along,26)


# Through routes, courts and attached furnishings belong to the same hand-fitted block.
def fitted_plots(models):
    from shapely.geometry import Polygon
    for district in districts():
        parts = [Polygon(points) for _,points in district.roads]
        for _, x, y, _, rows in district.layers:
            parts.append(box(x,y,x+32*max(map(len,rows)),y+32*len(rows)))
        for _,kind,x,y,parent,_ in district.objects:
            if parent:
                continue
            if kind in models:
                parts.append(translate(box(*models[kind][1]),x,y))
            else:
                parts.append(box(x-14,y-10,x+14,y+10))
        # Close narrow gaps between the furnished paths without enclosing whole city blocks.
        yield unary_union(parts).buffer(36,join_style='mitre').buffer(-14,join_style='mitre')


class Districts:
    def __init__(self, catalog):
        self.models = {Path(path).stem: (path, bounds[:4]) for path, bounds in catalog.items()}
        self.roof_tops = {Path(path).stem: bounds[4] for path,bounds in catalog.items()}
        self.land, upland, *_ = coastal_survey()
        # Keep the woodland sampling grid stable when the beach occupies part of a stand.
        self.woodland_survey = prep(upland.buffer(-3))
        self.grass = strand_grass(self.land,upland)
        self.tidal_survey = self.land.exterior
        self.land = self.land.union(southern_beach_apron())
        lines = main_street_lines()
        self.streets = {name: Street(lines[name], width)
                        for name, width, points in [ROADS[0], *STREETS]}
        self.paved = unary_union([s.line.buffer(s.width/2 + 5,quad_segs=8) for s in self.streets.values()])
        approach, self.southwest_bridge = southwest_connection(self.land, SCALE)
        self.paved = self.paved.union(approach.buffer(ROADS[0][1]/2 + 5, cap_style='flat'))
        ne = coastal_bridge('',ROADS[0][2],self.land,SCALE)
        link = LineString([world(ROADS[0][2][-1]),ne.abutment,*list(ne.span.coords)[1:]])
        highway_edge = self.streets['Highway'].width/2 + 5
        self.paved = self.paved.union(link.buffer(highway_edge,cap_style='flat')).union(
            self.southwest_bridge.span.buffer(highway_edge,cap_style='flat'))
        self.paved = self.paved.union(district_carriageways().buffer(5))
        # Offset the merged curb so the clear strip follows bends and returns at junctions.
        self.walk_envelope = self.paved.buffer(WALK_EDGE)
        self.road_clearance = prep(self.walk_envelope)
        self.walk_band = prep(self.walk_envelope.difference(self.paved.buffer(FURNITURE_STRIP)))
        self.land_test = prep(self.land.buffer(-8))
        self.grass_test = prep(self.grass.buffer(-3))
        self.grid = defaultdict(list)
        self.lots = []
        self.sites = defaultdict(list)
        self.crossings = []
        for _,point,horizontal in CROSSINGS:
            x,y = world(point)
            self.crossings.append(box(x-34,y-130,x+34,y+130) if horizontal else box(x-130,y-34,x+130,y+34))
        self.bays = []
        self.greens = []
        self.parcels = {}
        self.parcel_chart = []
        self.driveways = []
        self.fuel_courts = set()
        self.paths = []

        self.fitted = list(fitted_plots(self.models))
        self.block = 'MarketCross'
        self.blocks = []
        for area in [*self.fitted,*self.crossings]:
            self.reserve(area)
        self.count = Counter()
        self.rng = np.random.default_rng(2047)

    def cells(self, shape):
        x0, y0, x1, y1 = (int(np.floor(v/512)) for v in shape.bounds)
        return ((x,y) for x in range(x0,x1+1) for y in range(y0,y1+1))

    def occupied(self, shape):
        return any(shape.intersects(other) for cell in self.cells(shape) for other in self.grid[cell])

    def reserve(self, shape):
        for cell in self.cells(shape):
            self.grid[cell].append(shape)

    def record(self, family, view, origin, lot, paving, tile, paint=None):
        appearance = paint or 0
        if paint is None and family in PAINT:
            appearance = (self.count[family] // 2 + self.count[family] % 2 * 2) % 4
        self.count[family] += 1
        self.sites[family].append(np.array(origin))
        self.blocks.append(self.block)
        self.lots.append((family, view, tuple(origin), appearance, lot))
        self.reserve(lot.buffer(8, join_style='mitre'))
        for part in polygons(paving):
            self.paths.append((self.block, tile, part))
            self.reserve(part)

    def place(self, street_name, distance, family, face, setback, tile='walk', *, paint=None):
        street = self.streets[street_name]
        line = street.line
        if not 100 < distance < line.length - 80:
            return 0
        point = np.array(line.interpolate(distance).coords[0])
        tangent = np.array(line.interpolate(distance+2).coords[0]) - line.interpolate(distance-2).coords[0]
        tangent /= np.linalg.norm(tangent)
        normal = np.array([-tangent[1], tangent[0]])
        facing = np.array(DIRECTION[face])
        if abs(np.dot(normal,facing)) < .53:
            return 0
        if np.dot(normal,facing) < 0:
            normal *= -1
        view = {'S':'Front', 'N':'Back', 'W':'Side', 'E':'Side'}[face]
        side_court = view == 'Side' and (face == 'E') != (family in EAST_SIDE)
        if view == 'Side' and (family + view not in self.models or family in ('CoralCorner', 'UpstairsGym')):
            # These street tenants have operable doors on their front elevations.
            side_court = True
        if side_court:
            view = 'Front'
            facing = np.array([0,1])
        key = SAVINGS_SCENES[street_name] if family == "CoveSavings" else family+view
        _, bounds = self.models[key]
        corners = np.array(box(*bounds).exterior.coords[:-1])
        offset = max(corners @ normal) + street.width/2 + 6 + max(WALK_EDGE + 2, setback)
        origin = np.rint(point - offset * normal).astype(int)
        if family == 'CoveSavings':
            origin = np.array(SAVINGS_ADDRESSES[street_name])
        lot = translate(box(*bounds), *origin)
        ground = self.land_test if family in SAND_BUILDINGS else self.grass_test
        if not ground.covers(lot) or self.road_clearance.intersects(lot) or self.occupied(lot):
            return 0
        # Meet the actual curb at bends. Start inside the floor art so its threshold covers the joint.
        lateral = np.array([facing[1], -facing[0]])
        across, width = ENTRY.get(family, (0, min(136, np.ptp(corners @ lateral)*.78)))
        if view == 'Side':
            across *= .6
            width *= .7
        edge = max(corners @ facing)
        if family == 'GasStation':
            edge = min(edge, abs(105 if view != 'Side' else 135))
        start = origin + facing * (edge - (20 if family in HOMES else 25)) + lateral * across
        if side_court:
            turn = start + facing * 48
            end = line.interpolate(line.project(Point(turn)))
            run = LineString([start,turn,end])
        else:
            ray = LineString([start, start+facing*(offset*3+260)])
            crossing = ray.intersection(line)
            if crossing.is_empty:
                return 0
            run = LineString([start, crossing if crossing.geom_type == 'Point' else crossing.representative_point()])
        paving = run.buffer(width/2, cap_style='flat').difference(self.paved)
        driveway = family in ('CarportBungalow','FireRescue','AutoRepair','GasStation','ApexCustoms','BayviewHospital') or side_court
        check = paving
        if not driveway:
            # A shop behind a pullout opens onto its continuous rear sidewalk.
            # Stop at that public pavement and keep reserved lots on either flank clear.
            for bay in self.bays:
                if bay.walk.intersects(paving):
                    paving = paving.difference(bay.walk)
                    check = check.difference(bay.walk.buffer(6.1))
        if paving.is_empty or not self.land_test.covers(paving) or self.occupied(check):
            return 0
        if driveway:
            self.driveways.append(paving.buffer(7))
        if family == 'GasStation' and tile == 'parking':
            # Join the delivery pad, storefront and two pump islands to the access lane.
            # The taper leaves a turning area clear of the bollards at both islands.
            self.parcel_chart.extend((part.exterior.coords, '#89999d') for part in polygons(paving))
            pad = Polygon([(-177,-63),(-156,-83),(-156,-135),(82,-135),(82,-73),
                           (158,-73),(173,-58),(173,94),(161,106),(111,106),(90,130),
                           (-4,130),(-24,106),(-163,106),(-177,92)])
            paving = paving.union(translate(pad, *origin))
            self.fuel_courts.add(tuple(origin))
        self.record(family, view, origin, lot, paving, tile, paint)
        return np.ptp(corners @ tangent)

    def landmarks(self):
        # Fixed streetside services whose paving is part of the neighbouring market.
        for family,x,y in [('CubanBakery',-11098,9164),('CoastalBarbershop',-10924,9195),
                           ('RioCinema',-10776,9173),('IslandBusStation',-9600,8492)]:
            lot = translate(box(*self.models[family+'Front'][1]),x,y)
            self.record(family,'Front',(x,y),lot,Polygon(),'walk')

        # Fit each destination to the correct side of its street before filling ordinary lots.
        anchors = [
            ('HarborRoad',(184,751),'S','RedRoost'),('HarborRoad',(235,760),'N','HarborIcePlant'),
            ('ChapelGreen',(215,766),'S','OldChapel'),
            ('HarborRoad',(272,729),'S','AutoRepair'),('BayGardens',(400,750),'N','ProduceMarket'),
            ('FishLane',(281,739.5),'N','MarinaOffice'),
            ('BayGardens',(473,714),'S','PalmNursery'),('OrchardLane',(319,811),'S','IslandWaterTower'),
            ('CivicRoad',(692,648),'S','CommunityClinic'),('CivicRoad',(704,648),'N','FireRescue'),
            ('ExchangeStreet',(565,604),'S','CountySheriff'),('MarshRoad',(553,664),'S','GasStation'),
            ('LibraryAvenue',(640,577),'N','CornerBooks'),
            ('CitrusRoad',(431,672),'N','ProduceMarket'),
            ('BeachStreet',(967,289),'S','DecoBeachHotel'),('BeachStreet',(986,289),'N','IbisClub'),
            ('StrandRoad',(1020,313),'S','BeachBathhouse'),('StrandRoad',(1035,313),'N','BeachPicnicPavilion'),
            ('StrandRoad',(1047,313),'S','SurfShop'),('StrandRoad',(1054,313),'N','KayakRental'),
        ]
        for street,point,face,family in anchors:
            self.block = street
            line = self.streets[street].line
            center = line.project(Point(world(point)))
            for offset in (0,72,-72,160,-160,270,-270,390,-390,480,-480,580,-580):
                if self.place(street,center+offset,family,face,48):
                    break
            else:
                raise ValueError(f'No frontage for {family} on {street}')

    def coastal_lots(self):
        self.block = 'BoatyardLane'
        for family,view,site,road in [
            ('BoatRepairShed','Side',(223,712),'BoatyardLane'),
            ('CanalVilla','Front',(248,700),'BoatyardLane'),
            ('CanalStiltHouse','Front',(258,700),'BoatyardLane'),
            ('BaitCharterShack','Front',(285,698),'HarborRoad'),
        ]:
            west = view=='Side'
            landward = np.array([1,0] if west else [0,1])
            survey = world(site)
            cut = LineString([survey-landward*240,survey+landward*260]).intersection(self.land.boundary)
            if cut.geom_type != 'Point':
                raise ValueError(f'No unique shore at {family}')
            bounds = self.models[family+view][1]
            position = np.rint(np.array(cut.coords[0])+landward*(abs(bounds[0 if west else 1])-35)).astype(int)
            lot = translate(box(*bounds),*position)
            door = position+([bounds[2]-4,24] if west else [ENTRY.get(family,(0,50))[0],bounds[3]-10])
            line = self.streets[road].line
            end = line.interpolate(line.project(Point(door)))
            path = LineString([door,end]).buffer(24,cap_style='flat').difference(self.paved)
            if self.occupied(lot.union(path)) or self.road_clearance.intersects(lot) or not self.land.covers(path):
                raise ValueError(f'Obstructed waterfront lot for {family}')
            self.record(family,view,position,lot,path,'yard' if west else 'deck')
        self.block = 'BeachAccess'
        p = world((1024,332))
        lot = translate(box(*self.models['LifeguardTowerFront'][1]),*p)
        self.record('LifeguardTower','Front',p,lot,box(p[0]-28,p[1]-70,p[0]+20,p[1]-41),'deck')

    def parking_bays(self):
        # Graded aprons follow straight sections only. Find enough depth for the
        # parked vehicles plus a continuous public walk behind the parking row.
        for block,road,anchor,side,vehicles in PARKING:
            street = self.streets[road]
            station = street.line.project(Point(world(anchor)))
            pitch = 161 if any(k in vehicles for k in ('IslandBus','ReeferTruck','StretchLimo','IslandFireEngine')) else 128
            if 'BoatTow' in vehicles:
                pitch = 280
            for delta in [0,*[sign*i for i in range(13,1500,13) for sign in (1,-1)]]:
                d = station+delta
                margin = len(vehicles)*pitch/2+67
                if d < margin or d+margin > street.line.length:
                    continue
                p = street.line.interpolate(d)
                flank = [street.line.interpolate(d+sign*margin) for sign in (-1,1)]
                vertical = all(abs(k.x-p.x) < 0.1 for k in flank)
                if not vertical and any(abs(k.y-p.y) > 0.1 for k in flank):
                    continue
                outward = side * street.width/2
                curb = (round(p.x + (outward if vertical else 0)),
                        round(p.y + (0 if vertical else outward)))
                bay = ParkingBay(block, curb, vertical, side, pitch, vehicles)
                walk = bay.walk
                check = walk.difference(street.line.buffer(street.width/2+9))
                if self.occupied(walk) or not self.grass_test.covers(walk) or self.paved.intersects(check):
                    continue
                self.bays.append(bay)
                self.reserve(walk.buffer(6))
                break
            else:
                raise ValueError(f'No curbside pullout near {road} {anchor}')

    def public_greens(self):
        for name,road,anchor,side,floor,objects in GREENS:
            street = self.streets[road]
            station = street.line.project(Point(world(anchor)))
            for shift in [0,*[sign*i for i in range(48,1300,48) for sign in (1,-1)]]:
                d = station+shift
                if not 185 < d < street.line.length-185:
                    continue
                center = street.line.interpolate(d)
                if abs(street.line.interpolate(d+165).y-street.line.interpolate(d-165).y)>1:
                    continue
                x,y = round(center.x),round(center.y+side*(street.width/2+WALK_EDGE+7))
                end = y+side*169
                plot = box(x-150,min(y,end),x+150,max(y,end))
                if not self.grass_test.covers(plot) or self.occupied(plot) or self.road_clearance.intersects(plot):
                    continue
                self.greens.append((name,x,y,side,floor,plot,objects))
                self.reserve(plot.buffer(10))
                break
            else:
                raise ValueError(f'No public frontage for {name}')

    def public_parcels(self):
        for name, plan in PUBLIC_PARCELS.items():
            street = self.streets[plan['road']]
            station = street.line.project(Point(world(plan['gate'])))
            x, y = street.line.interpolate(station).coords[0]
            half = plan['half'] * SCALE
            side = plan['side']
            # The plot starts just beyond the asphalt so its gate also reserves the walk.
            y += side * (street.width / 2 + 6)
            end = y + side * (plan['depth'] * SCALE + WALK_EDGE)
            plot = box(x-half, min(y,end), x+half, max(y,end))
            if (not self.grass_test.covers(plot) or self.occupied(plot)
                    or self.paved.intersection(plot).area > 1):
                raise ValueError(f'Parcel conflicts with shore, road or reserved land: {name}')
            self.parcels[name] = (x, y + side * WALK_EDGE, plot)
            self.reserve(plot)

        shop_access = LineString(world([(1046,314),(1046,344)])).buffer(44,cap_style='flat')
        if self.occupied(shop_access):
            raise ValueError('Surf shop frontage blocks the east beach walk')
        self.reserve(shop_access)

        self.bay_trails = [LineString(world(route)) for route in BAY_WALKS]
        self.bay_groves = [Point(world(center)).buffer(5*SCALE, quad_segs=4)
                           for center, _ in BAY_CLEARINGS]
        park = unary_union([line.buffer(56) for line in self.bay_trails] + self.bay_groves)
        if self.occupied(park) or not self.grass_test.covers(park):
            raise ValueError('Bay footpath crosses reserved land or shore')
        self.reserve(park)

    def park_vehicles(self):
        import re
        path = ROOT/'IslandGameplay.tscn'
        scene = path.read_text()
        for bay in self.bays:
            for name,x,y in bay.stalls():
                if name == 'StarterCar':
                    continue
                pattern = rf'(\[node name="{name}" type="Marker2D" parent="Objects"[^\n]*\]\n)position = [^\n]+\nmetadata/parking_heading = \d+'
                scene,number = re.subn(pattern,lambda m:m[1]+f'position = Vector2({x}, {y})\nmetadata/parking_heading = {bay.heading}',scene)
                if number != 1:
                    raise ValueError(f'Missing vehicle in IslandGame: {name}')
        path.write_text(scene)

    def neighborhoods(self):
        # Each side is an independent sequence of tenancies. House entrances face
        # their street; the irregular gaps form gardens, small alleys and service yards.
        highway = self.streets['Highway']
        additions = {entry[0] for entry in OUTER_STREETS}
        segments = [(name,name,STREET_PROFILES[name],TENANCIES[name],0,street.line.length)
                    for name,street in self.streets.items() if name != 'Highway' and name not in additions]
        for block,a,b,profile,families in HIGH_STREET:
            segments.append((block,'Highway',profile,families,highway.line.project(Point(world(a))),
                             highway.line.project(Point(world(b)))))
        segments.extend((name, name, profile, tenants, 0, self.streets[name].line.length)
                        for name, _, profile, tenants, _ in OUTER_STREETS)
        # Preserve the established street addresses when adjusting the cross section.
        # Newly surveyed streets can still be populated from their tenancy mix below.
        frontages = json.loads((ROOT/'street_frontages.json').read_text())
        for block,name,profile,tenants,start,end in segments:
            self.block = block
            if block in frontages:
                for station, family, face, setback, *finish in frontages[block]:
                    paint = finish[0] if finish else None
                    if not self.place(name, station, family, face, setback, paint=paint):
                        raise ValueError(f'Obstructed frontage on {block} at {station}: {family}')
                continue
            street = self.streets[name]
            families = list(dict.fromkeys(tenants.split()+HOUSING[profile].split()))
            urban = profile in ('center','civic','oldtown')
            for side in (-1,1):
                d = start + (147 if side == 1 else 267)
                index = 0 if side == 1 else len(families)//2
                while d < end-96:
                    p = np.array(street.line.interpolate(d).coords[0])
                    t = np.array(street.line.interpolate(d+2).coords[0])-p
                    if abs(t[0]) > abs(t[1]):
                        face = 'S' if side*t[0] > 0 else 'N'
                    else:
                        face = 'W' if side*t[1] > 0 else 'E'
                    fitted = 0
                    for j in range(len(families)):
                        family = families[(index+j)%len(families)]
                        if family in DESTINATIONS and (self.count[family] >= DESTINATIONS[family]
                                or any(np.linalg.norm(p-other)<1450 for other in self.sites[family])):
                            continue
                        setback = self.rng.integers(50,76) if urban else self.rng.integers(58,135)
                        fitted = self.place(name,d,family,face,setback)
                        if fitted:
                            index += j+1
                            break
                    if fitted:
                        gap = self.rng.integers(30,100) if urban else self.rng.integers(95,235)
                        d += fitted+gap
                    else:
                        d += 147
                    if fitted and index%7 == 0:
                        d += 130 if urban else 220

        # Keep established courtyards and their pedestrian gates accessible from the street.
        for easement in existing_courts()[1]:
            self.reserve(easement)

        # Infill shops occupy surveyed gaps between the established addresses.
        infill = [('BayGardens', 4896, 'BayPantry'), ('CitrusRoad', 1438, 'GullBurger'),
                  ('BeachStreet', 3414, 'RedRoost'), ('InletRoad', 2920, 'MarlinLiquors'),
                  ('HarborRoad', 1684, 'Dayshift'), ('SouthBankRoad', 5676, 'Reworn'),
                  ('BeachStreet', 4098, 'LumaSalon'), ('CivicRoad', 708, 'PhaseElectronics'),
                  ('RidgeRoad', 7355, 'RidgeArms'), ('LagoonRoad', 5614, 'GasStation'),
                  ('SaltmeadowRoad', 6872, 'ApexCustoms'), ('BluffLane', 1376, 'CoveSavings'),
                  ('SouthBankRoad', 2046, 'BrassBallPawn'), ('CollegeDrive', 3358, 'SideBRecords'),
                  ('HeadlandRoad', 7063, 'HeadlandRange'), ('InletRoad', 4138, 'SloopTavern'),
                  ('SouthBankRoad', 5276, 'EightBall'), ('CitrusRoad', 3030, 'HeronPutt'),
                  ('WindwardRoad', 1928, 'PixelPier'), ('Highway', 27513, 'BayviewHospital'),
                  ('HeadlandRoad', 4098, 'BayPantry'), ('WindwardRoad', 2508, 'GullBurger'),
                  ('CollegeDrive', 2370, 'RedRoost')]
        for street, station, shop in infill:
            self.block = street
            if not self.place(street, station, shop, 'S', 70):
                raise ValueError(f'{shop} frontage obstructed on {street}')

        # Neighborhood branches fill the remaining gaps between the mixed-use streets.
        for street, station, face, family in [
            ('BayTerrace', 3660, 'S', 'BayPantry'),
            ('SouthBankRoad', 2308, 'W', 'BayPantry'),
            ('SaltmeadowRoad', 3764, 'S', 'BayPantry'),
            ('CollegeDrive', 3660, 'W', 'BayPantry'),
            ('Highway', 38452, 'E', 'BayPantry'),
            ('BayTerrace', 4524, 'S', 'RedRoost'),
            ('SaltmeadowRoad', 6468, 'S', 'RedRoost'),
            ('HeadlandRoad', 2012, 'W', 'GullBurger'),
            ('ReedLane', 540, 'E', 'RedRoost'),
            ('Highway', 30388, 'S', 'GullBurger'),
            ('BayGardens', 1524, 'S', 'WalkupCoffee'),
            ('SaltmeadowRoad', 5164, 'S', 'CoveSavings'),
            ('Highway', 37308, 'W', 'CoveSavings'),
            ('StrandRoad', 460, 'S', 'CoastalBarbershop'),
        ]:
            self.block = street
            if not self.place(street, station, family, face, 72):
                raise ValueError(f'{family} frontage obstructed on {street} at {station}')

        # These west-facing workshops already draw their forecourts up to the curb.
        # The shop walls must clear the sidewalk; the drive apron must meet it.
        for origin in [(-524, 3469), (8916, -4917)]:
            x, y = origin
            bounds = self.models['AutoRepairWest'][1]
            parcel = translate(box(*bounds), x, y)
            walls = box(x-49, y+bounds[1], x+bounds[2], y+bounds[3])
            if (not self.grass_test.covers(walls) or self.road_clearance.intersects(walls)
                    or self.paved.intersects(parcel) or self.occupied(parcel)):
                raise ValueError(f'Obstructed west-facing highway workshop at {origin}')
            self.block = 'Highway'
            self.record('AutoRepair', 'West', origin, parcel, Polygon(), 'parking')
            self.driveways.append(box(parcel.bounds[0]-12, y-88, x-42, y-20))

        # The harbor junction and the Windward shops have deep lots with room
        # for a forecourt behind the neighboring street-front buildings.
        for street, station, setback in [('HarborRoad', 954, 265), ('WindwardRoad', 2048, 195)]:
            self.block = street
            if not self.place(street, station, 'GasStation', 'S', setback, 'parking'):
                raise ValueError(f'Gas station driveway obstructed on {street} at {station}')

        # The watchmaker faces the street from the gravel apron at Slipway Store.
        self.block = 'SlipwayRow'
        x, y, parcel = self.parcels['SlipwayStore']
        origin = (round(x - 188), round(y - 8*SCALE))
        lot = translate(box(*self.models['TavenFront'][1]), *origin)
        if not parcel.covers(lot):
            raise ValueError('Taven must fit inside the Slipway Store apron')
        self.record('Taven', 'Front', origin, lot, Polygon(), 'yard')

        for road, family, origin, entrance_x in RETAIL_FRONTAGES:
            self.block = road
            lot = translate(box(*self.models[family+'Front'][1]), *origin)
            door = Point(origin[0]+entrance_x,origin[1]+3)
            street = self.streets[road].line
            curb = street.interpolate(street.project(door))
            access = LineString([door,curb]).buffer(18,cap_style='flat').difference(self.paved)
            self.record(family,'Front',origin,lot,access,'walk')

        fit_branches(self)

    def beach_buildings(self):
        dry_sand = self.land.buffer(-24).difference(self.grass)
        for block, court in BEACH_COURTS.items():
            self.block = block
            for family, view, site in court['buildings']:
                origin = np.rint(world(site)).astype(int)
                lot = translate(box(*self.models[family+view][1]), *origin)
                if not dry_sand.covers(lot) or self.occupied(lot.buffer(8)):
                    raise ValueError(f'{family} has no clear dry sand at {site}')
                self.record(family, view, origin, lot, Polygon(), 'deck')

        # The south-facing dispensary apron meets the north pavement of Beach Street.
        self.block = 'BeachStreet'
        origin = (10695, -6286)
        lot = translate(box(*self.models['BeachPalmRxFront'][1]), *origin)
        self.record('BeachPalmRx', 'Front', origin, lot, Polygon(), 'walk')

    def write(self):
        def resource(kind, path, key):
            return f'[ext_resource type="{kind}" path="{path}" id="{key}"]'

        # Street tenants reuse the host building's footprint and lot numbering.
        tenants = {**{(street,'CoveSavingsFront',address): SAVINGS_SCENES[street]
                      for street,address in SAVINGS_ADDRESSES.items()},
                   ('HeadlandAnglers','BaitCharterShackFront',(14955,-7107)): 'RewindTackleFront',
                   ('SouthMarketStreet','LaundromatFront',(-592,6717)): 'TidelineLaundryFront',
                   ('BoatyardLane','HardwareFlatsFront',(-13518,7530)): 'TallySalvageFront',
                   ('FamilyBeachBakery','CubanBakeryFront',(11670,-4013)): 'ConchaBakeryFront',
                   ('HarborRoad','ShopRowFront',(-11025,7739)): 'HarborArmsFront',
                   ('CentralAvenue','ShopRowFront',(-1201,3538)): 'CentralArmsFront',
                   ('BeachStreet','ShopfrontFlatsFront',(13105,-5787)): 'BeachArmsFront'}
        family_views = sorted({tenants.get((block,family+view,p),family+view)
                               for block,(family,view,p,_,_) in zip(self.blocks,self.lots)})
        scene = ['[gd_scene format=3]', '', resource('Script','res://world/main_island/neighborhoods.gd','layout'),
                 resource('Shader','res://world/main_island/facade_paint.gdshader','paint')]
        scene += [resource('PackedScene',self.models[key][0],key) for key in family_views]
        swatches = {**PAINT, **BRANCH_PAINT}
        for family,number in sorted({(f,a) for f,_,_,a,_ in self.lots if a}):
            base,accent = swatches[family]
            pair = HUES[number-1]
            if sum(bytes.fromhex(accent)) > sum(bytes.fromhex(base)):
                pair = pair[::-1]
            scene.extend(['',f'[sub_resource type="ShaderMaterial" id="{family}{number}"]','shader = ExtResource("paint")'])
            for param,value in zip(('base','accent','new_base','new_accent'),(base,accent,*pair)):
                scene.append(f'shader_parameter/{param} = {colour(value)}')
        scene.extend(['','[node name="Neighborhoods" type="Node2D"]','y_sort_enabled = true','script = ExtResource("layout")'])
        counts = Counter()
        for block in dict.fromkeys(self.blocks):
            scene.extend(['',f'[node name="{block}" type="Node2D" parent="."]','y_sort_enabled = true'])
        for block,(family,view,p,appearance,_) in zip(self.blocks,self.lots):
            counts[family] += 1
            key = tenants.get((block,family+view,p),family+view)
            scene.extend(['',f'[node name="{family}{counts[family]}" parent="{block}" instance=ExtResource("{key}")]',
                          f'position = Vector2({coords([p])})'])
            branch = BRANCH_INTERIORS.get((block, family, p), AREA_INTERIORS.get((block, family)))
            if branch:
                scene.append(f'metadata/interior_scene = "res://buildings/{branch}.tscn"')
            if appearance:
                scene.append(f'metadata/facade_paint = SubResource("{family}{appearance}")')
        (ROOT/'Neighborhoods.tscn').write_text('\n'.join(scene)+'\n')

        scene = ['[gd_scene format=3]', '',resource('Shader','res://world/main_island/frontage_paving.gdshader','tile')]
        for key,(texture,*_) in TILES.items():
            scene.append(resource('Texture2D',f'res://ground/{texture}.png',key))
        for key,(_,x,y,_) in TILES.items():
            scene.extend(['',f'[sub_resource type="ShaderMaterial" id="mat_{key}"]','shader = ExtResource("tile")',
                          f'shader_parameter/tile_origin = Vector2({x}, {y})'])
            width = 32 if key == 'parking' else 64
            height = 32 if key in ('parking','yard') else 64
            scene.append(f'shader_parameter/repeat_size = Vector2({width}, {height})')
        scene.extend(['','[node name="FrontagePaving" type="Node2D"]'])
        for block in dict.fromkeys(block for block,_,_ in self.paths):
            scene.extend(['',f'[node name="{block}" type="Node2D" parent="."]'])
        for i,(block,key,part) in enumerate(self.paths):
            scene.extend(['',f'[node name="Approach{i+1}" type="Polygon2D" parent="{block}"]',
                          f'material = SubResource("mat_{key}")',f'texture = ExtResource("{key}")',
                          f'color = {colour(TILES[key][3])}',f'polygon = PackedVector2Array({coords(part.exterior.coords[:-1])})'])
        (ROOT/'FrontagePaving.tscn').write_text('\n'.join(scene)+'\n')



def write_overview(lots, models):
    overview = Image.open(ROOT/'minimap.png').convert('RGB')
    draw = ImageDraw.Draw(overview)
    origin = world(BOUNDS[:2])
    pixels = overview.width/((BOUNDS[2]-BOUNDS[0])*SCALE)
    footprints = [(family, lot.bounds) for family, _, point, _, lot in lots]
    for district in districts():
        for _, kind, x, y, _, _ in district.objects:
            if kind in models:
                l, t, r, b = models[kind][1]
                footprints.append((kind, (x+l, y+t, x+r, y+b)))
    for family, bounds in footprints:
        a,b = (np.array(bounds).reshape((2,2))-origin)*pixels
        color = '#987e6c' if family in HOMES else '#ac7161'
        draw.rectangle([tuple(a),tuple(b)], fill=color)
    # Production chart labels sit offshore so the street and shore outlines stay legible.
    for label,site,callout in [
        ('Fishing harbour',(231,741),(127,662)),
        ('Exchange district',(627,624),(737,692)),
        ('Northeast beach',(1009,340),(1010,441)),
    ]:
        marker = (world(site)-origin)*pixels
        end = (world(callout)-origin)*pixels
        mx,my = marker
        ex,ey = end
        draw.line([(mx,my),(ex,ey),(ex+17,ey)],fill='#fff3da',width=3)
        draw.ellipse((mx-5,my-5,mx+5,my+5),fill='#fff3da',outline='#514e46',width=2)
        draw.text((ex+23,ey),label,anchor='lm',font=ImageFont.load_default(size=25),
                  fill='#fff3da',stroke_width=2,stroke_fill='#49696a')
    overview.save(ROOT/'art'/'overview.png',optimize=True)


def survey_frontages(godot):
    with TemporaryDirectory() as directory:
        path = Path(directory)/'buildings.json'
        subprocess.run([godot,'--headless','--path',str(ROOT.parents[1]),'-s',
                        'res://world/main_island/measure_buildings.gd','--',str(path)], check=True, timeout=60)
        layout = Districts(json.loads(path.read_text()))
    layout.public_greens()
    layout.landmarks()
    layout.coastal_lots()
    layout.parking_bays()
    return layout


def build_frontages(godot, bake_joins=True):
    layout = survey_frontages(godot)
    layout.public_parcels()
    layout.park_vehicles()
    layout.neighborhoods()
    layout.beach_buildings()
    layout.write()
    build_scenery(layout, EAST_SIDE, HOMES)
    bake_walkways(layout, godot)
    if bake_joins:
        from build_surface_joins import build_joins
        build_joins()
    print(len(layout.lots), 'buildings;', dict(Counter(v for _,v,*_ in layout.lots)))

    return layout


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default='godot')
    result = build_frontages(parser.parse_args().godot)
    write_overview(result.lots, result.models)
