"""Check shipped mesh coordinates and UV directions against independent ground overlays."""
from collections import defaultdict
import re

import numpy as np
from shapely import (STRtree, box, difference, get_parts, intersection, points,
                     unary_union)
from PIL import Image
from shapely.geometry import LineString, MultiLineString, Polygon
from build_commercial import districts, travel_surface
from build_map import ROOT
from build_surface_joins import BASE, TRIM, all_layers, pair_style, polygon_parts

# Much smaller than a native pixel. The exported vertex positions have three
# decimal places; overlay calculations and mesh decoding use double precision.
TOLERANCE = .025


def arrays(field, chunk):
    raw = re.search(r'^'+field+r' = PackedVector2Array\(([^)]+)\)',chunk,re.M)
    return np.fromstring(raw[1],sep=',').reshape(-1,2)


def decoded_paths():
    paths = defaultdict(list)
    names = {'_'.join(pair_style(a,b)[0]):pair_style(a,b)[0] for a in BASE for b in BASE if a!=b}
    records = []
    for file in ('SurfaceJoins','CommercialSurfaceJoins'):
        scene = (ROOT/(file+'.tscn')).read_text()
        records.extend(re.findall(r'\[node name="([^"]+)" type="Polygon2D" parent="."\]([^\[]*(?:polygons = \[[^\]]*\]))',scene))
    for header,chunk in records:
        key = header.rsplit('_',2)[0]
        pair = names[key]
        assert f'texture = ExtResource("{pair_style(*pair)[1]}")' in chunk
        verts,uv = arrays('polygon',chunk),arrays('uv',chunk)
        center = (verts[::2]+verts[1::2])/2
        assert np.isfinite(verts).all() and len(uv)==len(verts)
        assert np.allclose(uv[::2,1]+uv[1::2,1],16) and (uv[::2,1]<8).all()
        starts = np.flatnonzero(uv[::2,0]==0)
        count = 0
        for a,b in zip(starts,[*starts[1:],len(center)]):
            if b-a<2:
                continue  # a sub-millipixel segment collapsed on serialization
            travel = np.diff(center[a:b],axis=0)
            sides = verts[2*a+1:2*b:2]-verts[2*a:2*b:2]
            across = sides[:-1]+sides[1:]
            cross = travel[:,0]*across[:,1]-travel[:,1]*across[:,0]
            assert np.all(cross >= -.04), f'Flipped ribbon coordinates in {key}'
            paths[pair].append(LineString(center[a:b]))
            count += b-a-1
        triangles = chunk.partition('\n[node')[0].count('PackedInt32Array(')
        assert abs(triangles-2*count)<=4, f'Missing strip triangles in {key}'
    return paths


def verify_native_bands():
    # These contours use the island's dedicated wave, dune and road edge
    # artwork. A cut through an underlying band would expose the wrong neighbor.
    groups = defaultdict(list)
    scene = (ROOT/'MainIsland.tscn').read_text()
    for name,props in re.findall(r'\[node name="([^"]+)" type="Polygon2D" parent="Ground"\]([^\[]+)',scene):
        kind = re.sub(r'[\d_]+$','',name)
        groups[kind].append(Polygon(arrays('polygon',props)))
    for outer,inner in [('Swash','WetSand'),('WetSand','Sand'),('DuneEdge','Grass'),
                        ('Shoulder','RoadEdge'),('RoadEdge','Asphalt')]:
        outside = unary_union([p.buffer(0) for p in groups[outer]])
        inside = unary_union([p.buffer(0) for p in groups[inner]])
        assert not inside.is_empty and inside.difference(outside.buffer(.15)).area<1, (outer,inner)

    # Match each shoreline ribbon to its actual substrate, including all islands.
    for ribbon,landward in [('OuterSoundings','Shelf'),('InnerSoundings','Shoal'),
                            ('DryingSand','Sand'),('DuneRoots','Grass')]:
        bands = []
        for props in re.findall(r'\[node name="'+ribbon+r'\d+" type="Line2D" parent="Ground"\]([^\[]+)',scene):
            assert 'closed = true' in props and 'SubResource("CoastalMargin")' in props
            coords = arrays('points',props)
            bands.append(LineString([*coords,coords[0]]))
        expected = unary_union([p.buffer(0) for p in groups[landward]]).boundary
        assert bands and unary_union(bands).hausdorff_distance(expected)<.2, ribbon


