"""Furnish residential plots with related activities and usable parking."""
from collections import Counter
from math import ceil
from zlib import crc32

from shapely import STRtree, box
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep

from boundary_materials import PROFILES
from build_interiors import surface
from build_yard_edges import HOMES, SHARED, home_plot

# Screen-space offsets in each arrangement; facing uses S/N/W/E.
SETS = {
    'laundry': [
        [('ShortClothesline',0,-12,0),('LaundryBasket',17,11,0)],
        [('FoldingDryingRack',0,-5,0),('LaundryBasket',24,10,2)]],
    'repair': [[('RepairWorkbench',0,-10,0),('LowToolCabinet',38,-9,0),('UprightSpareTire',-31,6,1)],
               [('RepairWorkbench',-12,-17,0),('LowToolCabinet',22,7,2),('UprightSpareTire',-30,15,0)]],
    'dining': [[('FamilyPatioTable',0,0,0),('FoldingPatioChair',0,-21,0),
                ('FoldingPatioChair',0,22,1),('KettleGrill',-37,-9,2)],
               [('FamilyPatioTable',0,0,0),('FoldingPatioChair',-26,0,3),('FoldingPatioChair',26,0,2),
                ('KettleGrill',38,-30,0),('PortableCooler',-27,-24,0)]],
    'gardening': [[('PottingBench',-14,-13,0),('SeedlingFlat',-30,11,0),
                   ('OpenSoilSack',-6,11,1),('GardenWheelbarrow',31,5,0)],
                  [('PottingBench',-15,-13,0),('SeedlingFlat',-12,-11,0),('OpenSoilSack',-26,9,0),
                   ('GardenHose',30,-13,0),('GardenWheelbarrow',25,15,0)]],
    'waterside': [[('LowKayakRack',-8,-10,0),('PaddleStand',-30,13,0),
                   ('NarrowRinseSink',21,15,0)],
                  [('LowKayakRack',-12,-12,0),('PaddleStand',36,-6,2),('NarrowRinseSink',-17,15,0),
                   ('PortableCooler',18,16,0)]],
    'family': [[('ChildTricycle',-22,4,1),('ChalkHopscotch',12,-1,0)]],
}
COMPACT = {
    'dining':[('FamilyPatioTable',0,0,0),('FoldingPatioChair',0,19,1)],
    'family':[('ChalkHopscotch',0,0,0),('ChildTricycle',23,9,2)],
    'repair':[('RepairWorkbench',0,0,0),('UprightSpareTire',29,1,3)],
    'gardening':[('PottingBench',0,0,0),('SeedlingFlat',4,2,0),('OpenSoilSack',25,6,0)],
    'waterside':[('LowKayakRack',0,0,0),('PaddleStand',27,13,2)],
}

# Half-extents of the actual ground footprint, with room at the handles.
HALVES = {
    'ShortClothesline':(31,3),'LaundryBasket':(11,5),'FoldingDryingRack':(19,7),
    'RepairWorkbench':(23,7),'LowToolCabinet':(14,5),'UprightSpareTire':(10,3),
    'FamilyPatioTable':(15,9),'FoldingPatioChair':(11,6),'KettleGrill':(12,7),
    'PottingBench':(22,7),'SeedlingFlat':(12,5),'OpenSoilSack':(9,4),
    'GardenWheelbarrow':(24,7),'LowKayakRack':(37,6),'PaddleStand':(14,5),
    'NarrowRinseSink':(15,5),'ChildTricycle':(14,5),'ChalkHopscotch':(15,20),'PortableCooler':(14,6),'GardenHose':(18,8),
    'SingleOccupiedHoopRack':(22,15),
}
USES = {
    'center':('dining','laundry','family','repair'), 'civic':('dining','family','laundry'),
    'oldtown':('repair','gardening','laundry','dining'), 'quay':('repair','waterside','laundry'),
    'strand':('waterside','laundry','dining','family'), 'cape':('dining','family','waterside','laundry'),
    'marsh':('gardening','waterside','repair'), 'grove':('gardening','repair','laundry','dining','family'),
    'gardens':('family','gardening','laundry','dining','repair'),
}


