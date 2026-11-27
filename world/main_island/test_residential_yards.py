"""Compare the shipped yard collisions with every surveyed entrance, driveway and house."""
from collections import Counter, defaultdict
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from shapely import STRtree, box, unary_union
from shapely.affinity import translate
from shapely.geometry import Point, Polygon
from boundary_materials import PROFILES
from build_commercial import districts
from build_map import ROOT
from build_neighborhoods import survey_frontages
from build_yard_edges import HOMES

# Surveyed pockets with room for only a fragment between the neighbouring
# building, curb or access apron. Keep these seven gardens open.
OPEN_PLOTS = {
    (4759,-1278),    # Bay Terrace
    (-358,-1375),    # Bluff Lane
    (1601,4748),     # Cape Residences
    (8925,-2080),    # Lagoon Road
    (-2829,7215),    # Marsh Approach
    (-14256,10406),  # Orchard Lane
    (3916,-2490),    # Ridge Road
}


def verify(godot):
    layout = survey_frontages(godot)
    layout.public_parcels()
    layout.neighborhoods()
    layout.beach_buildings()
    homes = [(family,view,lot) for family,view,_,_,lot in layout.lots if family in HOMES]
    for district in districts():
        for _,kind,x,y,parent,_ in district.objects:
            for view in ('Front','Back','Side'):
                if not parent and kind.endswith(view) and kind[:-len(view)] in HOMES:
                    homes.append((kind[:-len(view)],view,translate(box(*layout.models[kind][1]),x,y)))
    lookup = {(round(lot.bounds[0]),round(lot.bounds[1])) for _,_,lot in homes}
    assert len(lookup)==len(homes), 'Surveyed residential lots must have unique anchors'
    approaches = [p.buffer(12) for _,_,p in layout.paths]
    drives = [p.buffer(14) for p in layout.driveways]
    protected = STRtree([*approaches,*drives,*layout.fitted,*[lot for _,_,lot in homes]])
    with TemporaryDirectory() as temp:
        result = Path(temp)/'collisions.json'
        subprocess.run([godot,'--headless','--path',str(ROOT.parents[1]),'-s',
                        'res://world/main_island/export_yard_collisions.gd','--',str(result)],check=True)
        records = json.loads(result.read_text())
    owners,blocks = set(),set()
    material_lots = defaultdict(set)
    core_walls = Counter()
    seams = defaultdict(list)
    yard_solids = defaultdict(list)
    materials = defaultdict(set)
    corners = Counter()
    courts = set()
    houses_with_turns = set()
    residential_count = 0
    for anchor,block,family,parts,(x,y),frame,length,connected in records:
        assert parts, f'{family} has no physical footprint'
        solids = [Polygon(part) for part in parts]
        owner = tuple(anchor) if anchor is not None else block
        if family != 'GardenGate':
            materials[owner].add(family)
        if anchor is None:
            courts.add(block)
        if 2<=frame<=5:
            corners[owner] += 1
            if anchor is not None:
                houses_with_turns.add(owner)
        if frame==10:
            links = {'W':(x-8,y),'E':(x+8,y)}
        elif frame==-1:
            # Rail panel or gate, anchored at the west post.
            links = {'W':(x,y),'E':(x+48,y)}
        else:
            links = {side:(x+dx,y+dy) for side,(dx,dy) in {
                'W':(-16,0),'E':(16+(length-1)*32,0),'N':(0,-10),'S':(0,10+(length-1)*20)
            }.items() if side in ('EW','NS','NE','ES','SW','WN','E','S','W','N')[frame]}
            if length>1:
                if not connected & 1:
                    del links['N' if frame else 'W']
                if not connected & 2:
                    del links['S' if frame else 'E']
        for side,point in links.items():
            assert any(solid.covers(Point(point)) for solid in solids), (owner,family,side,point)
            seams[owner,point].append(side)
        if anchor is None:
            continue
        yard_solids[owner].extend(solids)
        residential_count += 1
        owners.add(owner)
        blocks.add(block)
        material_lots[family].add(owner)
        if PROFILES[block] in ('civic','center'):
            core_walls[family] += length
        for solid in solids:
            hits = protected.query(solid,predicate='intersects')
            for hit in hits:
                # Contact with the outside limit keeps the full clearance.
                assert solid.intersection(protected.geometries[hit]).area<1e-6, (
                    f'{family} at {solid.bounds} obstructs reserved area {hit}')
    for owner,styles in materials.items():
        assert len(styles)==1, f'Mixed perimeter materials at {owner}: {styles}'
    for joint,sides in seams.items():
        assert sorted(sides) in (['E','W'],['N','S']), f'Unmatched boundary at {joint}: {sides}'
    for owner,parts in yard_solids.items():
        assert unary_union(parts).geom_type=='Polygon', f'Detached yard boundary at {owner}'
    assert courts and all(corners[court]==4 for court in courts)
    assert houses_with_turns, 'No residential elbows emitted'
    print(f'{sum(corners[h] for h in houses_with_turns)} corners on {len(houses_with_turns)} home lots, '
          f'{sum(corners[c] for c in courts)} corners on {len(courts)} courts, {len(seams)} matched joints')
    expected = lookup - OPEN_PLOTS
    assert OPEN_PLOTS <= lookup and owners==expected, f'Unexpected household layout: {owners ^ expected}'
    for group in (
            ('RoundedHedge','BroadHedge','PittosporumHedge','HibiscusHedge','SparseHedge','HedgeModule'),
            ('PrecastWall','FieldstoneWall','BrickGardenWall','BreezeBlockWall','YardWall'),
            ('SteelPaling','CedarSlatRail','PicketPanel','TimberFence','PierRail','CrossBracePanel','QuayRopePanel')):
        # A long row is one choice by a household. Count properties so a long
        # fence on one site cannot hide a material missing from the other lots.
        uses = {kind:len(material_lots[kind]) for kind in group}
        assert min(uses.values()) > 0 and max(uses.values()) <= 5*min(uses.values()), uses
    assert core_walls['PrecastWall'] > core_walls['BrickGardenWall'] > 0, core_walls
    print(f'{len(owners)} bounded and {len(OPEN_PLOTS)} open residential lots, '
          f'{len(blocks)} named areas, {residential_count} residential boundary instances')
    print(f'No yard collisions in {len(approaches)} entrance paths or {len(drives)} vehicle approaches, '
          'including their clearance margins and the hand-authored public grounds.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot',default='godot')
    verify(parser.parse_args().godot)
