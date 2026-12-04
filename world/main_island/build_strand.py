"""The staffed bathing beach, low dunes and quieter walks at the ends of the strand."""
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union

from island_blocks import BEACH_COURTS, BEACH_POCKETS, BEACH_LINKS

from build_map import SCALE, STRAND_NORTH, STRAND_SOUTH, coast_section, polygons, world


def bathing_places(scene):
    # Each list is a separate party or serviced frontage. All seats keep their
    # native orientation. Breaks between parties lead back to the facilities.
    groups = [
        ('BathingTerrace',(1015,341),[('shade',0,0),('pair',3.6,.4),('pair',7.6,1.3),
            ('shade',12.2,3.1),('towel',14.1,4.2),('mat',-2.2,.6)]),
        ('FamilyBeachBakery',(1016.7,360.4),[('cooler',0,0),('chair',-1.3,1.1),('blanket',1.6,1.4)]),
        ('WestCovePicnic',(984,362),[('shade',0,0),('cooler',2,.8),('blanket',3.8,1.6)]),
        ('WestCovePicnic',(991,354),[('pair',0,0),('cooler',2.5,1.7),('shade',5.2,2.2),
            ('mat',7.1,2.9),('towel',7.6,4.8)]),
        ('SouthPicnicDeck',(1052.8,389),[('shade',0,0),('cooler',-2.6,.7),('blanket',-4.5,.8)]),
        ('SportsBathhouse',(1037,357),[('shade',0,0),('chair',3,.5),('towel',5,1.4),('cooler',6.8,.1)]),
        ('SportsBathhouse',(1049.2,353),[('pair',0,0),('umbrella',3.4,-.8),('mat',3.1,.65)]),
        ('BathingBeach',(1011,365),[('shade',0,0),('cooler',2.2,1.2),('chair',4.4,.3),('towel',4,2.6)]),
        ('BathingBeach',(1027,375),[('chair',0,0),('shade',3.1,-.6),('blanket',5.2,1.2)]),
        ('EastSwimCourt',(1108,350.9),[('pair',0,0),('towel',-1.9,1.3)]),
        ('BathingBeach',(1021,356),[('mat',0,0),('towel',1.7,.4),('cooler',2,-.9)]),
        ('SouthDuneShelter',(1027,437.65),[('blanket',0,0),('cooler',-1.8,.1)]),
        ('NorthPointWatch',(1104.15,189.1),[('towel',0,0),('towel',1.3,-.4)]),
        ('OuterBeachPatrol',(1071,368),[('shade',0,0),('chair',2.6,.5),('cooler',4,.3)]),
        ('NorthSwimClub',(1111,235),[('pair',0,0),('shade',2.9,1.4),('towel',4.7,2.2)]),
        ('NorthDunePicnic',(1115,259),[('mat',0,0),('cooler',1.5,.7)]),
        ('EastSurfSchool',(1110,315),[('shade',0,0),('cooler',1.7,1.5),('towel',3.8,1.6)]),
        ('BoardRentalLanding',(1091,344),[('chair',0,0),('shade',3.1,1.2)]),
        ('GalleryDuneGarden',(1043.1,377.4),[('mat',0,0),('cooler',1.5,1)]),
        ('SouthBathingShore',(1037.8,407.35),[('pair',0,0),('mat',2.3,1.2)]),
        ('SouthBathingShore',(1051.4,399.6),[('shade',0,0),('towel',1.8,.9),('cooler',2.85,-.2)]),
        ('EsplanadeCoffee',(1001.5,398),[('blanket',0,0),('cooler',1.9,.2)]),
        ('SouthBeachCycles',(1026.8,417.6),[('towel',0,0),('mat',1.6,.5)]),
        ('WestCovePicnic',(979,376),[('blanket',0,0),('towel',2,.7)]),
        ('DuneCoffeeCourt',(1114,284.95),[('towel',0,0),('mat',1.9,.7)]),
        ('SurfLaunch',(1089.3,365.25),[('cooler',0,0),('towel',2,.9),('towel',3.2,1.3)]),
        ('LagoonSwimWatch',(1010.3,485.7),[('shade',0,0),('towel',2,1),('cooler',1.4,-.4)]),
        ('LagoonSwimWatch',(1008.5,531.2),[('pair',0,0),('blanket',2.2,1.1)]),
        ('LagoonPalmPicnic',(949.5,540.6),[('shade',0,0),('mat',2,.7),('towel',3.4,1.8)]),
        ('LagoonPalmPicnic',(924.1,556.3),[('blanket',0,0),('cooler',1.6,-.5)]),
        ('LagoonPaddleBeach',(876.3,560.2),[('towel',0,0),('chair',1.8,-.7)]),
        ('LagoonShoreCourt',(849.6,553),[('pair',0,0),('cooler',2,.4),('towel',3,1.7)]),
        ('SouthPointFishing',(789.3,589.1),[('blanket',0,0),('chair',-1.9,-.7)]),
        ('LagoonSwimWatch',(1038.6,485),[('shade',0,0),('mat',2,.9)]),
        ('LagoonSwimWatch',(1028.7,509.4),[('blanket',0,0),('cooler',1.7,-.3)]),
        ('LagoonPalmPicnic',(975.2,548.2),[('pair',0,0),('towel',2,1.2)]),
        ('LagoonShoreCourt',(850.6,569),[('shade',0,0),('towel',-2,.5)]),
        ('SouthPointFishing',(808.5,583.9),[('chair',0,0),('mat',2,1.1)]),
    ]
    textiles = {'towel':0, 'blanket':1, 'mat':2}
    for block,(u,v),party in groups:
        scene.block = block
        for item,dx,dy in party:
            x,y = world((u+dx,v+dy))
            if item in textiles:
                scene.add('BeachLinen',(x,y),terrain='sand',frame=textiles[item])
            elif item in ('pair','shade','umbrella'):
                if scene.add('BeachUmbrella',(x,y),terrain='sand'):
                    seats = (-23,23) if item=='pair' else (-10,) if item=='shade' else ()
                    for shift in seats:
                        scene.add('FoldingLounger',(x+shift,y+48),terrain='sand')
            else:
                kind = 'PortableCooler' if item=='cooler' else 'FoldingLounger'
                scene.add(kind,(x,y),terrain='sand')


