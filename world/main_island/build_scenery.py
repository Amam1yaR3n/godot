"""Street furniture, planted verges and ground tiles for the full-size island.
Called by build_neighborhoods after its building lots and entrances are settled.
"""
import base64
from collections import Counter, defaultdict
from math import ceil
import struct
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import translate
from shapely.ops import substring, unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

from boundary_materials import RUN_MODULES, WALL_MODULES
from build_commercial import districts, public_road_outlines
from build_yard_edges import HOMES as YARD_HOMES, SHARED, boundary_runs, home_plot
from build_map_places import INSTANCE, NODE, position
from build_traffic_signals import replaces_stop_sign
from build_outbuildings import build_outbuildings, register_assets
from build_strand import furnish_strand, link_beach_walks
from build_yard_life import furnish_houses, plan_side_drives
from build_interiors import GANG_COURTS, build_interiors, existing_courts, planted_beds, surface as plot_surface
from island_blocks import (CROSSINGS, SIDEWALK_CROSSINGS, WALK_EDGE, FURNITURE_STRIP, PROFILES, HIGH_STREET, STREET_PROFILES, PUBLIC_PARCELS, BAY_CLEARINGS,
                           STRAND_SANDBANK, BEACH_COURTS, BEACH_POCKETS, STRAND_DUNE_GROUPS)
from build_map import ROADS, ROOT, SCALE, coastal_bridge, colour, coords, coastal_landings, marina_dock, polygons, strand_waterline_walk, world

sys.path.insert(0, str(ROOT.parents[1] / 'street_props' / 'traffic'))
from draw_traffic import bake_street_plates

# Half extents at the feet, including room to pass around the object. A side-facing
# prop exchanges width and depth using the same .6 projection as ground_footprint.gd.
SIZES = {
    'BeachDisplayRack':(20,8), 'DrinkDisplayRack':(20,8), 'BaggedIceFreezer':(24,11),
    'GelatoCart':(24,9), 'DualStreamBin':(18,10), 'WaveBannerLamp':(9,7),
    'OpenCafeTable':(42,14), 'BaitBucket':(10,6), 'FishingRodBucket':(10,7),
    'CompactSaltScrub':(13,6), 'JoinedSaltScrub':(20,7), 'HalfDrySaltScrub':(15,7),
    'WindsweptShrub':(27,9), 'SandstoneLedge':(27,14), 'PelicanPerch':(9,7),
    'MediumSeaOats':(16,10), 'SeaOats':(12,8), 'RootedHummock':(20,11),
    'ShortBench':(24,9), 'DrinkingFountain':(7,5), 'WrackLine':(34,10), 'TowelRail':(17,5), 'LifebuoyStand':(11,7), 'BeachEntry': (8,6), 'WheelStop': (19,4), 'AccessibleParkingSign': (5,5),
    'WeatheredPile': (8,6), 'StreetLamp': (8,6), 'StreetBench': (25,10), 'StreetLitterBin': (10,7),
    'StreetTree': (28,15), 'StreetTreeSoil': (28,15), 'RoyalPalm': (35,16), 'CoconutPalm': (37,20),
    'SawPalmetto': (29,15), 'DuneGrass': (20,9), 'RedMangrove': (43,25),
    'MangroveSeedling': (12,8), 'SeagrassBed': (26,14), 'Limestone': (18,11),
    'PatioTable': (43,20), 'CafecitoCart': (32,8), 'ClusterMailboxes': (18,6),
    'ConstructionDrum': (10,6), 'ReflectivePost': (5,4), 'BikeRack': (26,10),
    'StreetNames': (7,6), 'PostMailbox': (9,6),
    'WheelieBin': (11,9), 'FoldingPatioChair': (14,11), 'GardenHose': (16,10),
    'StackedCrabPots': (23,18),
    'FishCleaningTable': (27,10), 'DrinkCrates': (17,10), 'PaddleboardRack': (40,20),
    'BeachLinen': (31,19), 'BeachUmbrella': (25,14), 'FoldingLounger': (16,26), 'RescueBoard': (17,13),
    'FootRinse': (15,10), 'PortableCooler': (15,9),
    'ChalkMenu': (16,8), 'HandTruck': (12,9), 'PeriodicalRack': (16,9),
    'NewspaperBox': (11,8), 'CoiledHawser': (22,12), 'CrabPot': (18,14),
    'Hydrant': (10,6), 'StopSign': (7,6), 'StormDrain': (16,5),
    'BeachGearWagon': (25,17), 'RescueFlag': (8,6), 'CommercialDumpster': (27,16),
}
FACINGS = {'Front': (0,1), 'Back': (0,-1)}
SERVICE = {
    'CubanBakery': ('ChalkMenu',), 'RioCinema': ('PeriodicalRack','StreetLamp'),
    'CoastalBarbershop': ('NewspaperBox','StreetBench'), 'Diner': ('ChalkMenu','PatioTable'),
    'ProduceMarket': ('DrinkCrates','HandTruck'), 'ShopRow': ('PeriodicalRack','StreetLitterBin'),
    'BikeRental': ('BikeRack','StreetLitterBin'), 'CommunityClinic': ('StreetBench','StreetTree'),
    'IslandPostOffice': ('NewspaperBox','StreetBench'), 'IslandBusStation': ('StreetBench',),
    'DecoBeachHotel': ('RoyalPalm','StreetBench'), 'SurfShop': ('PaddleboardRack','RescueBoard'),
    'BeachBathhouse': ('FootRinse','StreetLitterBin'), 'MarinaOffice': ('StreetLamp','CoiledHawser'),
    'DockFishMarket': ('StackedCrabPots','FishCleaningTable'), 'HarborIcePlant': ('HandTruck','PortableCooler'),
    'BoatRepairShed': ('CoiledHawser','CrabPot'), 'KayakRental': ('PaddleboardRack','BeachGearWagon'),
    'OldChapel': ('StreetBench','StreetTree'), 'IbisClub': ('PatioTable','ChalkMenu'),
}
SURFACES = {
    'brick': ('coral_plaza',6,5,'eedaca'), 'concrete': ('sidewalk',0,0,'d0cdbe'),
    'parking': ('coastal_streets',13,5,'eff4ed'),
    'wood': ('harbor_boardwalk',6,5,'dbcdb6'), 'mud': ('salt_mud',1,4,'ffffff'),
}


SIZES.update({
    **dict.fromkeys(('GlobeLamp','GooseneckLamp','WestArmLamp','EastArmLamp',
                     'CourtyardLamp','ResidentialShortArm','HarborFingerpost'), (7,5)),
    **dict.fromkeys(('LiveOak','SilkTree','SeaGrape','MidAgeStreetTree','OpenCrownTree',
                     'Frangipani','Kumquat'), (28,15)),
    **dict.fromkeys(('BlueFescue','Hibiscus','BroadSaltScrub','LowSeaOats','TallSeaOats',
                     'CreepingSaltScrub','DoubleAgapanthus','DwarfAgave'), (15,9)),
    'PicketFence':(35,5), 'YardWall':(15,5), 'RopeRail':(40,5), 'LifeguardChair':(17,12),
    'Agapanthus':(13,8), 'BlanketFlower':(13,8), 'SpeedLimit':(6,5),'IslandWelcome':(38,5),'IslandWayfinder':(9,6),'CurveSign':(7,5),
    'PicnicTable':(36,14), 'PathLight':(6,5), 'ShieldedWalkLight':(6,5), 'ParkingPayStation':(9,6), 'PerforatedBench':(25,9), 'BeachActivityArea':(105,190),
})
SURFACES.update(sandtrail=('dry_sand',0,4,'f3eedf'), sandmargin=('dry_sand',0,4,'faf6ec'),soil=('planting_surfaces/thin_soil',1,1,'ffffff'),
                damp=('planting_surfaces/damp',1,1,'ffffff'), needles=('planting_surfaces/pine_needles',1,1,'ffffff'),
                mulch=('planting_surfaces/mulch',1,1,'ffffff'),
                litter=('planting_surfaces/leaf_litter',0,0,'ffffff'), stone=('sidewalk',0,0,'e6ddcd'), lawn=('managed_lawn/mown',0,0,'ffffff'),
                gravel=('planting_surfaces/gravel',1,1,'ffffff'))
FLAT = {'curb':'daccb1','gutter':'ac9f8d','paint':'d3cbb5'}