def emit(scene, kind, point, face, theme, owner, **properties):
    scene.emit(kind,point,face,None)
    scene.life_options[len(scene.props)-1] = [f'metadata/yard_activity = "{theme}"',
            f'metadata/home_anchor = Vector2({owner[0]}, {owner[1]})',
            *[f'{key} = {value}' for key,value in properties.items()]]


def arrange(scene, info, theme, objects, roof_index):
    family,view,origin,lot,yard,owner,seed,access = info
    l,t,r,b = yard.bounds
    candidates=[]
    # Try the generous front/side first, then work along the back of the lot.
    for y in range(ceil(t)+8,int(b),16):
        for x in range(ceil(l)+8,int(r),16):
            if lot.covers(Point(x,y)): continue
            distance = lot.distance(Point(x,y))
            noise = crc32(f'{seed}/{x}/{y}'.encode())%21
            candidates.append((abs(distance-52)+noise,x,y))
    allowed=prep(yard.difference(lot.buffer(5)))
    for _,x,y in sorted(candidates):
        for sign in ((1,-1) if seed%2 else (-1,1)):
            rows=[]
            for kind,dx,dy,face in objects:
                w,h=HALVES[kind]
                if face in (2,3):
                    if sign==-1: face=5-face
                    w,h=ceil(h/.6),ceil(w*.6)
                px,py=x+sign*dx,y+dy
                rows.append((kind,(px,py),face,box(px-w,py-h,px+w,py+h)))
            patch=unary_union([row[3] for row in rows]).envelope.buffer(10 if theme=='dining' else 5,join_style='mitre')
            if not allowed.covers(patch) or not scene.free(patch) or len(access.query(patch,predicate='intersects')):
                continue
            # Keep the furniture visible beside the building instead of behind its roof.
            if len(roof_index.query(patch,predicate='intersects')):
                continue
            for kind,pt,face,_ in rows:
                options={}
                if kind=='SeedlingFlat' and any(k=='PottingBench' and foot.covers(Point(pt)) for k,_,_,foot in rows):
                    options['on_bench']='true'
                emit(scene,kind,pt,face,theme,owner,**options)
            scene.reserve(patch)
            if theme in ('repair','dining','family','gardening'):
                finish={'repair':'gravel','dining':'stone','family':'concrete','gardening':'soil'}[theme]
                surface(scene,finish,patch,'HouseYards')
            return True
    return False