def verify_public_paving():
    streets = (ROOT/'StreetSurfaces.tscn').read_text()
    phases = re.findall(r'\[node name="([^"]+)" type="Node2D" parent="\."\]',streets)
    assert phases[-3:]==['Footways','Pullouts','Markings'], phases
    public = defaultdict(set)
    for parent,props in re.findall(r'\[node name="[^"]+" type="Polygon2D" parent="([^"]+)"\]([^\[]+)',streets):
        phase = parent.split('/')[0]
        if phase in ('Footways','Pullouts'):
            kind = re.search(r'(?:(?:Sub|Ext)Resource\("mat_|ground_material = &")([^"]+)',props)[1]
            public[phase].add(kind)
    assert public['Footways']=={'concrete','curb','gutter','lawn'}, public
    assert public['Pullouts']=={'concrete','parking','paint'}, public
    # A transparent edge cell used as a repeating floor exposes the material
    # underneath every 32 pixels, even where all polygon edges fit perfectly.
    for scene,kinds in [(streets,('concrete','stone','parking')),
                        ((ROOT/'FrontagePaving.tscn').read_text(),('walk','deck','yard'))]:
        for kind in kinds:
            texture = re.search(r'path="res://([^"]+)" id="'+kind+r'"',scene)[1]
            props = re.search(r'id="mat_'+kind+r'"\]([^\[]+)',scene)[1]
            x,y = map(int,re.search(r'tile_origin = Vector2\((\d+), (\d+)\)',props).groups())
            size = re.search(r'repeat_size = Vector2\((\d+), (\d+)\)',props)
            w,h = map(int,size.groups()) if size else (32,32)
            if kind in ('concrete','stone','walk','deck'):
                assert (w,h)==(64,64), kind
            with Image.open(ROOT.parents[1]/texture) as atlas:
                alpha = atlas.convert('RGBA').getchannel('A').crop((x,y,x+w,y+h))
                assert alpha.getextrema()==(255,255), (kind,texture,x,y,w,h)