# Centerlines follow beach ridges. Widths are half-widths in survey units;
# the two banks are sampled independently so the ends feather out into sand.
DUNES = [
    [(992,392,.25),(997,394,1.4),(1002.5,396,.55)],
    [(1008,400.5,.3),(1013.5,402,1.1),(1017.5,404,.4)],
    [(1032,399,.25),(1038,398.5,1.2),(1040.5,397.4,.35)],
    [(981,356,.5),(985,350,2),(991,347,2.2),(1000,346,.35)],
    [(971,364,.35),(974,361,1.4),(979,357,.8)],
    [(986,368,.35),(994,367,1.6),(1001,364,2),(1008,360,.45)],
    [(999,379,.3),(1006,380,1.1),(1018,385,2.2),(1023,386,.25)],
    [(1014,350,.35),(1023,350,1.7),(1031,347,.4)],
    [(1024,368,.2),(1031,364,1.6),(1040,364,2.1),(1048,361,.3)],
    [(1061,360,.4),(1066,355,1.9),(1074,349,2.4),(1078,344,.5)],
    [(1034,385,.5),(1040,388,1.8),(1048,393,1.3),(1054,396,.25)],
    [(1060,375,.45),(1068,373,2.1),(1077,367,1.7),(1084,357,.3)],
    [(1084,349,.35),(1091,346,1.3),(1100,340,.4)],
    [(1097,323,.3),(1103,319,2.3),(1108,310,1.4),(1113,302,.3)],
    [(1115,291,.3),(1120,286,2),(1123,280,.5)],
    [(1109,257,.4),(1113,262,1.4),(1117,271,.4)],
    [(1102,221,.35),(1105,227,1.4),(1107,234,.35)],
    [(1012,478,.25),(1007,484,1.6),(1004,485,.6)],
    [(982,503,.25),(976,506.5,1.35),(966,508,1.9),(960,510,.35)],
    [(935,512,.35),(930,514,1.25),(920,513.5,1.8),(914,516,.2)],
    [(872,518,.35),(865,522,1.6),(857,524,2.1),(852,523,.3)],
    [(825,523,.3),(819,525,1.9),(810,527,1.5),(804,530,.4)],
    [(791,534,.3),(786,539,1.4),(777,546,1.8),(773,552,.3)],
    [(755,573,.2),(752,579,1.4),(747,583,1.1),(745,586,.3)],
    [(1038,454,.3),(1043,460,1.5),(1044,467,1.1),(1041,475,.3)],
    [(1022,491,.3),(1023,497,1.8),(1019,503,1.4),(1017,506,.35)],
    [(1004,516,.4),(1000,520,1.7),(992,522,2.1),(987,525,.25)],
    [(969,528,.3),(964,532,2),(956,534,1.25),(951,534,.3)],
    [(929,539,.25),(922,542,1.5),(915,542,1.2),(910,540,.3)],
    [(879,539,.25),(874,541,1.6),(868,547,1.9),(861,549,.4)],
    [(828,546,.3),(822,550,1.6),(817,558,1.35),(813,561,.35)],
    [(806,561,.25),(801,567,1.7),(795,570,1.3),(791,573,.3)],
    [(769,584,.3),(765,589,1.3),(758,592,1.65),(752,597,.3)],
]
GRASSES = ('LowSeaOats','RootedHummock','DuneGrass','MediumSeaOats','TallSeaOats')
SCRUB = ('CreepingSaltScrub','CompactSaltScrub','HalfDrySaltScrub','BroadSaltScrub','JoinedSaltScrub')