def plan_side_drives(scene,east_side):
    """Survey side gates from the curb before fitting yard boundaries or furniture."""
    layout=scene.layout
    barriers=STRtree([*scene.fixed.geometries,*layout.driveways,
                      *(site[5] for site in layout.greens),*(site[2] for site in layout.parcels.values()),
                      *(bay.asphalt for bay in layout.bays),*layout.bay_groves,
                      *(p.buffer(52) for p in layout.bay_trails)])
    proposals=[]
    for block,(family,view,origin,_,lot) in zip(layout.blocks,layout.lots):
        if family not in HOMES or family=='CarportBungalow' or block not in layout.streets:
            continue
        scene.block=block
        front={'Front':(0,1),'Back':(0,-1)}.get(view,(1,0) if family in east_side else (-1,0))
        yard,seed=home_plot(scene,family,lot,front)
        if seed%4==1: continue
        fx,fy=front
        l,t,r,b=lot.bounds
        owner=(round(l),round(t))
        # At this Grove Lane house the only available side is its entire surviving enclosure.
        if owner==(4042,-432): continue
        street=layout.streets[block]
        def lane(sign,index):
            offset=(44+index*53) if fy else (31+index*34)
            px=(r+offset if sign>0 else l-offset) if fy else ((r-39) if fx>0 else (l+39))
            py=(b-29 if fy>0 else t+29) if fy else ((b+offset) if sign>0 else (t-offset))
            x,y=round(px),round(py)
            back=30 if fy else 42
            width=25 if fy else 17
            tail=(x-fx*back,y-fy*back)
            bay=LineString([tail,(x+fx*back,y+fy*back)]).buffer(width+2,cap_style='flat')
            if not yard.covers(bay): return None
            ray=LineString([(x,y),(x+280*fx,y+280*fy)])
            hit=ray.intersection(street.line)
            if hit.geom_type!='Point' or hit.is_empty or hit.distance(Point(x,y))<back+40: return None
            road=(round(hit.x),round(hit.y))
            strip=LineString([tail,road]).buffer(width,cap_style='flat')
            pad=strip.difference(layout.paved)
            if pad.geom_type!='Polygon' or not layout.land_test.covers(pad): return None
            if len(barriers.query(pad,predicate='intersects')) or not scene.free(bay): return None
            return ((x,y),road,pad)
        for sign in ((1,-1) if seed%2 else (-1,1)):
            first=lane(sign,0)
            if first is None: continue
            bays=[first]
            if family in SHARED:
                second=lane(sign,1)
                if second: bays.append(second)
            pad=unary_union([a[2] for a in bays]).convex_hull
            if len(barriers.query(pad,predicate='intersects')): continue
            if any(other.intersects(pad) for cell in layout.cells(pad) for other in scene.taken[cell]): continue
            proposals.append((block,owner,seed,front,bays,pad))
            layout.driveways.append(pad)
            scene.reserve(pad.buffer(3))
            break
    return proposals


