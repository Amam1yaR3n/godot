"""Fit back courts and gardens behind the frontages of the playable island."""
import json
from math import dist
from pathlib import Path
from zlib import crc32

import numpy as np
from shapely import get_parts, voronoi_polygons
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import polylabel, substring, unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

from boundary_materials import COURT_PROFILES, enclosure_material
from build_map import SCALE, polygons, world

# Survey centroids identify enclosed road faces, including concave blocks whose
# centroid lies outside their own perimeter. Roads and building lots define all borders.
BLOCKS = [
    (731,497,'CollegeCommon','grove'), (840,364,'RidgeOrchards','orchard'),
    (1015,218,'WindwardGardens','beach'), (512,751,'SouthBankAllotments','allotment'),
    (383,804,'SaltmeadowOrchards','orchard'), (860,248,'KeepersCommon','grove'),
    (892,402,'CapeHouseGardens','garden'), (931,208,'LighthouseOrchards','orchard'),
    (627,479,'InletGardens','grove'), (418,708,'GrowersFields','allotment'),
    (881,335,'CapeOrchards','orchard'), (610,719,'ReedGardens','allotment'),
    (916,460,'LagoonCourts','beach'), (597,566,'FoundryYards','service'),
    (588,660,'CanalOrchards','orchard'), (968,272,'StrandGuestGardens','beach'),
    (245,794,'OldTownGardens','garden'), (256,823,'CottageAllotments','allotment'),
    (966,447,'ShorebirdCommon','grove'), (1040,265,'DuneCottages','beach'),
    (655,514,'CollegeCourts','civic'), (462,740,'PalmOrchards','orchard'),
    (675,430,'BluffCommon','grove'), (820,460,'GroveGardens','garden'),
    (406,754,'NurseryGardens','allotment'), (669,632,'ExchangeCourts','civic'),
    (250,761,'MarketStores','service'), (168,797,'SlipwayYards','quay'),
    (487,694,'CitrusPlots','orchard'), (964,301,'StrandCourts','beach'),
    (685,604,'LibraryCourts','civic'), (729,433,'BayTerraceGardens','garden'),
    (690,679,'SouthMarketStores','service'), (322,794,'TowerGardens','garden'),
    (323,759,'MarketHouseCourts','civic'), (645,677,'CivicServiceCourt','service'),
    (554,686,'CanalAllotments','allotment'), (1059,237,'DuneHouseGardens','beach'),
    (640,599,'ExchangeMews','civic'), (785,435,'TerraceMews','garden'),
    (640,561,'LibraryGarden','civic'), (602,619,'ExchangeDelivery','service'),
    (1029,302,'BathhouseGarden','beach'), (664,660,'CivicGarden','garden'),
    (152,764,'HarborStores','quay'), (934,237,'CapeGateGarden','garden'),
    (199,760,'ChapelBeds','garden'), (280,735,'FishLaneStores','quay'),
    (697,642,'ClinicMews','civic'), (251,745,'QuayStores','quay'),
    (598,637,'ExchangeArcade','civic'), (584,611,'StationYard','service'),
]

# Use the existing surveyed floor, boundary and public approach of each gathering place.
GANG_COURTS = {
    'FoundryYardsCourt1': 'FoundryMotorCourt',
    'SlipwayYardsCourt1': 'SlipwayNetCourt',
    'LagoonCourtsCourt1': 'LagoonClubDeck',
    'SaltmeadowOrchardsCourt3': 'SaltmeadowPackingYard',
    'CollegeCourtsCourt1': 'CollegeExchangeYard',
    'WindwardGardensCourt2': 'WindwardWashYard',
    'OldTownGardensCourt1': 'OldTownBocceGarden',
    'SouthBankAllotmentsCourt1': 'SouthBankNursery',
    'ShorebirdCommonCourt1': 'ShorebirdObservationGarden',
}