# Solid outlines in the game projection, relative to the feet. Lamp arms and
# leaning crowns are asymmetric. These reservations only guide the offline
# placement of independent street furniture; footpaths use the ground sizes.
STREET_VIEWS = {
    'StreetNames': (-20,-62,21,3), 'StopSign': (-13,-51,14,1),
    'SpeedLimit': (-16,-55,16,2), 'CurveSign': (-16,-55,16,2),
    'IslandWayfinder': (-22,-62,22,3), 'HarborFingerpost': (-17,-44,18,2),
    'GlobeLamp': (-8,-66,8,3), 'ResidentialShortArm': (-5,-62,24,3),
    'EastArmLamp': (-6,-82,35,3), 'WestArmLamp': (-34,-82,7,3),
    'GooseneckLamp': (-5,-64,31,2), 'StreetLamp': (-12,-68,12,1),
    'CourtyardLamp': (-7,-31,8,2), 'MidAgeStreetTree': (-16,-59,19,3),
    'OpenCrownTree': (-27,-82,34,3), 'StreetTree': (-42,-81,42,3),
    'StreetTreeSoil': (-42,-81,42,3), 'RoyalPalm': (-69,-175,72,3),
    'LiveOak': (-47,-77,52,3), 'SilkTree': (-45,-69,55,3),
    'DwarfAgave': (-17,-25,17,2), 'Frangipani': (-26,-53,29,3), 'SeaGrape': (-21,-21,25,2),
    'SawPalmetto': (-36,-45,38,5), 'CoconutPalm': (-27,-145,105,3),
    'PostMailbox': (-14,-38,11,3), 'WheelieBin': (-11,-33,13,7),
    'GardenHose': (-31,-11,32,19), 'StreetLitterBin': (-8,-21,9,4),
    'ModernSignal': (-72,-84,72,3), 'CurbSignal': (-10,-62,10,3), 'MastArmSignal': (-6,-77,131,5),
    'FoldingPatioChair': (-15,-32,16,7), 'HandTruck': (-12,-34,13,5),
    'PedestrianRail': (-15,-23,15,3), 'CycleAFrame': (-13,-28,14,3),
    'PerforatedBench': (-25,-27,25,4), 'ShortBench': (-25,-24,25,4),
    'StreetBench': (-25,-23,25,5), 'ChalkMenu': (-14,-33,15,7),
}


# Keep plants and street furniture beside entrances and off the public walk.
FRONTAGE_FURNITURE = {
    ("BroadSaltScrub", 10556, -5079): (10512, -5050),
    ("BroadSaltScrub", 10588, -4988): (10512, -4983),
    ("BlueFescue", -11580, 10364): (-11576, 10336),
    ("Hibiscus", -11580, 10405): (-11534, 10336),
    ("Hibiscus", -11580, 10446): (-11492, 10336),
    ("GooseneckLamp", -15919, 8622): (-16008, 8636),
    ("GardenHose", -15832, 8553): (-15792, 8544),
    ("SeaGrape", -15916, 8530): (-15912, 8380),
    ("DoubleAgapanthus", -15984, 8434): (-16004, 8434),
    ("BlueFescue", -15984, 8475): (-16004, 8475),
    ("BlueFescue", -15984, 8516): (-16004, 8516),
    ("LiveOak", 7827, -4733): (7676, -4811),
    ("MidAgeStreetTree", 1653, 3362): (1618, 3456),
    ("WestArmLamp", 1739, 3462): (1788, 3469),
}

FRONTAGE_SITES = {
    ('PostMailbox',6768,-2314): (6768,-2286), ('GardenHose',6768,-2172): (6768,-2200),
    ('PostMailbox',6478,-4330): (6498,-4330), ('PostMailbox',6489,-4906): (6503,-4906),
}


def street_view(kind, point):
    if kind not in STREET_VIEWS:
        return None
    x, y = map(round, point)
    l, t, r, b = STREET_VIEWS[kind]
    return box(x+l-2, y+t-2, x+r+2, y+b+2)