def verify():
    verify_native_bands()
    verify_public_paving()
    layers = all_layers()
    # A rectangular plaza tile can visually narrow a lane even when every
    # collision sweep succeeds. Allow for the 0.1 px scene serialization.
    carriageway = travel_surface(districts()).buffer(-.15)
    for material, part, commercial in layers:
        if commercial and part.intersects(carriageway):
            assert part.intersection(carriageway).area < .01, (material,part.bounds)
    regions = np.array([shape for _,shape,_ in layers],dtype=object)
    tree = STRtree(regions)
    kinds = np.array([k for k,_,_ in layers]+[TRIM])
    def owner(xy):
        hits,idx = tree.query(points(xy),predicate='intersects')
        found = np.full(len(xy),-1)
        np.maximum.at(found,hits,idx)
        return kinds[found]
    def real_contact(geometry,pair):
        # At coincident edges GEOS can return a zero-area sliver from a sequence
        # of overlays. Accept a putative contact only where the source scenes
        # actually expose those two materials on its opposite banks.
        true_lines = []
        for line in get_parts(geometry):
            if line.geom_type!='LineString':
                continue
            path = np.asarray(line.coords)
            delta = np.diff(path,axis=0)
            norm = np.linalg.norm(delta,axis=1)
            mid = (path[1:]+path[:-1])/2
            normal = np.column_stack((-delta[:,1],delta[:,0]))/np.maximum(norm[:,None],1e-12)
            off = normal * np.minimum(norm[:,None]*.001,.00005)
            left,right = owner(mid+off),owner(mid-off)
            valid = ((left==pair[0]) & (right==pair[1])) | ((left==pair[1]) & (right==pair[0]))
            true_lines.extend((path[i],path[i+1]) for i in np.flatnonzero(valid))
        return MultiLineString(true_lines)

    mesh = decoded_paths()
    trees = {pair:STRtree(lines) for pair,lines in mesh.items()}
    totals = defaultdict(float)
    missing = defaultdict(float)
    examples = []
    # A different cell pitch and overlay algorithm avoid depending on mesh seams,
    # ring orientation, face matching or owner selection in the baker.
    pitch = 907
    cells = set()
    for kind,shape,_ in layers:
        if kind!=TRIM:
            l,t,r,b = np.floor_divide(shape.bounds,pitch).astype(int)
            cells.update((x,y) for x in range(l,r+1) for y in range(t,b+1))
    for x,y in sorted(cells):
        tile = box(x*pitch,y*pitch,(x+1)*pitch,(y+1)*pitch)
        window = tile.buffer(.2,join_style='mitre')
        remaining = window
        visible = defaultdict(list)
        # Peel the uppermost layer off, then resolve the still-exposed area below it.
        for idx in sorted(tree.query(window,predicate='intersects'),reverse=True):
            if remaining.is_empty:
                break
            part = intersection(remaining,regions[idx])
            if part.area>0:
                visible[layers[idx][0]].extend(polygon_parts(part))
                remaining = difference(remaining,regions[idx])
        borders = {k:unary_union(parts).boundary for k,parts in visible.items() if k!=TRIM}
        for i,(a,border) in enumerate(borders.items()):
            for b in list(borders)[i+1:]:
                if {a,b}=={'sand','wet_sand'}:
                    continue
                pair = pair_style(a,b)[0]
                contact = border.intersection(borders[b]).intersection(tile)
                if contact.length<=.001:
                    continue
                totals[pair] += contact.length
                coverage = []
                if pair in trees:
                    lookup = trees[pair]
                    coverage = lookup.geometries[lookup.query(window,predicate='intersects')]
                if len(coverage):
                    contact = contact.difference(unary_union(coverage).buffer(TOLERANCE,quad_segs=2))
                if not contact.is_empty and contact.length>.001:
                    contact = real_contact(contact,pair)
                if contact.length>.01:
                    missing[pair] += contact.length
                    if len(examples)<10:
                        examples.append((pair,round(contact.length,3),contact.bounds))
    print(f'Checked {len(totals)} visible material pairs, {sum(totals.values()):,.1f} native pixels of interfaces')
    if missing:
        raise AssertionError(f'Uncovered length {dict(missing)}. Examples {examples}')
    assert set(totals)==set(mesh), 'Mesh has a material pair which is never visible'
    # Probe both banks along every emitted centerline. Differentiate a true
    # material change from a strip over a hidden boundary or reversed artwork.
    for pair,lines in mesh.items():
        start = np.concatenate([np.asarray(l.coords)[:-1] for l in lines])
        end = np.concatenate([np.asarray(l.coords)[1:] for l in lines])
        length = np.linalg.norm(end-start,axis=1)
        ok = length<.025
        tangent = (end-start)/np.maximum(length[:,None],.000001)
        normal = np.column_stack((-tangent[:,1],tangent[:,0]))
        mid = (start+end)/2
        for step in (.00005,.000005,.0004,.003,.015):
            idx = np.flatnonzero(~ok)
            ok[idx] = (owner(mid[idx]-step*normal[idx])==pair[0]) & (owner(mid[idx]+step*normal[idx])==pair[1])
        if not ok.all():
            idx = np.flatnonzero(~ok)
            raise AssertionError(f'{pair}: {len(idx)} incorrect banks at {mid[idx[:5]]}, lengths {length[idx[:5]]}')
    print('No uncovered contacts or reversed banks at native-pixel resolution.')


if __name__=='__main__':
    verify()
