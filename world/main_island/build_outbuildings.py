"""Fit accessory structures to the usable side or back of an existing lot."""
from collections import defaultdict
from zlib import crc32

from shapely.geometry import LineString, Point, box
from shapely.ops import nearest_points
from shapely.strtree import STRtree

from build_commercial import districts

from build_map import ROOT

MODELS = {'ToolShed': 'tool_shed','YardCarport':'yard_carport','ServiceCanopy':'service_canopy','BinEnclosure':'bin_enclosure'}
HOUSES = {'MobileHome','ConchCottage','CarportBungalow','CanalVilla','CanalStiltHouse'}

SHOPS = {'CubanBakery','HardwareFlats','ShopfrontFlats','ShopRow','Laundromat','ProduceMarket',
         'CornerBooks','CornerMart','WalkupCoffee','Diner','SurfShop','BikeRental','DockFishMarket',
         'IslandPostOffice','BoatRepairShed','HarborIcePlant','MarinaOffice','PalmNursery'}

SHARED_HOUSING = {'CourtyardApartments','CourtyardRentals','UrbanTownhouses','BayResidences'}


def register_assets(scene):
    for kind, directory in MODELS.items():
        scene.assets[kind] = ROOT.parents[1]/'buildings'/directory/(kind+'.tscn')


def side_sites(lot, front, width, depth, seed):
    left, top, right, bottom = lot.bounds
    fx,fy = front
    side = -1 if seed%2 else 1
    directions = [(side*fy,side*fx),(-side*fy,-side*fx),(-fx,-fy)]
    for dx,dy in directions:
        for gap in (19,50,85):
            for fraction in (.58,.27,.79):
                if dx:
                    x = right+width/2+gap if dx>0 else left-width/2-gap
                    y = top+(bottom-top)*fraction
                else:
                    x = left+(right-left)*fraction
                    y = bottom+depth+gap if dy>0 else top-gap-36
                yield round(x),round(y)


def build_outbuildings(scene, east_side):
    # A site may be physically free yet hidden by the facade in front of it.
    layout = scene.layout
    houses = [(family+view,*origin) for family,view,origin,_,_ in layout.lots]
    houses.extend((kind,x,y) for district in districts() for _,kind,x,y,parent,_ in district.objects
                  if not parent and kind in layout.models)
    silhouettes = []
    for kind,x,y in houses:
        left,_,right,bottom = layout.models[kind][1]
        silhouettes.append(box(x+left,y+layout.roof_tops[kind],x+right,y+bottom))
    roofs = STRtree(silhouettes)
    previous = defaultdict(list)
    pads = []
    # Longitudinal curbside pullouts already provide an unobstructed driving
    # aisle and rear walkway. Posts sit inside the marked bay at its four corners.
    small_vehicles = {'Pickup','FullsizeSedan','MarinaCart','ExecutiveSedan','Roadster',
                      'CompactSedan','RetroMicrocar','BeachCruiser','StationWagon'}
    for bay in scene.layout.bays:
        if bay.vertical:
            continue
        for vehicle,x,y in bay.stalls():
            if vehicle not in small_vehicles:
                continue
            foot = box(x-51,y-18,x+51,y+18)
            if bay.asphalt.covers(foot):
                scene.block = bay.block
                scene.emit('YardCarport',(x,y+16),None,None)
                scene.reserve(foot)
                break
    for block,(family,view,origin,_,lot) in zip(scene.layout.blocks,scene.layout.lots):
        scene.block = block
        seed = crc32(f'{block}/{family}/{tuple(origin)}'.encode())
        front = {'Front':(0,1),'Back':(0,-1)}.get(view,(1,0) if family in east_side else (-1,0))
        candidates = []
        if family in HOUSES and seed%100<26:
            candidates.append(('ToolShed',76,32,'gravel',30))
        if family in SHOPS and seed%100<53:
            candidates.append(('ServiceCanopy',86,26,'concrete',32))
        if (family in SHOPS or family in SHARED_HOUSING) and (seed//100)%100<46:
            candidates.append(('BinEnclosure',92,30,'concrete',28))
        for kind,width,depth,material,apron in candidates:
            for x,y in side_sites(lot,front,width,depth,seed):
                upper = box(x-width*.32,y-55,x+width*.32,y-24)
                if len(roofs.query(upper,predicate='intersects')):
                    continue
                pad = box(x-width/2-4,y-depth-5,x+width/2+4,y+apron)
                # Connect the open side of the apron to the edge of this lot.
                # Keep a slim clearance from the foundation so fixed-lot checks apply.
                door = Point(x,y+apron/2)
                wall = nearest_points(lot,door)[0]
                link = LineString([door,wall]).buffer(12,cap_style='flat',join_style='bevel')
                pad = pad.union(link.difference(lot.buffer(1)))
                if not scene.layout.grass_test.covers(pad) or not scene.free(pad):
                    continue
                if any((x-a)**2+(y-b)**2<340**2 for a,b in previous[kind]):
                    continue
                scene.emit(kind,(x,y),None,None)
                if kind == 'ServiceCanopy':
                    equipment = 'HandTruck' if seed%3 else 'DrinkCrates'
                    scene.add(equipment,(x-24,y-6),0)
                scene.reserve(pad)
                previous[kind].append((x,y))
                pads.append(('OutbuildingAprons',block,material,pad))
                break
    return pads