# Enclosed courtyard floor, doorway, canopy and underplanting.
USES = {
    'orchard': ('gravel',False,'Kumquat','BlueFescue'),
    'allotment': ('gravel',True,'Kumquat','Agapanthus'),
    'grove': ('gravel',True,'LiveOak','SawPalmetto'),
    'garden': ('stone',True,'Frangipani','Hibiscus'),
    'beach': ('wood',True,'CoconutPalm','BlueFescue'),
    'civic': ('brick',True,'OpenCrownTree','DoubleAgapanthus'),
    'service': ('concrete',False,'SilkTree','BlueFescue'),
    'quay': ('wood',False,'SeaGrape','BroadSaltScrub'),
    'harvest': ('gravel',False,'Kumquat','BlueFescue'),
}
# Larger blocks share their land between related uses, in walking order from the first court.
SECONDARY_USES = {
    'orchard': ('allotment','harvest','garden'), 'allotment': ('harvest','garden'),
    'beach': ('garden','grove'), 'grove': ('garden','civic','allotment'),
    'garden': ('grove',),
}
INK = {'lawn':'#95ad85','wood':'#c9b998','stone':'#d7ceba','brick':'#cba591',
       'gravel':'#c6ba9f','concrete':'#c1bdae','mulch':'#a58d70',
       'soil':'#bda58a','damp':'#958068'}


def surface(scene, material, shape, phase='BlockInteriors'):
    # The surveyed geometry is already clear of roads and reserved parcels.
    for part in polygons(shape):
        scene.ground.append((phase,scene.block,material,part))
        scene.layout.parcel_chart.append((part.exterior.coords,INK[material]))


def planted_beds(centers, spacing, radius, allowed):
    """Join consecutive plants in a row, leaving missed planting stations open."""
    if not centers:
        return
    breaks = [0] + [i for i in range(1,len(centers)) if dist(centers[i-1],centers[i]) > spacing+2]
    for start,end in zip(breaks,breaks[1:]+[len(centers)]):
        row = centers[start:end]
        axis = Point(row[0]) if len(row)==1 else LineString(row)
        yield axis.buffer(radius,quad_segs=2).intersection(allowed)


def sidewalk_route(center, width, height, face, walkable, sidewalk):
    """Find a clear gate approach from a real inside curb through a gap in the houses."""
    x,y = center
    plot = box(x-width/2,y-height/2,x+width/2,y+height/2)
    for side in sorted((-1,1), key=lambda k:face.boundary.distance(Point(x,y+k*height/2))):
        gate = (x,y+side*height/2)
        outside = (x,gate[1]+side*54)
        inside = (x,gate[1]-side*32)
        usable = prep(walkable.difference(plot.buffer(39)))
        for curb in sorted(sidewalk, key=lambda q:(q[0]-x)**2+(q[1]-y)**2):
            for bend in (None,(outside[0],curb[1]),(curb[0],outside[1])):
                approach = [curb,outside] if bend is None else [curb,bend,outside]
                lane = LineString(approach)
                if (usable.covers(lane) and walkable.covers(LineString([outside,inside]))):
                    return side, approach, gate, inside
    return None


def court_site(space, face, walkable, sidewalk):
    # Largest inscribed circles avoid pinching an entrance at a narrow rear corner.
    for patch in sorted(get_parts(space),key=lambda p:-p.area):
        if patch.area < 120*105:
            continue
        point = polylabel(patch,tolerance=12)
        center = (round(point.x),round(point.y))
        x,y = center
        for width,height in [(528,320),(432,280),(336,220),(240,160),(144,100)]:
            envelope = box(x-width/2-12,y-height/2-12,x+width/2+12,y+height/2+12)
            if patch.covers(envelope):
                route = sidewalk_route(center,width,height,face,walkable,sidewalk)
                if route:
                    return center,width,height,route
    return None