def furnish_driveways(scene):
    counts=Counter()
    walks=STRtree([shape for phase,_,material,shape in scene.ground
                   if phase=='Footways' and material in ('stone','concrete','wood')])
    for block,owner,seed,(fx,fy),bays,pad in scene.side_drives:
        scene.block=block
        kind=('ConcreteWheelStrips','GrassSpineDrive','GravelParkingEdge')[(seed>>8)%3]
        crossings=unary_union([walks.geometries[j].intersection(pad)
                               for j in walks.query(pad,predicate='intersects')])
        private=pad.difference(crossings)
        surface(scene,'gravel' if kind=='GravelParkingEdge' else 'lawn',private,'HouseYards')
        for j,((x,y),road,lane) in enumerate(bays):
            back=30 if fy else 42
            vx,vy=x-fx*back,y-fy*back
            start=Point(vx,vy)
            # Measure to the first edge of the footway across the whole strip.
            tangent=(fy,-fx)
            start_edge=LineString([(vx+tangent[0]*w,vy+tangent[1]*w) for w in (-28,28)])
            crossing=lane.intersection(crossings)
            length=start_edge.distance(crossing) if not crossing.is_empty else start.distance(Point(road))
            pitch=20 if fy else 32
            segments=int(length//pitch)
            if segments:
                middle=(round(vx+fx*pitch*segments/2),round(vy+fy*pitch*segments/2))
                emit(scene,kind,middle,None,'parking',owner,segments=segments,
                     horizontal='true' if fx else 'false',z_index=1)
            counts['bays']+=1
            if ((seed>>14)+j*47)%100>=44: continue
            car=('YardCoralSedan','YardCompactSedan')[(seed+j)%2]
            if PROFILES[block] in ('grove','marsh','quay') and (seed>>17)%5==0 and len(bays)==1:
                car='Pickup'
                scene.assets[car]=scene.assets['YardCoralSedan'].parents[2]/'vehicles/pickup/Pickup.tscn'
            emit(scene,car,(x,y),None,'parking',owner,heading={(1,0):0,(0,1):2,(-1,0):4,(0,-1):6}[fx,fy],
                 **{'metadata/road_point':f'Vector2({road[0]}, {road[1]})'})
            counts['cars']+=1
        counts['shared']+=len(bays)>1
    return counts


def carports(scene, houses):
    """Follow the existing bungalow apron from the bay to its surveyed street."""
    drives=STRtree(scene.layout.driveways)
    count=Counter()
    for block,info in houses:
        family,view,(ox,oy),lot,yard,owner,seed,_=info
        if family!='CarportBungalow' or view!='Front' or block not in scene.layout.streets:
            continue
        x=round(ox+78)
        y=round(oy+40)
        ray=LineString([(x,y),(x,y+310)])
        intersection=ray.intersection(scene.layout.streets[block].line)
        if intersection.geom_type!='Point' or intersection.is_empty: continue
        road_y=round(intersection.y)
        if not 58 < road_y-y < 260: continue
        # Check at the curb, where sidewalks and broad garden walks can be mistaken for drives.
        curb_y=road_y-scene.layout.streets[block].width/2
        throat=box(x-17,curb_y-10,x+17,curb_y)
        if not any(drives.geometries[j].covers(throat) for j in drives.query(throat)): continue
        reserved=box(x-23,y-23,x+23,road_y-8)
        if any(other.intersects(reserved) for cell in scene.layout.cells(reserved) for other in scene.taken[cell]): continue
        scene.block=block
        count['eligible']+=1
        kind=('ConcreteWheelStrips','GrassSpineDrive','GravelParkingEdge')[(seed>>8)%3]
        # The existing building has a sill at +81; stop the tracks inside its
        # paved apron, before the public sidewalk starts.
        extent=min(80,int(curb_y-18-(y-29)))
        segments=extent//20
        if segments<2: continue
        if not 43<=seed%100<68:
            emit(scene,kind,(x,y-29+segments*10),None,'parking',owner,segments=segments,z_index=1)
        if seed%100<43:
            car=('YardCoralSedan','YardCompactSedan')[(seed>>12)%2]
            emit(scene,car,(x,y),None,'parking',owner,heading=2,
                 **{'metadata/road_point':f'Vector2({x}, {road_y})'})
            count['cars']+=1
        elif seed%100<68:
            # The board hangs from the front fascia (z=82). Its approach
            # remains a hard, car-free surface owned by this home.
            emit(scene,'CarportHoop',(x,round(oy-12)),0,'family',owner)
            emit(scene,'ChalkHopscotch',(x,round(oy+50)),0,'family',owner)
            emit(scene,'ChildTricycle',(x+29,round(oy+46)),0,'family',owner)
            count['hoops']+=1
        scene.reserve(reserved)
    return count


def furnish_houses(scene):
    houses=scene.life_plots
    silhouettes=[]
    for family,view,(x,y),_,lot in scene.layout.lots:
        roof_y=y+scene.layout.roof_tops[family+view]
        l,t,r,b=lot.bounds
        silhouettes.append(box(l,min(roof_y,t),r,b))
    roofs=STRtree(silhouettes)
    parking=carports(scene,houses)
    side_parking=furnish_driveways(scene)
    used=Counter()
    for block,info in houses:
        family,view,origin,lot,yard,owner,seed,_=info
        if seed%10==0: continue
        scene.block=block
        profile=PROFILES[block]
        choices=USES[profile]
        if family in ('CanalStiltHouse','CanalVilla'):
            choices=('waterside','dining','laundry')
        elif 'waterside' in choices and lot.distance(scene.layout.land.boundary)>1000:
            choices=tuple(use for use in choices if use!='waterside')
        n=(seed>>11)%len(choices)
        theme=choices[n]
        variants=SETS[theme]
        if arrange(scene,info,theme,variants[(seed>>18)%len(variants)],roofs):
            used[theme]+=1
        elif theme!='laundry':
            if arrange(scene,info,theme,COMPACT[theme],roofs):
                used[theme]+=1
            elif arrange(scene,info,'laundry',SETS['laundry'][1],roofs):
                used['laundry']+=1
        if family in SHARED and seed%3==0:
            arrange(scene,info,'parking',[('SingleOccupiedHoopRack',0,0,None)],roofs)
    print('Residential activities',dict(used),'parking',dict(parking),'side drives',dict(side_parking))