def dune_bed(scene, knots, rng, sand):
    uv = np.asarray(knots)
    spine = LineString(world(uv[:,:2]))
    stations = [spine.project(Point(p)) for p in spine.coords]
    left,right = [],[]
    for d in np.linspace(0,spine.length,max(4,round(spine.length/49))):
        p = np.array(spine.interpolate(d).coords[0])
        tangent = np.array(spine.interpolate(min(d+4,spine.length)).coords[0])-spine.interpolate(max(0,d-4)).coords[0]
        normal = np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
        w = np.interp(d,stations,uv[:,2])*SCALE
        left.append(p + normal*w*rng.uniform(.74,1.18))
        right.append(p - normal*w*rng.uniform(.65,1.15))
    bed = Polygon([*left,*right[::-1]]).buffer(0).intersection(sand)
    # Keep the dry sand visible between individual plants. Use only the
    # transparent tuft row of the dune atlas at clump roots.
    # Colonies of a dominant species follow the crest, with bare blowouts in
    # between. A few woody shrubs establish on the broadest parts.
    d = rng.uniform(12,70)
    while d < spine.length:
        p = np.array(spine.interpolate(d).coords[0])
        width = np.interp(d,stations,uv[:,2])*SCALE
        dominant = rng.choice(SCRUB if width>45 and rng.random()<.35 else GRASSES)
        for i in range(rng.integers(3,9)):
            q = p + rng.normal(0,(36,23))
            if bed.covers(Point(q)):
                kind = dominant if i%3 else rng.choice(GRASSES)
                if scene.add(kind,q,terrain='sand') and i%2==0:
                    scene.tiles('DuneRoots',q-16,[(0,0,68,int(rng.integers(4)),1,0)])
        d += rng.uniform(68,155)


def sand_path(line, loose_start, loose_end):
    # Tracks fade out over the last three tiles at a free end. Keep the
    # full width where a track meets another path or a landing.
    taper = min(96,line.length*.4)
    a = taper if loose_start else 0
    b = line.length-taper if loose_end else line.length
    parts = [substring(line,a,b).buffer(18,cap_style='square',join_style='bevel')]
    for loose,tip,base in ((loose_start,0,a),(loose_end,line.length,b)):
        if loose:
            rings = [line.interpolate(tip+(base-tip)*t).buffer(1+17*t,quad_segs=3)
                     for t in np.linspace(0,1,8)]
            parts.extend(first.union(second).convex_hull for first,second in zip(rings,rings[1:]))
    return unary_union(parts)