def enclose(scene, center, width, height, boundary, opened, side):
    x,y = center
    left,top = int(x-width/2),int(y-height/2)
    right,bottom = left+width,top+height

    def place(pt, frame, count=1):
        scene.emit(boundary,pt,None,None)
        scene.court_options[boundary,pt] = ('piece',str(frame))
        if count > 1:
            scene.hedge_runs[boundary,pt] = count
            scene.hedge_links[boundary,pt] = 3

    def horizontal(start, end, level):
        count,remainder = divmod(int(end-start),32)
        if count:
            place((start+16,level),0,count)
        if remainder:
            # A 48px gate and the native 32px bays meet on a half-bay.
            assert remainder == 16
            pt = (end-8,level)
            place(pt,0)
            scene.half_bays.add((boundary,pt))

    for edge,high,low in ((left,3,2),(right,4,5)):
        place((edge,top),high)
        place((edge,bottom),low)
        place((edge,top+20),1,height//20-1)
    gate_level = y + side*height/2
    for level in (top,bottom):
        if level == gate_level:
            horizontal(left+16,x-24,level)
            horizontal(x+24,right-16,level)
            pt = (x-24,level)
            gate_finish = 'SteelPaling' if boundary=='PrecastWall' else boundary
            if gate_finish in ('SteelPaling','CedarSlatRail','PicketPanel','CrossBracePanel','PierRail'):
                scene.gate_finishes[pt] = gate_finish
            scene.emit('GardenGate',pt,None,None)
            scene.court_options['GardenGate',pt] = ('open','true' if opened else 'false')
        else:
            horizontal(left+16,right-16,level)


def furnish(scene, use, center, width, height, side):
    x,y = center
    floor_type,_,tree,shrubs = USES[use]
    plot = box(x-width/2,y-height/2,x+width/2,y+height/2)
    surface(scene,floor_type,plot)
    # Keep the gate axis clear for a person or hand cart. At narrow sites
    # leave just the planted beds or stored goods on each side.
    dx,dy = width/4,height/4
    rear = y-side*dy
    front = y+side*dy
    left,right = x-dx,x+dx
    if width < 240:
        small = {'quay':('StackedCrabPots','HandTruck'),'service':('DrinkCrates','HandTruck')}
        a,b = small.get(use,(tree,shrubs))
        scene.add(a,(left,rear))
        scene.add(b,(right,front))
    elif use in ('orchard','allotment'):
        # End each planted row before the gate aisle and the cart landing.
        inset = plot.buffer(-21,join_style='round')
        landing = box(x-32,min(y,front+side*dy),x+width/2,max(y,front+side*dy))
        bed = inset.difference(landing.buffer(10,quad_segs=2))
        crop = tree if use=='orchard' else 'Agapanthus'
        for row,cy in enumerate(range(round(y-height/2+46),round(y+height/2-25),78)):
            planted = []
            for cx in range(round(x-width/2+53+row%2*24),round(x+width/2-38),80):
                if abs(cx-x)>35 and bed.covers(box(cx-25,cy-15,cx+25,cy+15)):
                    if scene.add(crop if use=='orchard' or row%2==0 else 'Hibiscus',(cx,cy)):
                        planted.append((cx,cy))
            for strip in planted_beds(planted,80,18,bed):
                surface(scene,'soil' if use=='orchard' else 'damp',strip)
        scene.add('GardenHose',(right,front))
        scene.add('DrinkCrates' if use=='orchard' else 'HandTruck',(right+31,front))
    elif use=='harvest':
        landing = box(x-width*.46,y-height*.38,x-width*.08,y+height*.38)
        surface(scene,'wood',landing)
        for kind,pt in [('DrinkCrates',(left,rear)),('DrinkCrates',(left-20,y)),
                        ('HandTruck',(left,front)),('GardenHose',(right,front))]:
            scene.add(kind,pt)
    elif use in ('quay','service'):
        items = ('StackedCrabPots','CoiledHawser','FishCleaningTable') if use=='quay' else (
                 'DrinkCrates','HandTruck','CommercialDumpster')
        start = len(scene.props)
        for kind,pt in zip(items,[(right,rear),(right-24,y),(right,front)]):
            scene.add(kind,pt)
        if width>=336:
            scene.add('PortableCooler' if use=='quay' else 'WheelieBin',(x+width*.41,front))
        if len(scene.props)>start:
            stations = MultiPoint([pt for _,pt,_,_ in scene.props[start:]])
            apron = stations.envelope.buffer(30,cap_style='square',join_style='mitre')
            surface(scene,'concrete' if use=='quay' else 'gravel',apron.intersection(plot))
    else:
        # One shaded planted side and one working terrace, with a clear aisle between.
        bed = box(x-width*.45,y-height*.39,x-width*.09,y+height*.39)
        surface(scene,'mulch' if use=='beach' else 'lawn',bed)
        scene.add(tree,(left,rear))
        scene.add(shrubs,(left-dx*.36,front))
        if width>=336:
            scene.add(shrubs,(left+dx*.34,front+side*12))
        if use=='beach':
            scene.add('BeachUmbrella',(right,rear))
            scene.add('FoldingLounger',(right-22,rear+42))
            scene.add('FoldingLounger',(right+22,rear+42))
            scene.add('PicnicTable',(right,front))
        elif use=='grove':
            if scene.add('LiveOak',(right,rear)):
                surface(scene,'mulch',Point(right,rear).buffer(29,quad_segs=4))
            scene.add('PicnicTable',(right,front))
            scene.add('DrinkingFountain',(right+dx*.45,y))
        else:
            scene.add('PerforatedBench',(right,front))
            scene.add('DrinkingFountain' if use=='civic' else 'PatioTable',(right,rear))
            if width>=336:
                scene.add('BikeRack' if use=='civic' else 'GardenHose',(right+dx*.42,y))
        for dx in (-45,-13,35):
            site = (x+dx,y+side*(height/2-20))
            if scene.clear_view('CourtyardLamp', site) and scene.add('CourtyardLamp', site):
                break
    return plot


def landscapes(scene, shape, use):
    # Holdings determine where rows, tree groups and work areas fit. Unworked
    # ground stays continuous across their survey boundaries.
    rng = np.random.default_rng(crc32(scene.block.encode()))
    tree, shrub = USES[use][2:]
    farm = use in ('orchard','allotment')
    # Preserve the survey's weighted slots so ground edits keep established plant positions.
    holdings = {
        'orchard': ('rows','rows','meadow','shelterbelt'),
        'allotment': ('rows','rows','rows','meadow'),
        'grove': ('trees',)*4, 'garden': ('trees','trees','trees','bench'),
        'beach': ('trees','trees','trees','bench'), 'civic': ('stone','trees','brick','trees'),
        'quay': ('gravel','trees','wood'), 'service': ('gravel','concrete','trees'),
    }[use]
    for part in get_parts(shape):
        if part.geom_type!='Polygon' or part.area<1800:
            continue
        left, top, right, bottom = part.bounds
        # Seed at parcel scale, in local coordinates. Clip each holding to the
        # actual residual space around houses, private courts and through paths.
        seeds = [(x+rng.uniform(-150,150),y+rng.uniform(-110,110))
                 for x in np.arange(left-120,right+520,565)
                 for y in np.arange(top-100,bottom+390,417)]
        cells = get_parts(voronoi_polygons(MultiPoint(seeds),extend_to=part.envelope))
        for cell in cells:
            if not cell.intersects(part):
                continue
            holding = part.intersection(cell.buffer(-rng.uniform(12,27)))
            holding = holding.buffer(-24,quad_segs=2).buffer(24,quad_segs=3)
            for plot in get_parts(holding):
                if plot.area<2500:
                    continue
                activity = rng.choice(holdings)
                l,t,r,b = plot.bounds
                plantable = plot
                axis = None
                # A cart crosses the productive holding on a compacted headland.
                # Both wheel marks reach its margin. Trees and beds give it room.
                if farm and plot.area>80000 and activity!='meadow':
                    fraction = rng.uniform(.25,.64)
                    if r-l>b-t:
                        y = t+(b-t)*fraction
                        axis = LineString([(l-44,y+25),((l+r)/2,y),(r+44,y-13)])
                    else:
                        x = l+(r-l)*fraction
                        axis = LineString([(x-24,t-44),(x,(t+b)/2),(x+15,b+44)])
                    track = axis.buffer(20,quad_segs=2).intersection(plot)
                    plantable = plot.difference(track.buffer(8))
                available = prep(plantable)
                field_margin = None
                if farm and plot.area>65000 and rng.random()<.58:
                    field_margin = (rng.choice((-1,1)), rng.uniform(155,290))
                before = len(scene.props)
                if activity=='rows':
                    # Each grower chooses the length and direction of their rows.
                    vertical = (b-t) > (r-l)*1.2
                    length,depth = (b-t,r-l) if vertical else (r-l,b-t)
                    species = tree if use=='orchard' else rng.choice(('Agapanthus','Hibiscus','BlanketFlower'))
                    pitch = rng.uniform(77,116) if use=='orchard' else rng.uniform(55,78)
                    margins = []
                    for cross in np.arange(38,depth-18,rng.uniform(84,132)):
                        planted = []
                        for along in np.arange(rng.uniform(30,72),length-20,pitch):
                            x,y = (l+cross,t+along) if vertical else (l+along,t+cross)
                            if available.covers(box(x-26,y-16,x+26,y+16)) and scene.add(species,(x,y)):
                                planted.append((x,y))
                        for bed in planted_beds(planted,pitch,15,plantable):
                            surface(scene,'soil' if use=='orchard' else 'damp',bed)
                            if field_margin and not bed.is_empty:
                                west,north,east,south = bed.bounds
                                side,limit = field_margin
                                lo,hi = (north,south) if vertical else (west,east)
                                if hi-lo < 100:
                                    continue
                                fixed = (west if side<0 else east) if vertical else (north if side<0 else south)
                                fixed += side * (14 if vertical else 10)
                                start = (fixed,lo) if vertical else (lo,fixed)
                                margins.append((-side*fixed,start,min(hi,lo+limit)))
                    # Only plant shelter hedges along a real continuous crop bed.
                    # Work from the outermost row inward if the headland is occupied.
                    for _,start,end in sorted(margins):
                        if scene.yard_run('RoundedHedge',start,end,vertical,available):
                            break
                else:
                    # Leave civic paving/service aprons usable. Plant wooded
                    # plots in uneven groups with a canopy and an understory.
                    furnished = activity in ('bench','brick','wood','concrete','stone','gravel')
                    count = max(1,round(plot.area/(46000 if furnished else 15500)))
                    for _ in range(count):
                        x,y = rng.uniform(l,r),rng.uniform(t,b)
                        if not available.covers(box(x-36,y-23,x+36,y+23)):
                            continue
                        if furnished:
                            kind = {'quay':'CoiledHawser','service':'DrinkCrates'}.get(use,'ShortBench')
                            scene.add(kind,(x,y))
                        else:
                            canopy = 'SilkTree' if activity=='meadow' else tree
                            scene.add(canopy,(x,y))
                            for _ in range(int(rng.integers(2,5))):
                                dx,dy = rng.uniform(-70,70),rng.uniform(-43,43)
                                if available.covers(Point(x+dx,y+dy)):
                                    scene.add(shrub,(x+dx,y+dy))
                if len(scene.props)==before:
                    continue
                placed = [Point(pt) for _,pt,_,_ in scene.props[before:]]
                if use in ('civic','service','quay') and activity!='trees':
                    # Centre the hardstanding on the bench or stored goods.
                    # Join neighbouring stations into one rectangular apron.
                    # Survey clearances around fences and trees are not paving outlines.
                    pads = [box(p.x-46,p.y-27,p.x+46,p.y+27) for p in placed]
                    for group in get_parts(unary_union(pads)):
                        for pad in get_parts(group.envelope.intersection(plot)):
                            if any(pad.covers(p) for p in placed):
                                surface(scene,activity,pad)
                if axis is not None and activity=='rows' and len(placed)>=3:
                    stations = [axis.project(p) for p in placed]
                    if max(stations)-min(stations)<64:
                        continue
                    axis = substring(axis,max(0,min(stations)-20),min(axis.length,max(stations)+20))
                    track = axis.buffer(18,cap_style='round').intersection(plot)
                    surface(scene,'soil',track)
                    for offset in (-10,10):
                        wheel = axis.offset_curve(offset).buffer(5,quad_segs=2)
                        surface(scene,'gravel',wheel.intersection(plot))


def existing_courts():
    # These publicly accessible approaches and service courts predate the new
    # residential survey. Keep their gates at their established world locations.
    survey = json.loads(Path(__file__).with_name('courtyard_easements.json').read_text())
    sites,clearances = {},[]
    for block,records in survey.items():
        sites[block] = []
        for bounds,approach,gate in records:
            left,top,right,bottom = bounds
            side = 1 if gate[1]==bottom else -1
            inside = (gate[0],gate[1]-side*32)
            route = LineString([*approach,gate,inside])
            sites[block].append((((left+right)//2,(top+bottom)//2),right-left,bottom-top,
                                 (side,approach,gate,inside)))
            clearances.extend((box(*bounds).buffer(18),route.buffer(24,join_style='bevel')))
    return sites,clearances


def build_interiors(scene):
    layout = scene.layout
    # Keep existing businesses, trails, crossing landings, front walks and
    # all hand-set scenery clear before fitting the first yard.
    existing = list(scene.fixed.geometries)
    existing += list({id(p):p for cells in scene.taken.values() for p in cells}.values())
    existing += layout.crossings
    tree = STRtree(existing)
    home_ground = STRtree(scene.house_plots)
    faces = [Polygon(ring) for part in get_parts(layout.paved) for ring in part.interiors]
    scheduled = [f for f in faces if f.area>=16*SCALE**2]
    visited = set()
    yards = 0
    treated = 0
    for u,v,name,use in BLOCKS:
        face = min(scheduled,key=lambda f:f.centroid.distance(Point(world((u,v)))))
        if face.wkb in visited or face.centroid.distance(Point(world((u,v))))>2*SCALE:
            raise ValueError(f'Survey no longer matches the {name} block')
        visited.add(face.wkb)
        scene.block = name
        local = [existing[i] for i in tree.query(face,predicate='intersects')]
        obstacles = unary_union(local).buffer(24,quad_segs=2)
        walkable = face.buffer(-3).difference(obstacles)
        ground = face.buffer(-94).intersection(layout.grass).difference(obstacles)
        house_ids = home_ground.query(ground,predicate='intersects')
        ground = ground.difference(unary_union(home_ground.geometries[house_ids]))
        ground = ground.buffer(-19,quad_segs=2).buffer(15,quad_segs=2)
        ground = unary_union([p for p in get_parts(ground) if p.area>=1800])
        if ground.is_empty:
            continue
        treated += 1
        border = face.buffer(-18)
        sidewalk = [part.exterior.interpolate(d).coords[0] for part in get_parts(border)
                    for d in np.arange(0,part.exterior.length,32)]
        sidewalk = [q for q in sidewalk if walkable.covers(Point(q))]
        space = ground
        established = scene.established_courts.get(name)
        capacity = min(4, 1+int(ground.area/(1100*SCALE**2))) if established is None else len(established)
        for n in range(capacity):
            site = court_site(space,face,walkable,sidewalk) if established is None else established[n]
            if not site:
                break
            center,width,height,(side,approach,gate,inside) = site
            scene.block = f'{name}Court{n+1}'
            uses = (use,*SECONDARY_USES.get(use,()))
            court_use = uses[n%len(uses)]
            opened = USES[court_use][1] or scene.block in GANG_COURTS
            boundary = enclosure_material(COURT_PROFILES[court_use], crc32(scene.block.encode()))
            if boundary == 'BroadHedge':
                boundary = 'RoundedHedge'  # narrower crown beside the gate posts
            route = [*approach,gate,inside]
            path = LineString(route).buffer(15,cap_style='flat',join_style='bevel')
            surface(scene,'stone' if court_use=='civic' else 'gravel',path)
            plot = furnish(scene,court_use,center,width,height,side)
            first_edge = len(scene.props)
            enclose(scene,center,width,height,boundary,opened,side)
            scene.court_edges.update(range(first_edge,len(scene.props)))
            scene.court_routes[scene.block] = (approach,gate,inside,plot.bounds,opened)
            occupied = plot.buffer(13).union(path.buffer(6))
            scene.reserve(occupied)
            walkable = walkable.difference(occupied.buffer(14))
            space = space.difference(occupied.buffer(70))
            ground = ground.difference(occupied)
            yards += 1
        scene.block = name
        landscapes(scene,ground,use)
        scene.reserve(ground)
    if len(visited)!=len(scheduled):
        raise ValueError('Unsurveyed road block')
    print(f'{len(faces)} enclosed road faces, {treated} landscaped interiors, {yards} gated courts')