class Streetscape:
    def __init__(self, layout):
        self.layout = layout
        self.rng = np.random.default_rng(3227)
        self.props = []
        self.block = "HarborRoad"
        self.blocks = []
        self.rail_pieces = {}
        self.court_options = {}
        self.court_routes = {}
        self.house_plots = []
        self.life_plots = []
        self.life_options = {}
        self.yard_count = 0
        self.yard_run_count = 0
        self.boundary_owners = {}
        self.court_edges = set()
        self.half_bays = set()
        self.gate_finishes = {}
        self.neighbors = STRtree([lot for *_,lot in layout.lots])
        self.hedge_runs = {}
        self.hedge_links = {}
        self.yard_grid = defaultdict(list)
        self.ground = []
        self.phase = "Footways"
        self.marks = []
        self.taken = defaultdict(list)
        self.street_views = defaultdict(list)
        self.street_names = {}
        self.signal_views = []
        for _, header, properties in NODE.findall((ROOT/'TrafficSignals.tscn').read_text()):
            signal = INSTANCE.search(header)
            if signal:
                bounds = street_view(signal[1], position(properties))
                if bounds is not None:
                    self.reserve_view(bounds)
                    self.signal_views.append(bounds)
        fixed = [lot for *_,lot in layout.lots] + [p for _,_,p in layout.paths]
        fixed.extend(layout.fitted)
        fixed.extend(bay.walk for bay in layout.bays)
        fixed.append(box(*world((299,771)),*world((302.5,775))))
        self.fixed = STRtree(fixed)
        northeast = coastal_bridge('', ROADS[0][2], layout.land, SCALE)
        bridge_width = ROADS[0][1]/2 + 20
        spans = [b.span.buffer(bridge_width) for b in (northeast, layout.southwest_bridge)]
        # Reserve the last section of highway between its survey endpoint and the north shore.
        north_approach = LineString([world(ROADS[0][2][-1]), northeast.abutment])
        self.road = prep(unary_union([layout.paved, north_approach.buffer(bridge_width), *spans]).buffer(3))
        self.blocked_water = prep(unary_union([lot.buffer(240) for family,_,_,_,lot in layout.lots
                                      if family in {'CanalVilla','CanalStiltHouse','BoatRepairShed','BaitCharterShack'}]))
        self.bathing_shore = prep(Polygon(world(STRAND_SANDBANK)).buffer(3*SCALE).union(
            strand_waterline_walk(layout.land).buffer(100)))
        self.sand = prep(layout.land.difference(layout.grass))
        self.assets = {p.stem:p for folder in ('street_props','vegetation','ground/shore_transition')
                      for p in (ROOT.parents[1]/folder).rglob('*.tscn')}

        register_assets(self)

    def add(self, kind, point, facing=None, terrain='land', frame=None):
        x,y = np.rint(point).astype(int)
        w,h = SIZES[kind]
        if facing in (2,3):
            w,h = ceil(h/.6),ceil(w*.6)
        footprint = box(x-w,y-h,x+w,y+h)
        if not self.free(footprint):
            return False
        if kind == 'StreetTree' and not any(style == 'concrete' and poly.covers(Point(x,y)) for _,_,style,poly in self.ground):
            kind = 'StreetTreeSoil'
        if terrain == 'mooring':
            if self.layout.land.covers(footprint):
                return False
        elif terrain == 'water':
            if self.layout.land.intersects(footprint) or self.blocked_water.intersects(footprint):
                return False
        elif terrain == 'grass':
            if not self.layout.grass_test.covers(footprint):
                return False
        elif terrain == 'sand':
            if not self.sand.covers(footprint):
                return False
        elif not self.layout.land_test.covers(footprint):
            return False
        for cell in self.layout.cells(footprint):
            self.taken[cell].append(footprint)
        self.emit(kind,(x,y),facing,frame)
        return True

    def clear_view(self, kind, point):
        bounds = street_view(kind, point)
        return bounds is None or self.visible_space(bounds)

    def visible_space(self, bounds):
        return not any(bounds.intersects(other) for cell in self.layout.cells(bounds)
                       for other in self.street_views[cell])

    def reserve_view(self, bounds):
        if bounds is not None:
            for cell in self.layout.cells(bounds):
                self.street_views[cell].append(bounds)

    def emit(self,kind,point,face,frame):
        point = FRONTAGE_FURNITURE.get((kind, *np.rint(point)), point)
        self.reserve_view(street_view(kind, point))
        self.props.append((kind,point,face,frame))
        self.blocks.append(self.block)

    def free(self, footprint):
        return (not self.road.intersects(footprint)
                and not self.layout.walk_band.intersects(footprint)
                and not len(self.fixed.query(footprint,predicate='intersects'))
                and not any(other.intersects(footprint) for cell in self.layout.cells(footprint)
                            for other in self.taken[cell]))

    def streets(self):
        highway = self.layout.streets['Highway']
        for block,a,b,profile,_ in HIGH_STREET:
            line = substring(highway.line,highway.line.project(Point(world(a))),highway.line.project(Point(world(b))))
            if block=='BridgeApproach':
                from build_map import southwest_connection
                approach,_ = southwest_connection(self.layout.land,SCALE)
                line = LineString([*list(approach.coords)[::-1],*list(line.coords)[1:]])
            if block=='LightkeeperRoad':
                ne = coastal_bridge('',ROADS[0][2],self.layout.land,SCALE)
                line = LineString([*line.coords,ne.abutment])
            yield block,profile,line,highway.width
        for name,profile in STREET_PROFILES.items():
            street = self.layout.streets[name]
            yield name,profile,street.line,street.width

    def sidewalks(self):
        # Union before cutting the edge so T-junctions and through streets share
        # one curb. Footways reach the bordering block even at a change of width.
        fitted = unary_union(self.layout.fitted)
        for block,profile,line,width in self.streets():
            self.block = block
            margin = 28 if profile in ('center','oldtown') else 16 if profile in ('strand','quay','civic') else 8
            edge = 5 + WALK_EDGE + margin
            verge = line.buffer(width/2+edge,cap_style='round',quad_segs=8)
            # The public pavement continues around corners and behind pullouts.
            # Timber starts at the landings, stone terraces at the property line.
            self.patch('concrete',verge)
        for block, outline in public_road_outlines():
            self.block = block
            self.patch('concrete', Polygon(outline).buffer(5 + WALK_EDGE + 16))
        # Flush openings follow the actual driveway and crosswalk landings.
        openings = [*self.layout.driveways, *(bay.asphalt for bay in self.layout.bays)]
        for _,point,horizontal in CROSSINGS:
            x,y = world(point)
            openings.append(box(x-23,y-123,x+23,y+123) if horizontal else box(x-123,y-23,x+123,y+23))
        cuts = unary_union([fitted,*openings])
        public = self.layout.paved
        self.planted_verges(openings)
        self.block = 'PublicCurbs'
        for band,color in ((3,'gutter'),(1.3,'curb')):
            rim = public.buffer(band,quad_segs=4).difference(public).difference(cuts).intersection(self.layout.land)
            self.ground.extend((self.phase,self.block,color,part) for part in polygons(rim))
        self.phase = 'Pullouts'
        for bay in self.layout.bays:
            self.block = bay.block
            self.ground.append((self.phase,self.block,'concrete',bay.walk))
            self.ground.append((self.phase,self.block,'parking',bay.asphalt))
            for i in range(len(bay.vehicles)+1):
                a = i*bay.pitch - bay.length/2
                stripe = box(*bay.point(a-1,10), *bay.point(a+1,45))
                self.ground.append((self.phase,self.block,'paint',stripe))
            if bay.block in ('CivicRoad','StrandRoad'):
                self.add('ParkingPayStation',bay.point(-bay.length/2-18,55+WALK_EDGE))


    def planted_verges(self, openings):
        streets = list(self.streets())
        mouths = [line.buffer(width/2+WALK_EDGE+12) for _,_,line,width in streets]
        entrances = STRtree([*openings,*self.layout.fitted,*(p for _,_,p in self.layout.paths),
                             *(bay.walk for bay in self.layout.bays)])
        for i,(block,profile,line,width) in enumerate(streets):
            if block not in STREET_PROFILES or profile not in ('gardens','marsh','grove','cape'):
                continue
            self.block = block
            window = mouths[i]
            cuts = [other for j,other in enumerate(mouths) if j!=i and other.intersects(window)]
            cuts.extend(entrances.geometries[entrances.query(window,predicate='intersects')])
            stop = unary_union(cuts).buffer(16)
            for side in (-1,1):
                axis = line.offset_curve(side*(width/2+5+FURNITURE_STRIP/2))
                runs = axis.difference(stop).intersection(self.layout.grass)
                for run in getattr(runs,'geoms',[runs]):
                    if run.geom_type=='LineString' and run.length>=112:
                        self.patch('lawn',run.buffer(8,quad_segs=3))

    def patch(self, kind, shape):
        for part in polygons(shape.difference(self.layout.paved).intersection(self.layout.land)):
            self.ground.append((self.phase,self.block,kind,part))

    def tiles(self, name, origin, cells):
        data = struct.pack('<H',0) + b''.join(struct.pack('<hhHHHH',*cell) for cell in cells)
        self.marks.append((self.block,name,tuple(np.rint(origin).astype(int)),base64.b64encode(data).decode()))

    def reserve(self, shape):
        for cell in self.layout.cells(shape):
            self.taken[cell].append(shape)

    def pedestrian_rail(self, point, count, horizontal, fitted=False, outward=0):
        # Native modules join at 28 × 16 px. Both end posts expose just the
        # inward port. Reserve a complete run or leave it out at a driveway.
        dx,dy = (28,0) if horizontal else (0,16)
        for step in range(5 if outward else 1):
            x = round(point[0]) + step*outward*dx
            y = round(point[1]) + step*outward*dy
            area = box(x-6,y-5,x+dx*(count-1)+6,y+dy*(count-1)+5)
            if outward:
                outline = box(x-6,y-23,x+dx*(count-1)+6,y+dy*(count-1)+5)
                if any(signal.intersects(outline) for signal in self.signal_views):
                    continue
            if fitted or (self.free(area) and self.layout.land_test.covers(area)):
                break
            return
        else:
            return
        for i in range(count):
            pos = (x+i*dx,y+i*dy)
            end_a,end_b = (6,8) if horizontal else (7,9)
            self.rail_pieces[pos] = end_a if i == 0 else end_b if i == count-1 else int(not horizontal)
            self.emit('PedestrianRail',pos,None,None)
        self.reserve(area)

    def marina(self):
        self.block = 'FerryLanding'
        origin,deck = marina_dock(self.layout.land)
        # A short inland jetty walk meets the ferry forecourt along the bank.
        walk = LineString([origin+[110,-6], origin+[188,-6],origin+[188,258],origin+[224,258]])
        self.patch('wood',walk.buffer(19,cap_style='flat',join_style='mitre'))
        self.emit('SmallBoatDock',origin,2,None)
        self.reserve(deck.buffer(60).union(walk.buffer(28)))
        for y in (50,120,190):
            self.add('GooseneckLamp',origin+[215,y])
        for y in (52,122,192):
            self.add('WeatheredPile',origin+[149,y],2)
        # The quay garden gate opens onto the southern public street.
        gate = np.array([-13536,8830])
        self.patch('stone',box(gate[0]-18,gate[1]-10,gate[0]+18,world((0,760))[1]-40))
        self.reserve(box(gate[0]-24,gate[1]-16,gate[0]+24,world((0,760))[1]-40))
        self.add('HarborFingerpost',origin+[238,235])
        self.add('GooseneckLamp',origin+[205,-218])
        for dy in (31,151):
            self.pedestrian_rail(origin+[170,dy],6,False,fitted=True)

    def beach(self):
        self.block = 'BeachAccess'

        def furnish(kind, xy, terrain='sand', facing=None):
            if not self.add(kind, world(xy), facing, terrain):
                raise ValueError(f'{self.block}: no clear site for {kind} at {xy}')

        shoreline = strand_waterline_walk(self.layout.land)
        # Reserve in short sections so the scenery grid follows the curve of the coast.
        for start in range(0,ceil(shoreline.length),256):
            self.reserve(substring(shoreline,start,start+256).buffer(24))

        # The bathhouse and the surf shops each have a public entrance. Continue
        # the pedestrian clearway all the way to the tide, beyond the timber.
        for u, start, end in [(1009,323,335),(1046,313,344)]:
            x, y = world((u,start))
            last = world((u,end))[1]
            deck = box(x-32,y,x+32,last)
            self.patch('wood',deck)
            self.layout.parcel_chart.append((deck.exterior.coords,'#bfad92'))
            self.reserve(deck)
            self.tiles('SandOnPlanks',(x-32,last-32),[(i,0,96,i,0,0) for i in range(2)])
            self.tiles('BoardwalkSandLip',(x-32,last-32),[(i,0,91,i,0,0) for i in range(2)])
            self.tiles('AccessMat',(x-16,last-12),[(0,i,97,0,i,0) for i in range(2)])
            for v in range(start+5,end,5):
                self.add('PathLight', world((u+1.65,v)))

        for kind,xy in [('BeachEntry',(1007,333.5)),('FootRinse',(1007,335.2)),
                        ('TowelRail',(1007,336.6)),('StreetLitterBin',(1011,334.5)),
                        ('BeachEntry',(1048,342)),('TowelRail',(1048.5,343.8)),
                        ('FootRinse',(1047.9,344.6))]:
            furnish(kind,xy,'land')

        # The fence modules start at the post and extend one tile east. Leave
        # the full width of each gate open between the two runs.
        for u,v in [(1004,334),(1011.5,338.1),(1040,345.8),(1048.5,345.8)]:
            x,y = world((u,v))
            run = box(x-4,y-4,x+3*SCALE+4,y+4)
            if not self.free(run) or not self.layout.land_test.covers(run):
                raise ValueError(f'Obstructed beach rope at {(u,v)}')
            for i in range(3):
                self.emit('RopeFence',(x+i*SCALE,y),0,None)
            self.reserve(run)

        self.block = 'BeachRescue'
        chairs = [(1063.6,398.1),(1031.6,418)]
        for site in chairs:
            furnish('LifeguardChair',site)
        for u,v in [*chairs,(1083.1,380.8)]:  # Equipment also serves the outer patrol tower.
            for kind,dx,dy in [('RescueFlag',-1.85,0),('RescueBoard',1.8,.55),('LifebuoyStand',-1.7,1.7)]:
                furnish(kind,(u+dx,v+dy))
        self.block = 'StrandSports'
        furnish('BeachActivityArea',(1057,348))
        for kind,xy in [('PaddleboardRack',(1097,334)),('PaddleboardRack',(1100,334)),
                        ('BeachGearWagon',(1098,332)),('RescueFlag',(1101.8,335)),
                        ('LifebuoyStand',(1101.8,336.5))]:
            furnish(kind,xy)

        for name, court in BEACH_COURTS.items():
            self.block = name
            paths = [LineString(world(route)).buffer(18, cap_style='square', join_style='bevel')
                     for route in court['walks']]
            decks = [box(*world((l,t)), *world((r,b))) for l,t,r,b in court['decks']]
            wood = unary_union(paths+decks)
            if not self.layout.land_test.covers(wood):
                raise ValueError(f'{name} boardwalk leaves the dry beach')
            self.patch('wood',wood)
            lots = [lot for block, (*_, lot) in zip(self.layout.blocks,self.layout.lots) if block==name]
            for part in polygons(wood.difference(unary_union(lots))):
                self.layout.parcel_chart.append((part.exterior.coords, '#bfad92'))
            for kind,u,v in court['props']:
                furnish(kind,(u,v))
            self.reserve(wood)

        for name, pocket in BEACH_POCKETS.items():
            self.block = name
            for route in pocket['walks']:
                self.reserve(LineString(world(route)).buffer(14))
            for kind,u,v in pocket['props']:
                furnish(kind,(u,v))

            for material,(left,top,right,bottom) in pocket.get('pads',[]):
                pad = box(*world((left,top)),*world((right,bottom)))
                if not self.sand.covers(pad) or pad.distance(shoreline)<24:
                    raise ValueError(f'{name} platform leaves the upper beach')
                self.patch(material,pad)
                self.layout.parcel_chart.append((pad.exterior.coords,
                                                 '#bfad92' if material=='wood' else '#c6ba9f'))
                self.reserve(pad)

        link_beach_walks(self)

        # Old marker piles in the shallows opposite the fishing and birdwatching area.
        self.block = 'FishingShallows'
        for kind,site in [('PelicanPerch',(1128.6,270)),('WeatheredPile',(1129.8,271.3)),
                          ('SeagrassBed',(1129.9,272.6)),('SeagrassBed',(1131,273.5))]:
            furnish(kind,site,'water')

        self.block = 'BackdunePockets'
        colonies = [
            [('WindsweptShrub',0,0),('CompactSaltScrub',1.45,.5),('LowSeaOats',-1.4,.8)],
            [('SandstoneLedge',0,0),('HalfDrySaltScrub',1.55,-.4),('CreepingSaltScrub',-1.55,.55)],
            [('TallSeaOats',0,0),('JoinedSaltScrub',1.35,.55),('CompactSaltScrub',2.6,1.05)],
        ]
        for i,(u,v) in enumerate(STRAND_DUNE_GROUPS):
            for kind,du,dv in colonies[i%len(colonies)]:
                self.add(kind,world((u+du,v+dv)),terrain='sand')

        self.block = 'StrandDunes'
        # Dune plants follow the inland edge of the sand around both headlands.
        # Sample the actual grass boundary so scrub never forms rows out on the flats.
        edge = self.layout.grass.exterior
        dune_rng = np.random.default_rng(3946)
        for d in np.arange(0,edge.length,104):
            at = (d+dune_rng.uniform(-31,31)) % edge.length
            p = np.array(edge.interpolate(at).coords[0])
            u,v = p/SCALE + [650,480]
            if not (967<u<1115 and 211<v<381):
                continue
            tangent = np.array(edge.interpolate((at+4)%edge.length).coords[0])-p
            tangent /= np.linalg.norm(tangent)
            normal = np.array([-tangent[1],tangent[0]])
            if self.layout.grass.covers(Point(p+normal*12)):
                normal *= -1
            # The salt-tolerant fringe bunches into stands with bare saddles.
            density = np.sin(d/237)+.6*np.sin(d/83)
            kinds = ('DuneGrass','LowSeaOats','MediumSeaOats','SeaOats','RootedHummock')
            for _ in range(1 if density<-.45 else 3 if density<.75 else 6):
                q = p+normal*dune_rng.uniform(22,118)+tangent*dune_rng.uniform(-51,53)
                kind = dune_rng.choice(kinds)
                if self.add(kind,q,terrain='sand') and kind=='DuneGrass':
                    self.tiles('DuneTufts',q-16,[(i,0,68,i,1,0) for i in range(2)])

        furnish_strand(self,shoreline)

    def crossings(self, sites, rails=False):
        for road,point,horizontal in sites:
            self.block = road if road != 'Highway' else 'HighStreetCrossings'
            street = self.layout.streets[road]
            p = world(point)
            along = np.array((1,0) if horizontal else (0,1))
            cross = np.array((0,1) if horizontal else (1,0))
            count = int(street.width//32)
            # When the street ends partway through a panel, overlap only at
            # whole stripe intervals and center the run between the curbs.
            tail = int(street.width % 32) // 11 * 11
            start = np.rint(p - (count*32 + tail)/2*cross - 16*along)
            panel = (19,3,1,0 if horizontal else 16384)
            self.tiles('Crosswalk',start,[(int(i*cross[0]),int(i*cross[1]),*panel) for i in range(count)])
            if tail:
                self.tiles('CrosswalkEnd',start+((count-1)*32+tail)*cross,[(0,0,*panel)])
            for sign in (-1,1):
                edge = p+cross*sign*(street.width/2+10)
                self.tiles('WarningPavers',edge-([16,24] if horizontal else [24,16]),[(0,0,21,6 if horizontal else 7,0,0)])
                self.reserve(box(*(edge-[22,20]),*(edge+[22,20])))
            if rails and (road in ('RetailCross','CivicRoad','MarketCross','StrandRoad') or point==(623,609)):
                for side in (-1,1):
                    for run in (-1,1):
                        stride = 28 if horizontal else 16
                        offset = 50 if run>0 else -50-4*stride
                        self.pedestrian_rail(p+along*offset+cross*side*(street.width/2+17),5,horizontal,outward=run)

    def open_crossing_curbs(self):
        # Split the two existing curb lips without renumbering the other baked
        # paving pieces. The original survey already cut its crossings above.
        openings = []
        for road, point, horizontal in SIDEWALK_CROSSINGS:
            center = world(point)
            reach = self.layout.streets[road].width / 2 + 12
            extent = np.array((23,reach) if horizontal else (reach,23))
            openings.append(box(*(center-extent), *(center+extent)))
        cuts = unary_union(openings)
        extra = []
        for i, (phase, block, material, poly) in enumerate(self.ground):
            if block != 'PublicCurbs' or not cuts.intersects(poly):
                continue
            parts = list(polygons(poly.difference(cuts)))
            if parts:
                self.ground[i] = (phase, block, material, parts[0])
                extra.extend((phase, block, material, part) for part in parts[1:])
            else:
                self.ground[i] = None
        self.ground = [piece for piece in self.ground if piece is not None] + extra

    def junction_signs(self):
        marked = []
        for name,street in self.layout.streets.items():
            if name=='Highway':
                continue
            self.block = name
            for start in (True,False):
                line = street.line
                point = Point(line.coords[0 if start else -1])
                majors = [(s.width, other) for other,s in self.layout.streets.items()
                          if other!=name and s.width>=street.width and s.line.distance(point)<16]
                if not majors:
                    continue
                width, major = max(majors)
                d = width/2 + 31
                p = np.array(line.interpolate(d if start else line.length-d).coords[0])
                incoming = np.array(point.coords[0])-p
                incoming /= np.linalg.norm(incoming)
                right = np.array([-incoming[1],incoming[0]])
                if width > street.width:
                    self.add('StopSign',p+right*(street.width/2+15))
                if any(point.distance(previous)<32 for previous in marked):
                    continue
                curb = p-right*(street.width/2+16)
                for offset in (0,28,56,84):
                    site = curb-incoming*offset
                    if self.clear_view('StreetNames',site) and self.add('StreetNames',site):
                        self.street_names[self.props[-1][1]] = (major, name)
                        marked.append(point)
                        break
        for block,point,kind,face in [
            ('LightkeeperRoad',(996,180),'SpeedLimit',0),
            ('CentralAvenue',(619,632),'IslandWayfinder',None),('BeachHighStreet',(922,320),'IslandWayfinder',None),
            ('MarshApproach',(608,704),'CurveSign',0)]:
            self.block = block
            self.add(kind,world(point),face)

    def landmark_props(self):
        # Surveyed feet sit in the street furniture strip or on the building's
        # own frontage. Test them after furnishing so a changed lot can't bury one.
        for block,kind,points in [
                ('BridgeApproach','IslandWelcome',[(-15665,9624)]),
                ('MarketCross','CafecitoCart',[(-11117,9228)]),
                ('CanalLane','ClusterMailboxes',[(-2038,6152)]),
                ('MarshApproach','ReflectivePost',[(-1136,7149),(-1082,7142),(-1033,7131)]),
                ('BoatyardLane','ConstructionDrum',[(-13470,7330),(-13418,7330)])]:
            self.block = block
            for point in points:
                if not self.add(kind,point):
                    raise ValueError(f'{block}: obstructed {kind} at {point}')

        # Each span runs 48 px east from its anchor. Both panels supply a post
        # at the gate, keeping the middle leaf independent when hit.
        self.block = 'BoatyardLane'
        fence = box(-13524,7309,-13376,7315)
        if not self.free(fence) or not self.layout.land_test.covers(fence):
            raise ValueError('BoatyardLane: obstructed side gate')
        self.reserve(fence)
        self.emit('ChainLinkPanel',(-13522,7312),0,None)
        self.emit('ChainLinkGate',(-13474,7312),0,None)
        self.court_options['ChainLinkGate',(-13474,7312)] = ('own_posts','0')
        self.emit('ChainLinkPanel',(-13426,7312),0,None)

    def district_fittings(self):
        # Mounts are in world ground pixels. The two wall caps sit immediately
        # in front of the existing masonry so the car can reach the glass.
        for block,items in [
                ('BoatyardLane',[('PowerCabinet',-13400,7292)]),
                ('BeachStreet',[('NeonArrow',10649,-6022)]),
                ('CivicRoad',[('VergePowerCabinet',-255,5518)]),
                ('BayGardens',[('WallHoseReel',-5986,7368),('BrickFlowerBed',-6040,7356),
                               ('HalfLowRail',-7157,7625),('PedestrianGate',-7133,7625),('HalfLowRail',-7109,7625)]),
                ('OrchardLane',[('VehicleGate',-13288,10467)]),
                ('BeachStreet',[('CubeTopiary',10091,-6245),('CubeTopiary',10197,-6245),
                                ('ClippedHedge',10262,-6316)]),
                ('StrandGuestGardensCourt1',[('WallCapLamp',9825,-6558),('WallCapLamp',9889,-6558)]),
                ('ChapelGreen',[('RecessedStepLight',-14419,9029),('RecessedStepLight',-14381,9029)]),
                ('HarborNetLanding',[('TireFender',-11041,6777),('TireFender',-10992,6777),
                                     ('ChainBollards',-10878,6927)]),
                ('WestHarborMooring',[('RopeRail',-17340,8604)])]:
            self.block = block
            for kind,x,y in items:
                self.emit(kind,(x,y),None,None)
                if kind == 'WallCapLamp':
                    self.court_options[kind,(x,y)] = ('mount_height','16')
                if kind in ('VehicleGate','PedestrianGate'):
                    self.court_options[kind,(x,y)] = ('open','true')

        # Fold the flower strip round the lawn, clear of the chapel steps.
        self.block = 'ChapelGarden'
        x,y = next((gx,gy) for name,gx,gy,*_ in self.layout.greens if name == self.block)
        for kind,dx,dy,frame in [('RoundFlowerEnd',-31,-149,1),('FlowerBorder',-1,-149,0),
                                 ('OutsideFlowerCorner',27,-147,1),('InsideFlowerCorner',28,-129,2),
                                 ('FlowerBorder',55,-125,0),('RoundFlowerEnd',85,-125,0)]:
            self.emit(kind,(x+dx,y+dy),None,frame)

    def roadside(self):
        for block,profile,line,width in self.streets():
            self.block = block
            _,lamp,tree,light_step,tree_step = PROFILES[profile]
            boulevard = profile in ('center','civic','quay','oldtown','strand')
            for side in (-1,1):
                for kind,step,start in [(lamp,light_step,54),(tree,tree_step,133)]:
                    for station in np.arange(start+(0 if side<0 else step*.5),line.length-30,step):
                        for shift in (0,23,-27):
                            d = min(max(station+shift,1),line.length-1)
                            p = np.array(line.interpolate(d).coords[0])
                            t = np.array(line.interpolate(d+1).coords[0])-line.interpolate(d-1).coords[0]
                            normal = side * np.array([-t[1],t[0]]) / np.linalg.norm(t)
                            verge = (19 if boulevard else 17) if kind==lamp else 5 + WALK_EDGE + 34
                            q = p+normal*(width/2+verge)
                            model = ('EastArmLamp' if normal[0]<-.6 else 'WestArmLamp') if lamp=='WestArmLamp' and kind==lamp else kind
                            if self.clear_view(model,q) and self.add(model,q):
                                break

    def greens(self):
        for name,x,y,side,floor,plot,objects in self.layout.greens:
            self.block = name
            self.patch(floor,plot)
            if floor=='lawn':
                entry = LineString([(x,y-side*20),(x,y+side*64),(x+47,y+side*94)])
                self.patch('gravel',entry.buffer(15,cap_style='flat',join_style='bevel'))
            for kind,dx,depth in objects:
                self.emit(kind,(x+dx,y+side*depth),None,None)
            self.reserve(plot)

    def public_parcels(self):
        colors = {'lawn':'#93ac81', 'mulch':'#aa9176', 'litter':'#9c9b79',
                  'brick':'#cfab93', 'stone':'#ddd4bc', 'gravel':'#c7bd9d',
                  'concrete':'#c9c4b2', 'wood':'#d1ba97'}
        for name, (x, y, plot) in self.layout.parcels.items():
            plan = PUBLIC_PARCELS[name]
            self.block = name

            def point(u, v):
                return (x + u*SCALE, y + plan['side']*v*SCALE)

            def surface(kind, geom):
                self.patch(kind, geom)
                for part in polygons(geom):
                    self.layout.parcel_chart.append((part.exterior.coords, colors[kind]))

            a, b = point(-plan['half'],0), point(plan['half'],plan['depth'])
            surface(plan['floor'], box(*a,*b))
            for kind, width, route in plan['paths']:
                path = LineString([point(*p) for p in route])
                surface(kind, path.buffer(width*SCALE/2, cap_style='flat', join_style='bevel'))
            for kind, l, t, r, b, plant, spacing, pitch in plan['beds']:
                surface(kind, box(*point(l,t), *point(r,b)))
                for v in np.arange(t+pitch/2,b,pitch):
                    for u in np.arange(l+spacing/2,r,spacing):
                        self.emit(plant, point(u,v), None, None)
            for kind, u, v in plan['objects']:
                self.emit(kind, point(u,v), None, None)
            self.reserve(plot)

    def bay_walk(self):
        self.block = 'BayWoodlandWalk'
        for grove, (center, objects) in zip(self.layout.bay_groves, BAY_CLEARINGS):
            self.patch('lawn', grove)
            self.layout.parcel_chart.append((grove.exterior.coords, '#93ac81'))
            for kind, u, v in objects:
                x, y = center
                self.emit(kind, tuple(world((x+u, y+v))), None, None)
            self.reserve(grove)
        trails = unary_union([line.buffer(25, cap_style='flat', join_style='round')
                              for line in self.layout.bay_trails])
        self.patch('gravel', trails)
        for part in polygons(trails):
            self.layout.parcel_chart.append((part.exterior.coords, '#d1c5a7'))
        self.reserve(trails.buffer(14))
        for kind, at in [('LiveOak',(709,478.2)), ('LiveOak',(714,478.8)),
                         ('PicnicTable',(713.8,480.5)), ('PathLight',(709.5,481.1)),
                         ('SeaGrape',(688,491)), ('SeaGrape',(692,488.4)),
                         ('LiveOak',(728,498.5)), ('LiveOak',(725.8,497.3))]:
            self.add(kind, world(at), terrain='grass')
        for u, v in [(684,494.3),(713.4,454),(738.8,500.9)]:
            self.add('HarborFingerpost', world((u,v)))

    def yard_run(self, kind, start, end, vertical, allowed):
        # A field margin or narrow yard gets one complete run. A missed module
        # at an access lane ends that candidate rather than leaving loose pieces.
        pitch = 20 if vertical else 48 if kind in ('TimberRail','WallRail') else 32
        dx,dy = (0,pitch) if vertical else (pitch,0)
        w,h = (10,9.8) if vertical else (pitch/2-.2,7)
        if kind == 'YardWall' or kind in WALL_MODULES:
            w,h = (6,10) if vertical else (16,4)
        count = int((end-(start[1] if vertical else start[0]))/pitch)
        best,run = [],[]
        for i in range(count):
            x,y = round(start[0]+dx*(i+.5)),round(start[1]+dy*(i+.5))
            foot = box(x-w,y-h,x+w,y+h)
            if allowed.covers(foot) and self.free(foot):
                run.append((x,y))
                if len(run)>len(best):
                    best = run
            else:
                run = []
        modular = kind in RUN_MODULES
        if len(best)<(3 if modular and kind not in WALL_MODULES else 2):
            return []
        first,last = best[0],best[-1]
        span = box(first[0]-w,first[1]-h,last[0]+w,last[1]+h)
        self.reserve(span)
        if modular:
            self.emit(kind,first,None,None)
            self.court_options[kind,first] = ('piece',str(int(vertical)))
            self.hedge_runs[kind,first] = len(best)
        else:
            for j,(cx,cy) in enumerate(best):
                if kind in ('TimberRail','WallRail'):
                    self.emit(kind,(cx-24,cy),None,None)
                else:
                    pos = (cx,cy)
                    self.emit(kind,pos,None,None)
                    frames = (7,9,1) if vertical else (6,8,0)
                    frame = frames[0] if j==0 else frames[1] if j==len(best)-1 else frames[2]
                    self.court_options[kind,pos] = ('piece',str(frame))
        return [span]

    def house_yard(self, family, view, origin, lot, i, setbacks, access):
        l,n,r,s = lot.bounds
        # The front strip meets the porch; the deeper ground behind the house
        # can hold a working garden or a shared paved yard.
        front = FACINGS.get(view,(-1,0))
        yard, seed = home_plot(self,family,lot,front)
        left,top,right,bottom = yard.bounds
        west,north,east,south = l-left,n-top,right-r,bottom-s
        blocks = [self.fixed.geometries[k] for k in self.fixed.query(yard,predicate='intersects')]
        yard = yard.intersection(self.layout.grass).difference(setbacks).difference(unary_union(blocks))
        if yard.area < 1600:
            return
        # Paving and planting meet the building footprint, including where
        # the street bends. Keep reserved business courts and earlier yards intact.
        previous = [p for cell in self.layout.cells(yard) for p in self.yard_grid[cell] if p.intersects(yard)]
        if previous:
            yard = yard.difference(unary_union(previous))
        if yard.area < 1600:
            return
        self.house_plots.append(yard)
        for cell in self.layout.cells(yard):
            self.yard_grid[cell].append(yard)
        # Door walks and drives have their own paving. Only shared terraces
        # and the gravel aprons of carports/mobile homes need a wider surface.
        if family in SHARED or family in ('MobileHome','CarportBungalow'):
            if front[1]:
                entry = box(left,s,right,bottom) if front[1]>0 else box(left,top,right,n)
                side = box(left,n,l,s) if west>east else box(r,n,right,s)
            else:
                entry = box(left,top,l,bottom)
                side = box(l,top,r,n) if north>south else box(l,s,r,bottom)
            floor = 'stone' if family in SHARED else 'gravel'
            plot_surface(self,floor,yard.intersection(entry.union(side)),'HouseYards')
        allowed = prep(yard.buffer(1))
        before = len(self.props)
        runs = boundary_runs(self,yard,lot,front,family,seed,access)
        for span in runs:
            x0,y0,x1,y1 = span.bounds
            self.reserve_view(box(x0,y0-20,x1,y1))
        for index in range(before,len(self.props)):
            self.boundary_owners[index] = (round(l),round(n))
        if runs:
            self.life_plots.append((self.block,(family,view,origin,lot,yard,(round(l),round(n)),seed,access)))
        self.yard_count += bool(runs)
        self.yard_run_count += len(runs)
        cx = r+east/2 if east>west else l-west/2
        planted = []
        surveyed = []
        for j,cy in enumerate(np.arange(n-north+28,s+south-14,41)):
            if allowed.covers(Point(cx,cy)):
                kind = ('Hibiscus','DoubleAgapanthus','BlueFescue')[(i+j//2)%3]
                if self.add(kind,(cx,cy),terrain='grass'):
                    surveyed.append((cx,cy))
                    planted.append(self.props[-1][1])
        if any(tuple(at) != tuple(np.rint(original)) for at, original in zip(planted, surveyed)):
            # Relocated borders follow the planted row on the new garage parcel.
            bed = LineString(planted).buffer(12, quad_segs=2) if len(planted) > 1 else Point(planted[0]).buffer(12, quad_segs=2)
            plot_surface(self, 'mulch', bed, 'HouseYards')
            return
        for bed in planted_beds(surveyed,41,12,yard):
            plot_surface(self,'mulch',bed,'HouseYards')

    def gardens(self):
        setbacks = unary_union([self.layout.walk_envelope,
                                *(site[5] for site in self.layout.greens),
                                *(site[2] for site in self.layout.parcels.values()),
                                *self.layout.bay_groves, *(path.buffer(56) for path in self.layout.bay_trails)])
        # Walkers need room at gate posts, and a car may swing wide where
        # a side-facing driveway turns. Apply the buffer before fitting modules.
        access = STRtree([p.buffer(12) for _,_,p in self.layout.paths] +
                         [p.buffer(14) for p in self.layout.driveways])
        # The hand-authored residential buildings sit outside Neighborhoods.
        # Their shops, sidewalks and front-door landings are already reserved
        # in layout.fitted. Only the sides/rear extending beyond that are free.
        i = len(self.layout.lots)
        for district in districts():
            self.block = district.name
            for _,kind,x,y,parent,_ in district.objects:
                if parent or not kind.endswith(('Front','Side','Back')):
                    continue
                view = next(v for v in ('Front','Side','Back') if kind.endswith(v))
                family = kind[:-len(view)]
                if family in YARD_HOMES:
                    lot = translate(box(*self.layout.models[kind][1]),x,y)
                    self.house_yard(family,view,(x,y),lot,i+1,setbacks,access)
                    i += 1

        for i,(block,(family,view,point,_,lot)) in enumerate(zip(self.layout.blocks,self.layout.lots)):
            self.block = block
            l,n,r,s = lot.bounds
            if family in YARD_HOMES:
                self.house_yard(family,view,point,lot,i,setbacks,access)
            elif family in ('HarborIcePlant','BoatRepairShed','DockFishMarket'):
                for kind,q,face in [('CoiledHawser',(r+37,s-4),1),('CrabPot',(r+78,s-8),2),('HandTruck',(l-24,s+3),0)]:
                    self.add(kind,q,face)
            elif family in ('CommunityClinic','IslandPostOffice','Motel'):
                self.add('PerforatedBench',(l+31,s+26))
                self.add('DoubleAgapanthus',(r+19,s+10))

    def landscape(self):
        # Sheltered edges carry tidal plants. Inland woods form irregular stands
        # interspersed with clearings; each stand is kept outside lots and streets.
        shore = self.layout.tidal_survey
        for station in np.arange(70,shore.length,271):
            p = np.array(shore.interpolate(station).coords[0])
            t = np.array(shore.interpolate((station+3)%shore.length).coords[0])-p
            t /= np.linalg.norm(t)
            n = np.array([-t[1],t[0]])
            if not self.layout.land.covers(Point(p+n*8)):
                n *= -1
            if self.bathing_shore.covers(Point(p)) or self.layout.land.boundary.distance(Point(p))>3:
                continue
            self.block = 'MangroveShore' if n@[.7,.7]>.3 else 'RockyShore'
            if self.block == 'MangroveShore':
                for k,kind in enumerate(('MangroveSeedling','RedMangrove','SeagrassBed')):
                    self.add(kind,p-n*(32+20*k)+t*(k*42-48),terrain='water')
            else:
                self.add('Limestone',p+n*12,frame=int(station/271)%3)
                self.add('SeaGrape',p+n*96,terrain='grass')
        fixtures = STRtree(self.signal_views + [
            street_view(kind, pt) for kind, pt, _, _ in self.props
            if kind in STREET_VIEWS and 'street_props' in self.assets[kind].parts])
        left,top,right,bottom = self.layout.grass.bounds
        for y in np.arange(top,bottom,416):
            for x in np.arange(left,right,491):
                q = np.array([x,y])+self.rng.integers(-190,191,2)
                if not self.layout.woodland_survey.covers(Point(q)) or self.rng.random()<.28:
                    continue
                u,v = q/32+[650,480]
                if u<485:
                    self.block='HarborGroves'
                    kinds=('LiveOak','Kumquat','Hibiscus','SawPalmetto')
                elif v>525:
                    self.block='CanalGardens'
                    kinds=('SilkTree','LiveOak','BlueFescue','SawPalmetto')
                else:
                    self.block='CapeGroves'
                    kinds=('SeaGrape','CoconutPalm','BroadSaltScrub','DwarfAgave')
                for i in range(int(self.rng.integers(3,8))):
                    kind = kinds[i%len(kinds)]
                    point = q+self.rng.integers(-100,101,2)
                    crown = street_view(kind, point)
                    if crown is None or not len(fixtures.query(crown, predicate='intersects')):
                        self.add(kind, point, terrain='grass')

    def frontages(self, east_side, homes):
        for i,(family,view,pos,_,lot) in enumerate(self.layout.lots):
            self.block = self.layout.blocks[i]
            if self.block in BEACH_COURTS:
                continue
            if pos in self.layout.fuel_courts:
                # The shop's two short-stay spaces run beside the pump lane.
                # Its loading area and refuse bin are part of the station scene.
                x, y = pos
                for edge in (-165, -125, -85):
                    self.ground.append((self.phase, self.block, 'paint', box(x+edge,y+42,x+edge+2,y+82)))
                continue
            direction = FACINGS.get(view, (1,0) if family in east_side else (-1,0))
            face = {(0,1):0,(0,-1):1,(-1,0):2,(1,0):3}[direction]
            forward = np.array(direction)
            across = np.array([forward[1],-forward[0]])
            corners = np.array(lot.exterior.coords[:-1])
            front = forward*max(corners@forward) + across*np.mean(corners@across)
            half = np.ptp(corners@across)/2
            if family in SERVICE:
                entries = SERVICE[family]
            elif family in homes:
                entries = [('PostMailbox','GardenHose'),(),('PostMailbox','WheelieBin'),
                           ('FoldingPatioChair',),('SawPalmetto','PostMailbox')][i%5]
            elif family in {'FireRescue','AutoRepair','GasStation'}:
                entries = ('Hydrant','CommercialDumpster')
            else:
                entries = ('StreetLitterBin',) if i%2 else ('SawPalmetto',)
            for j,kind in enumerate(entries):
                sign = -1 if (i+j)%2 else 1
                rotate = None if kind in {'StreetTree','StreetLitterBin','StreetBench','StreetLamp','RoyalPalm','SawPalmetto'} else face
                for side in (sign,-sign):
                    for lateral,depth in [(half-13,17),(half+18,6),(half+26,-18),
                                          (half+35,-39),(half-18,36),(half+19,36)]:
                        q = front + across*side*lateral + forward*depth
                        # These side-facing yards meet tall clipped hedges at the front corners.
                        # Keep the fittings on the house side of the hedge ends.
                        q = np.array(FRONTAGE_SITES.get((kind,*np.rint(q)),q))
                        if (kind not in ('WheelieBin','GardenHose') or self.clear_view(kind,q)) and self.add(kind,q,rotate):
                            if kind == 'BikeRack' and family == 'BikeRental' and self.block == 'MarketCross':
                                self.props[-1] = ('HoopRack',self.props[-1][1],None,None)
                            if kind == 'BikeRack' and rotate == 0:
                                self.bike_bay(q)
                            break
                    else:
                        continue
                    break
            # Give busy public frontages a distinct paved threshold, spanning the doors.
            if family in {'RioCinema','DecoBeachHotel','DockFishMarket','HarborIcePlant','CubanBakery','IslandBusStation'}:
                pts = [front+across*s*(half-4)+forward*t for s,t in [(-1,-3),(1,-3),(1,35),(-1,35)]]
                self.patch('concrete' if family in {'DockFishMarket','HarborIcePlant','IslandBusStation'} else 'brick',
                           box(*np.min(pts,axis=0),*np.max(pts,axis=0)))
            if family == 'FireRescue':
                nearest = min(self.layout.streets.values(),key=lambda s:s.line.distance(Point(front)))
                curb = nearest.line.interpolate(nearest.line.project(Point(front)))
                q = np.array(curb.coords[0])-forward*(nearest.width/2-16)
                cells = [(0,n,29,n,3,16384) for n in range(3)] if forward[0] else [(n,0,29,n,3,0) for n in range(3)]
                self.tiles('FireLane',q-([16,48] if forward[0] else [48,16]),cells)

    def bike_bay(self, rack):
        origin = rack-[52,24]
        self.tiles('CyclePaving',origin,[(x,0,30,x,0,0) for x in range(3)])
        self.tiles('CyclePaint',origin+[0,9],[(x,0,30,x,2,0) for x in range(3)])

    def write(self):
        counts = Counter()
        objects = ['[gd_scene format=4]','']
        for kind in sorted({p[0] for p in self.props}):
            path = self.assets[kind].relative_to(ROOT.parents[1]).as_posix()
            objects.append(f'[ext_resource type="PackedScene" path="res://{path}" id="{kind}"]')
        objects.append('[ext_resource type="Texture2D" path="res://street_props/street_wear/snagged_fence.png" id="SnaggedFence"]')
        regions = bake_street_plates(self.street_names.values(), ROOT/'street_plates.png')
        objects.append('[ext_resource type="Texture2D" path="res://world/main_island/street_plates.png" id="StreetPlates"]')
        objects.append('[ext_resource type="Texture2D" path="res://street_props/marina/coastal/NetWharf_BareDeck.png" id="BareWharfDeck"]')
        objects.append('[ext_resource type="PackedScene" path="res://vegetation/spanish_moss/SpanishMoss.tscn" id="SpanishMoss"]')
        for finish in sorted(set(self.gate_finishes.values())):
            objects.append(f'[ext_resource type="Texture2D" path="res://street_props/boundaries/{finish}_gate.png" id="{finish}GateArt"]')
        objects.extend(['','[node name="StreetScenery" type="Node2D"]','y_sort_enabled = true'])
        for block in dict.fromkeys(self.blocks):
            objects.extend(['',f'[node name="{block}" type="Node2D" parent="."]','y_sort_enabled = true'])
            if block in self.court_routes:
                approach,gate,inside,bounds,opened = self.court_routes[block]
                objects.extend([f'metadata/approach = PackedVector2Array({coords(approach)})',
                                f'metadata/gate = Vector2({coords([gate])})',
                                f'metadata/inside = Vector2({coords([inside])})',
                                f'metadata/bounds = PackedFloat32Array({coords([bounds])})',
                                f'metadata/public_access = {str(opened).lower()}'])
        for index,(block,(kind,point,face,frame)) in enumerate(zip(self.blocks,self.props)):
            counts[kind] += 1
            if kind == "StopSign" and replaces_stop_sign(point):
                continue
            # These two fuel courts have a rear dumpster; the apartment has a shared bin enclosure.
            site = (block, kind, *np.rint(point))
            if site in {("MarshRoad", "CommercialDumpster", -3718, 5723),
                        ("LagoonRoad", "CommercialDumpster", 8272, 94),
                        ("CapeHighStreet", "WheelieBin", 8029, -1659)}:
                continue
            if site == ("RidgeRoad", "ResidentialShortArm", 7593, -6670):
                point = (7509, -6670)
            if site == ("RetailCross", "StreetLitterBin", 1689, 4335):
                block, point = "ShorebirdCommonCourt1", (10293, -1184)
            objects.extend(['',f'[node name="{kind}{counts[kind]}" parent="{block}" instance=ExtResource("{kind}")]',
                            f'position = Vector2({coords([point])})'])
            half = (kind,tuple(point)) in self.half_bays
            if half:
                objects.append('half_span = true')
            objects.extend(self.life_options.get(index, ()))
            if index in self.court_edges:
                objects.append('metadata/court_edge = true')
            if index in self.boundary_owners:
                objects.append(f'metadata/yard = Vector2({coords([self.boundary_owners[index]])})')
            if (kind,tuple(point)) in self.court_options:
                key,value = self.court_options[kind,tuple(point)]
                objects.append(f'{key} = {value}')
            if (kind,tuple(point)) in self.hedge_runs:
                objects.append(f'run_modules = {self.hedge_runs[kind,tuple(point)]}')
            if links := self.hedge_links.get((kind,tuple(point))):
                objects.append(f'connected_ends = {links}')
            if kind == 'PedestrianRail':
                objects.append(f'piece = {self.rail_pieces[point]}')
            if face is not None:
                objects.append(f'facing = {face}')
            if frame is not None:
                objects.append(f'frame = {frame}')
            if kind == "LiveOak" and tuple(point) in {(1344,64), (2368,32), (9312,463), (-14744,8935), (-11696,9646)}:
                objects.extend(["", f'[node name="SpanishMoss" parent="{block}/LiveOak{counts[kind]}/Art" instance=ExtResource("SpanishMoss")]'])
            if kind == 'StreetNames':
                region = regions[self.street_names[tuple(point)]]
                objects.extend(['', f'[node name="Art" parent="{block}/{kind}{counts[kind]}"]',
                                'texture = ExtResource("StreetPlates")', 'hframes = 1',
                                'region_enabled = true', f'region_rect = Rect2{region}'])
            if kind == 'ChainLinkPanel' and tuple(point) == (-13426,7312):
                objects.extend(['',f'[node name="Art" parent="{block}/{kind}{counts[kind]}"]',
                                'texture = ExtResource("SnaggedFence")'])
            if kind == 'NetWharf' and block == 'HarborNetLanding':
                objects.extend(['',f'[node name="Deck" parent="{block}/{kind}{counts[kind]}"]',
                                'texture = ExtResource("BareWharfDeck")'])
            if kind in RUN_MODULES:
                key = kind, tuple(point)
                piece = int(self.court_options[key][1])
                count = self.hedge_runs.get(key, 1)
                links = self.hedge_links.get(key, 0)
                path = f'{block}/{kind}{counts[kind]}'
                objects.extend(packed_hedge_art(path, piece, count, links, half))
            elif kind == 'GardenGate':
                path = f'{block}/{kind}{counts[kind]}'
                objects.extend(['',f'[node name="Art" parent="{path}"]'])
                if finish := self.gate_finishes.get(tuple(point)):
                    objects.append(f'texture = ExtResource("{finish}GateArt")')
                objects.append(f'frame = {int(self.court_options[kind,tuple(point)][1]=="true")}')
        (ROOT/'StreetScenery.tscn').write_text('\n'.join(objects)+'\n')
        ground = ['[gd_scene format=4]','',
                  '[ext_resource type="PackedScene" path="res://world/main_island/SurfaceJoins.tscn" id="joins"]',
                  '[ext_resource type="TileSet" path="res://ground/ground_tileset.tres" id="tiles"]',
                  '[ext_resource type="ShaderMaterial" path="res://vegetation/st_augustine_grass/mown.tres" id="mat_lawn"]',
                  '[ext_resource type="Shader" path="res://world/main_island/frontage_paving.gdshader" id="tile"]']
        used = sorted({k for _,_,k,_ in self.ground if k not in FLAT})
        for kind in used:
            ground.append(f'[ext_resource type="Texture2D" path="res://ground/{SURFACES[kind][0]}.png" id="{kind}"]')
        for kind in used:
            if kind == "lawn":
                continue
            _,x,y,_ = SURFACES[kind]
            variety = kind in ('needles','mulch','damp','gravel')
            if variety:
                x,y = 3,0
            ground.extend(['',f'[sub_resource type="ShaderMaterial" id="mat_{kind}"]','shader = ExtResource("tile")',
                           f'shader_parameter/tile_origin = Vector2({32*x}, {32*y})'])
            if kind in ('sandtrail','sandmargin'):
                ground.append('shader_parameter/variants = 4.0')
            if kind in ('stone','concrete'):
                ground.append('shader_parameter/repeat_size = Vector2(64, 64)')
            if variety:
                ground.extend(['shader_parameter/variants = 3.0','shader_parameter/variant_step = Vector2(0, 32)'])
        ground.extend(['','[node name="StreetSurfaces" type="Node2D"]'])
        groups = [(phase,block) for phase,block,_,_ in self.ground]
        # Private apron scraps at bends must end at the outside of the public
        # walk. Keep flush road openings and all parking markings on top of it.
        phases = dict.fromkeys(phase for phase,_ in groups)
        for phase in [*(p for p in phases if p not in ('Footways','Pullouts')),'Footways','Pullouts']:
            ground.extend(['',f'[node name="{phase}" type="Node2D" parent="."]'])
        ground.append('[node name="SurfaceJoins" parent="." instance=ExtResource("joins")]')
        groups.extend(('Markings',block) for block,_,_,_ in self.marks)
        ground.append('[node name="Markings" type="Node2D" parent="."]')
        for phase,block in dict.fromkeys(groups):
            ground.extend(['',f'[node name="{block}" type="Node2D" parent="{phase}"]'])
        for i,(phase,block,kind,poly) in enumerate(self.ground):
            ground.extend(['',f'[node name="Paving{i+1}" type="Polygon2D" parent="{phase}/{block}"]'])
            if kind in FLAT:
                ground.extend([f'color = {colour(FLAT[kind])}',f'metadata/ground_material = &"{kind}"'])
            else:
                ref = "ExtResource" if kind == "lawn" else "SubResource"
                ground.extend([f'texture = ExtResource("{kind}")',f'material = {ref}("mat_{kind}")',
                               f'color = {colour(SURFACES[kind][3])}'])
            ground.append(f'polygon = PackedVector2Array({coords(poly.exterior.coords[:-1])})')
        for i,(block,name,pos,data) in enumerate(self.marks):
            ground.extend(['',f'[node name="{name}{i+1}" type="TileMapLayer" parent="Markings/{block}"]',
                           f'position = Vector2({coords([pos])})','tile_set = ExtResource("tiles")',
                           f'tile_map_data = PackedByteArray("{data}")'])
        (ROOT/'StreetSurfaces.tscn').write_text('\n'.join(ground)+'\n')
        print(f'{len(self.props)} scenery instances, {len(counts)} kinds, {len(self.marks)} marked surfaces')


def packed_hedge_art(path, piece, count, links, half):
    """Persist the visible run so reopening a map never depends on a tool redraw."""
    vertical = piece == 1
    if count > 1 and vertical:
        yield 'y_sort_enabled = true'
    first = 6 + piece if count > 1 and not links & 1 else piece
    for name in ('Art', 'Shade'):
        yield ''
        yield f'[node name="{name}" parent="{path}"]'
        if half:
            cell_height,offset = (36,-25) if name=='Art' else (20,-10)
            yield 'hframes = 1'
            yield 'vframes = 1'
            yield 'region_enabled = true'
            yield f'region_rect = Rect2(8, 0, 16, {cell_height})'
            yield f'offset = Vector2(-8, {offset})'
        else:
            yield f'frame = {first}'
    if count == 1:
        return
    cells = bytearray(b'\0\0')
    for i in range(1, count):
        col = 8 + piece if i == count-1 and not links & 2 else piece
        x, y = (0, i) if vertical else (i, 0)
        cells.extend(struct.pack('<hhHHHH', x, y, 0, col, 0, 0))
    data = base64.b64encode(cells).decode()
    for name in ('RunArt', 'RunShade'):
        yield ''
        yield f'[node name="{name}" parent="{path}"]'
        if vertical:
            yield 'y_sort_enabled = true'
        yield f'tile_map_data = PackedByteArray("{data}")'


def build_scenery(layout, east_side, homes):
    scenery = Streetscape(layout)
    scenery.side_drives = plan_side_drives(scenery,east_side)
    scenery.sidewalks()
    scenery.phase = 'Courts'
    scenery.marina()
    scenery.beach()
    scenery.crossings(CROSSINGS, rails=True)
    scenery.crossings(SIDEWALK_CROSSINGS)
    scenery.public_parcels()
    scenery.bay_walk()
    scenery.established_courts, easements = existing_courts()
    regular_lots = scenery.fixed
    scenery.fixed = STRtree([*regular_lots.geometries,*easements])
    scenery.frontages(east_side, homes)
    scenery.greens()
    pads = build_outbuildings(scenery, east_side)
    scenery.gardens()
    print(f'{scenery.yard_count} residential lots with {scenery.yard_run_count} boundary runs')
    scenery.junction_signs()
    scenery.roadside()
    scenery.fixed = regular_lots
    build_interiors(scenery)
    scenery.ground.extend(pads)
    for _,_,material,pad in pads:
        layout.parcel_chart.append((pad.exterior.coords,'#c6ba9f' if material=='gravel' else '#c1bdae'))
    # Keep fishing gear off the landing throat and the beach through-route.
    shoreside = {
        'HarborNetLanding': [('FishCleaningTable', -48, 66), ('CrabPot', -100, 61)],
        'BayNetLanding': [('CoiledHawser', 59, 45), ('HandTruck', 88, 76)],
        'SouthIslandLaunch': [('PaddleboardRack', 65, -72)],
        'LagoonLaunch': [('TowelRail', 90, -118)],
        'WestHarborMooring': [('BaitBucket', 155, 32)],
    }
    for name, kind, origin, facing, _ in coastal_landings(layout.land):
        scenery.block = name
        scenery.emit(kind, origin, facing, None)
        for prop, dx, dy in shoreside.get(name, ()):
            if not scenery.add(prop, (origin[0]+dx, origin[1]+dy)):
                raise ValueError(f'{name}: obstructed shoreside {prop}')
    scenery.landscape()
    furnish_houses(scenery)
    scenery.landmark_props()
    scenery.district_fittings()
    scenery.open_crossing_curbs()
    for block, kind in GANG_COURTS.items():
        scenery.block = block
        left, top, right, bottom = scenery.court_routes[block][3]
        scenery.emit(kind, ((left+right)/2, (top+bottom)/2), None, None)
    scenery.write()