def link_beach_walks(scene):
    scene.block = 'BeachPromenade'
    areas = {'BeachAccess', *BEACH_COURTS, *BEACH_POCKETS}
    existing = unary_union([shape for _,block,_,shape in scene.ground if block in areas or block=='LagoonRoad'])
    lines = [(kind,LineString(world(route))) for _,kind,route in BEACH_LINKS]
    lines.extend(('sandtrail',LineString(world(route))) for pocket in BEACH_POCKETS.values()
                 for route in pocket['walks'])
    wood = unary_union([line.buffer(20,cap_style='square',join_style='bevel')
                        for kind,line in lines if kind=='wood'])
    trails = []
    landings = []
    deck = wood.union(unary_union([shape for _,block,kind,shape in scene.ground
                                  if block in areas and kind=='wood']))
    for i,(kind,line) in enumerate(lines):
        if kind!='sandtrail':
            continue
        loose = []
        for end in (Point(line.coords[0]),Point(line.coords[-1])):
            loose.append(existing.distance(end)>18 and
                         all(j==i or other.distance(end)>18 for j,(_,other) in enumerate(lines)))
            if deck.distance(end)<24:
                landings.append(end)
        trails.append(sand_path(line,*loose))
    trail = unary_union(trails)
    gravel = unary_union([line.buffer(24,cap_style='square',join_style='bevel')
                          for kind,line in lines if kind=='gravel'])
    trail = trail.difference(wood.union(gravel))
    margin = trail.buffer(7,quad_segs=3).difference(trail.union(wood).union(gravel))
    for material,path,tint in (('sandmargin',margin,None),('sandtrail',trail,'#dac39f'),
                               ('gravel',gravel,'#c6ba9f'),('wood',wood,'#bfad92')):
        if not scene.layout.land.covers(path):
            raise ValueError(f'{material} beach link crosses the waterline')
        for part in polygons(path.difference(existing)):
            scene.patch(material,part)
            if tint:
                scene.layout.parcel_chart.append((part.exterior.coords,tint))
    # Native sand-in-the-seams decals stay on the timber side of a joint.
    cells = set()
    for end in landings:
        for x in range(int(end.x//32)-2,int(end.x//32)+3):
            for y in range(int(end.y//32)-2,int(end.y//32)+3):
                tile = box(x*32,y*32,x*32+32,y*32+32)
                if end.distance(tile)<52 and deck.covers(tile) and trail.distance(tile)<45:
                    cells.add((x,y))
    for x,y in sorted(cells):
        scene.tiles('SandOnJoinedPlanks',(x*32,y*32),[(0,0,96,(x+y)%3,0,0)])
    for _,line in lines:
        scene.reserve(line.buffer(24,join_style='bevel'))


def furnish_strand(scene, shoreline):
    rng = np.random.default_rng(17831)
    bathing_places(scene)
    scene.block = 'StrandDunes'
    areas = {'BeachAccess','BeachPromenade', *BEACH_COURTS, *BEACH_POCKETS}
    platforms = [shape for _,block,_,shape in scene.ground if block in areas]
    sand = scene.layout.land.buffer(-100).difference(scene.layout.grass).difference(unary_union(platforms))
    sand = sand.difference(unary_union([lot for block,(*_,lot) in zip(scene.layout.blocks,scene.layout.lots)
                                        if block in areas]))
    for knots in DUNES:
        dune_bed(scene,knots,rng,sand)

    # Narrow natural beaches at both ends: locate their dune crests on the
    # actual landward side, including where the southern cove doubles back.
    rim = scene.layout.land.exterior
    for start,end in ((STRAND_NORTH,(1108,204)),((1012,407),STRAND_SOUTH)):
        reach = coast_section(rim,start,end)
        d = 45
        while d < reach.length-110:
            length = min(reach.length-d-20,rng.uniform(170,440))
            knots = []
            for fraction,width in ((0,.25),(.35,1.1),(.72,1.45),(1,.18)):
                at = d+length*fraction
                p = np.array(reach.interpolate(at).coords[0])
                tangent = np.array(reach.interpolate(at+3).coords[0])-p
                n = np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
                if not scene.layout.land.covers(Point(p+10*n)):
                    n *= -1
                edge = p+n*(160+20*np.sin(at/160))
                knots.append((*((edge-world((0,0)))/SCALE),width))
            dune_bed(scene,knots,rng,sand)
            d += length+rng.uniform(40,152)

    # Detached strandlines, with heavier shell deposits in the coves and
    # gaps beside the swimming entries. Flat shell marks do not block the shore.
    scene.block = 'HighTideLine'
    d = 24
    while d < shoreline.length-50:
        count = rng.integers(3,12)
        for i in range(count):
            if d >= shoreline.length-6:
                break
            p = np.array(shoreline.interpolate(d).coords[0])
            tangent = np.array(shoreline.interpolate(d+4).coords[0])-p
            n = np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
            if scene.layout.land.boundary.distance(Point(p+10*n)) < scene.layout.land.boundary.distance(Point(p)):
                n *= -1
            q = p+n*(66+17*np.sin(d/110)+rng.uniform(-8,8))
            if i%3==0:
                scene.add('WrackLine',q,terrain='sand')
            if scene.sand.covers(Point(q)):
                scene.tiles('Shells',q+n*rng.uniform(8,29)-16,[(0,0,90,int(rng.integers(3)),0,0)])
            d += rng.uniform(26,55)
        d += rng.uniform(95,275)
