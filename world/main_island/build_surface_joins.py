"""Bake native edge ribbons from the visible subdivision of the shipped ground scenes."""
from collections import defaultdict
import base64
import re
import struct

import numpy as np
from PIL import Image, ImageDraw
from shapely import (STRtree, box, get_parts, intersection, line_merge, make_valid,
                     points, unary_union)
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.affinity import translate

from build_map import ROOT
from build_commercial import FLOOR_SOURCES, atlas_footprint

# Wet/dry sand, swash, dune lip, road shoulders, kerbs and bridge joints are
# already layered edge treatments. Do not paint a second seam across them.
TRIM = 'trim'
NATIVE_EDGES = {'Ocean','Shelf','Shoal','Swash','DuneEdge','Shoulder','RoadEdge','Asphalt','LaneSurface'}
BRIDGE_PARTS = {'Pier','PierShadow','Deck','DeckShadow','DeckJoint','Parapet','Cap'}
NATIVE_EDGES.update(BRIDGE_PARTS, ('Southwest'+k for k in BRIDGE_PARTS))
MATERIAL = {'Grass':'grass','Sand':'sand','WetSand':'wet_sand',
            'sandmargin':'sand','sandtrail':'sand','DuneEdge':'sand',
            'walk':'entrywalk','yard':'entryyard','deck':'entrydeck',
            'curb':TRIM,'gutter':TRIM,'paint':TRIM,'parking':'parking'}
BASE = {'grass':'grass','gravel':'gravel','soil':'soil','concrete':'concrete',
        'sand':'gravel','wet_sand':'gravel','mulch':'soil','needles':'soil','damp':'soil',
        'mud':'soil','wood':'concrete','brick':'concrete','parking':'concrete'}
BASE.update(lawn='grass',stone='concrete',entrywalk='concrete',entryyard='concrete',entrydeck='concrete',
            promenade='concrete',terrazzo='concrete',transit='concrete',terrace='concrete',market='concrete',
            servicefloor='concrete',boardwalk='concrete',quaylawn='grass',gardensoil='soil')
ORDER = ('grass','gravel','soil','concrete')
TONE = {'grass':'a7bf95','gravel':'c7b99e','soil':'b49d83','concrete':'c9bba1',
        'sand':'e3cba7','wet_sand':'c3ac90','mulch':'95816c','needles':'ac9477',
        'damp':'95836e','mud':'927f6f','wood':'b49777','brick':'bd9787','parking':'89999d'}
TONE.update(lawn='a6bd94',stone='cfbf9f',entrywalk='c8b89e',entryyard='b8ad9c',entrydeck='b69c7f',
            promenade='c5b59c',terrazzo='cbbca9',transit='c4bbab',terrace='caa990',market='c1a58c',
            servicefloor='bbb4a4',boardwalk='b99776',quaylawn='a6bd94',gardensoil='95836e')
SCENE_POLYGON = re.compile(r'\[node name="([^"]+)" type="Polygon2D" parent="([^"]+)"\]\n([^\[]+)')
CELL = 1024


def polygon_layers(path, native_edges=NATIVE_EDGES):
    # Nodes are serialized phase by phase, but Godot draws the children of each
    # block together. Reassemble the hierarchy before resolving overlaps.
    text = path.read_text()
    parents = {f'{parent}/{name}'.removeprefix('./'): [] for name,parent in
               re.findall(r'\[node name="([^"]+)" type="Node2D" parent="([^"]+)"\]',text)}
    for name,parent,props in SCENE_POLYGON.findall(text):
        coords = re.search(r'polygon = PackedVector2Array\(([^)]+)\)',props)
        if not coords:
            continue
        raw = np.fromstring(coords[1],sep=',').reshape(-1,2)
        mat = re.search(r'material = (?:Sub|Ext)Resource\("mat_([^"]+)"\)',props)
        if path.name == 'MainIsland.tscn':
            base_name = re.sub(r'[\d_]+$','',name)
            if base_name == 'SandRelief':
                continue  # Transparent wind marks on the original dry sand.
            kind = TRIM if base_name in native_edges else MATERIAL[base_name]
        elif mat:
            tag = mat[1]
            kind = MATERIAL.get(tag,tag)
        else:
            tag = re.search(r'metadata/ground_material = &"([^"]+)"',props)
            if tag is None:
                raise ValueError(f'Missing material on {path.name}/{parent}/{name}')
            kind = MATERIAL[tag[1]]
        if kind == 'litter':
            continue  # The transparent scattered leaves retain the floor below.
        parents.setdefault(parent,[]).append((kind,Polygon(raw)))
    phases = list(dict.fromkeys(p.split('/')[0] for p in parents))
    for phase in phases:
        for parent,rows in parents.items():
            if parent.split('/')[0]==phase:
                yield from rows


def polygon_parts(shape):
    if shape.is_empty:
        return
    if shape.geom_type=='Polygon':
        yield shape
    elif shape.geom_type in ('MultiPolygon','GeometryCollection'):
        for child in shape.geoms:
            yield from polygon_parts(child)


def all_layers(native_edges=NATIVE_EDGES):
    layers = []
    def add(kind, shape, commercial=False):
        if kind not in BASE and kind!=TRIM:
            raise ValueError(f'Unclassified floor material {kind}')
        for part in polygon_parts(make_valid(shape)):
            layers.append((kind,part,commercial))
    for file in ('MainIsland.tscn','FrontagePaving.tscn','StreetSurfaces.tscn'):
        for kind,shape in polygon_layers(ROOT/file, native_edges):
            add(kind,shape)
    # Read the floor cells that Godot actually instantiates, including the
    # calculated boardwalk corners. Tile overlays (paint, drains, mats) retain
    # their own artwork in the layer above the rims.
    district_scene = (ROOT/'CommercialPaving.tscn').read_text()
    for chunk in district_scene.split('[node ')[1:]:
        header,_,properties = chunk.partition('\n')
        if 'type="Polygon2D"' in header:
            raw = re.search(r'polygon = PackedVector2Array\(([^)]+)\)',properties)
            material = re.search(r'metadata/ground_material = &"([^"]+)"',properties)
            add(material[1] if material else 'concrete', Polygon(np.fromstring(raw[1],sep=',').reshape(-1,2)),True)
        elif 'type="TileMapLayer"' in header:
            pos = re.search(r'position = Vector2\(([^)]+)\)',properties)
            x,y = np.fromstring(pos[1],sep=',')
            data = re.search(r'tile_map_data = PackedByteArray\("([^"]+)"\)',properties)
            tiles = defaultdict(list)
            for i,j,source,u,v,flags in struct.iter_unpack('<hhHHHH',base64.b64decode(data[1])[2:]):
                if source in FLOOR_SOURCES:
                    if flags:
                        raise ValueError(f'Unsupported floor transform {flags} for source {source}')
                    tiles[source].append(translate(atlas_footprint(source,u+8*v),x+i*32,y+j*32))
            for source,parts in tiles.items():
                add(FLOOR_SOURCES[source][0],unary_union(parts),True)
    return layers


def pair_style(a,b):
    timber = {'wood','boardwalk','entrydeck'}
    def rank(k):
        return ORDER.index(BASE[k]),k=='parking',k in timber,k
    a,b = sorted((a,b),key=rank)
    first,second = BASE[a],BASE[b]
    if b in timber and a in ('sand','wet_sand'):
        first,second = 'sand','wood'
    elif first == second == 'concrete':
        if b=='parking':
            second = 'parking'
        elif b in timber and a not in timber:
            second = 'wood'
    elif first==second and first!='grass':
        first,second = 'gravel','soil'
    return (a,b),f'{first}_{second}'


def interfaces(layers):
    # Node the actual outlines at every intersection, including holes and T
    # junctions. The visible layer is constant on each open side of such an edge.
    regions = np.array([p for _,p,_ in layers],dtype=object)
    tree = STRtree(regions)
    kinds = [k for k,_,_ in layers] + [TRIM]
    district = [c for _,_,c in layers] + [False]
    segments = defaultdict(dict)
    labels = np.array(kinds)
    def owners(xy):
        sample,layer = local_tree.query(points(xy),predicate='intersects')
        top = np.full(len(xy),-1)
        np.maximum.at(top,sample,ids[layer])
        return top
    active = set()
    for kind,p,_ in layers:
        if kind==TRIM:
            continue
        l,t,r,b = np.floor_divide(p.bounds,CELL).astype(int)
        active.update((i,j) for i in range(l,r+1) for j in range(t,b+1))
    for i,j in sorted(active):
        x,y = i*CELL,j*CELL
        cell = box(x,y,x+CELL,y+CELL)
        halo = cell.buffer(10,cap_style='square',join_style='mitre')
        ids = tree.query(halo,predicate='intersects')
        if len(ids)<2:
            continue
        clipped = intersection(regions[ids],halo)
        local_tree = STRtree(clipped)
        bounds = [part.boundary for geometry in clipped for part in polygon_parts(geometry)]
        # Snap only the intersection network, well below a game pixel. This
        # nodes decimal-collinear edges even when binary floating-point puts
        # an original endpoint a few ulps off its neighboring line.
        network = unary_union([*bounds,cell.boundary,halo.boundary],grid_size=.000001)
        lines = [np.asarray(line.coords) for line in get_parts(network)]
        starts = np.concatenate([p[:-1] for p in lines])
        ends = np.concatenate([p[1:] for p in lines])
        mid = (starts+ends)/2
        valid = (mid[:,0]>=x) & (mid[:,0]<x+CELL) & (mid[:,1]>=y) & (mid[:,1]<y+CELL)
        starts,ends,mid = starts[valid],ends[valid],mid[valid]
        direction = ends-starts
        lengths = np.linalg.norm(direction,axis=1)
        # This is a sidedness test on fully noded linework, not a sampling
        # interval. It resolves a short return as well as a long straight edge.
        normal = np.column_stack((-direction[:,1],direction[:,0])) / np.maximum(lengths[:,None],1e-12)
        epsilon = np.minimum(.00005,lengths[:,None]*.001)
        left,right = owners(mid+normal*epsilon),owners(mid-normal*epsilon)
        candidate = (labels[left]!=labels[right]) & (labels[left]!=TRIM) & (labels[right]!=TRIM)
        widths = np.full(len(left),.0001)
        # Crop the motif at skinny parcels, shoulder strips and three-way joins.
        # Only extend a bank through material that still belongs to that side.
        live = np.flatnonzero(candidate)
        for step in (.125,.5,2,4,8):
            ok = ((labels[owners(mid[live]+normal[live]*step)]==labels[left[live]]) &
                  (labels[owners(mid[live]-normal[live]*step)]==labels[right[live]]))
            live = live[ok]
            widths[live] = step
        for a,b,l,r,width in zip(starts[candidate],ends[candidate],left[candidate],right[candidate],widths[candidate]):
            ka,kb = kinds[l],kinds[r]
            if ka==kb or TRIM in (ka,kb) or {ka,kb}=={'sand','wet_sand'}:
                continue
            pair,_ = pair_style(ka,kb)
            start,end = tuple(np.round(a,6)),tuple(np.round(b,6))
            if start!=end:
                segment = (start,end) if ka==pair[1] else (end,start)
                segments[district[l] or district[r],pair][segment] = width
    return segments


def write_edges(segments, commercial):
    scene = ['[gd_scene format=3]','']
    pairs = sorted(pair for district,pair in segments if district==commercial)
    styles = {pair:pair_style(*pair)[1] for pair in pairs}
    for style in sorted(set(styles.values())):
        scene.append(f'[ext_resource type="Texture2D" path="res://ground/surface_joins/{style}/edge.png" id="{style}"]')
    scene.append('[ext_resource type="Shader" path="res://world/main_island/join_tint.gdshader" id="tint"]')
    for pair,style in styles.items():
        if '_'.join(pair)==style:
            continue
        scene.extend(['',f'[sub_resource type="ShaderMaterial" id="mat_{"_".join(pair)}"]',
                      'shader = ExtResource("tint")'])
        for side,src,dest in zip(('first','second'),style.split('_'),pair):
            scene.append(f'shader_parameter/{side}_shift = Vector3({rgb_delta(src,dest)})')
    scene.extend(['','[node name="SurfaceJoins" type="Node2D"]','texture_filter = 1','texture_repeat = 2'])
    for pair,style in styles.items():
        key = '_'.join(pair)
        pieces = segments[commercial,pair]
        merged = line_merge(MultiLineString(sorted(pieces)),directed=True)
        chunks = defaultdict(list)
        for line in get_parts(merged):
            path = np.asarray(line.coords)
            chunks[tuple(np.floor_divide(path[len(path)//2],CELL*2).astype(int))].append(path)
        for (cx,cy),paths in sorted(chunks.items()):
            verts,uv,faces = [],[],[]
            for p in paths:
                delta = np.diff(p,axis=0)
                lengths = np.linalg.norm(delta,axis=1)
                normals = np.column_stack((-delta[:,1],delta[:,0]))/lengths[:,None]
                miter = np.vstack((normals[0],normals[:-1]+normals[1:],normals[-1]))
                closed = np.array_equal(p[0],p[-1])
                if closed:
                    miter[0] = miter[-1] = normals[-1]+normals[0]
                miter /= np.maximum(np.linalg.norm(miter,axis=1)[:,None],.001)
                miter /= np.maximum((miter*np.vstack((normals,normals[-1]))).sum(axis=1)[:,None],.6)
                along = np.r_[0,np.cumsum(lengths)]
                if closed:
                    miter[-1] = miter[0]
                    along *= max(1,round(along[-1]/64))*64/along[-1]
                radii = np.array([pieces[tuple(a),tuple(b)] for a,b in zip(p,p[1:])])
                widths = np.r_[radii[0],np.minimum(radii[1:],radii[:-1]),radii[-1]]
                if closed:
                    widths[0] = widths[-1] = min(widths[0],widths[-1])
                for i,(point,normal,u,width) in enumerate(zip(p,miter,along,widths)):
                    j = len(verts)
                    verts.extend((point-normal*width,point+normal*width))
                    uv.extend(((u,8-width),(u,8+width)))
                    if i:
                        faces.extend((f'PackedInt32Array({j-2}, {j}, {j+1})',
                                      f'PackedInt32Array({j-2}, {j+1}, {j-1})'))
            scene.extend(['',f'[node name="{key}_{cx}_{cy}" type="Polygon2D" parent="."]',
                          f'texture = ExtResource("{style}")'])
            if key!=style:
                scene.append(f'material = SubResource("mat_{key}")')
            for field,values in (('polygon',verts),('uv',uv)):
                numbers = ', '.join(f'{v:.6f}'.rstrip('0').rstrip('.') for point in values for v in point)
                scene.append(f'{field} = PackedVector2Array({numbers})')
            scene.append('polygons = ['+', '.join(faces)+']')
    name = 'CommercialSurfaceJoins' if commercial else 'SurfaceJoins'
    (ROOT/f'{name}.tscn').write_text('\n'.join(scene)+'\n')


def rgb_delta(source,destination):
    a,b = bytes.fromhex(TONE[source]),bytes.fromhex(TONE[destination])
    return ', '.join(f'{(v-u)/255:.5f}' for u,v in zip(a,b))


def write_footing_mask(footing, path):
    tiles = {}
    tile_ids = bytearray()
    for y in range(0, footing.height, 32):
        for x in range(0, footing.width, 32):
            bits = footing.crop((x, y, x + 32, y + 32)).tobytes()
            index = tiles.setdefault(bits, len(tiles))
            tile_ids.extend(struct.pack("<H", index))

    def packed(data):
        return 'PackedByteArray("' + base64.b64encode(data).decode("ascii") + '")'

    path.write_text('\n'.join([
        '[gd_resource type="Resource" format=4]', '',
        '[ext_resource type="Script" path="res://world/main_island/footing_mask.gd" id="mask"]', '',
        '[resource]', 'script = ExtResource("mask")',
        f'size = Vector2i({footing.width}, {footing.height})',
        f'tile_ids = {packed(tile_ids)}', f'tiles = {packed(b"".join(tiles))}', ''
    ]))


def write_footing(layers, filename, materials, cell_size=4):
    # The ocean bounds also define the playable world's coordinate system.
    x0, y0, x1, y1 = layers[0][1].bounds
    size = (round((x1 - x0) / cell_size), round((y1 - y0) / cell_size))
    footing = Image.new('1', size)
    pen = ImageDraw.Draw(footing)

    def ring_pixels(ring):
        return [((x - x0) / cell_size, (y - y0) / cell_size) for x, y in ring.coords]

    for material, shape, _ in layers:
        covered = material in materials
        if shape.interiors:
            # A boardwalk can surround a patch of lawn. Paint only the deck.
            stencil = Image.new('1', size)
            draw = ImageDraw.Draw(stencil)
            draw.polygon(ring_pixels(shape.exterior), fill=1)
            for hole in shape.interiors:
                draw.polygon(ring_pixels(hole), fill=0)
            footing.paste(int(covered), (0, 0, *size), stencil)
        else:
            pen.polygon(ring_pixels(shape.exterior), fill=int(covered))
    footing.save(ROOT / filename, optimize=True)
    write_footing_mask(footing, (ROOT / filename).with_suffix(".tres"))


def build_joins():
    layers = all_layers()
    write_footing(layers, 'grass_footing.png', {k for k in BASE if BASE[k] == 'grass'})
    # The narrow dune fringe has sand underfoot, but retains its own visual seam.
    footing_layers = all_layers(NATIVE_EDGES - {'DuneEdge'})
    write_footing(footing_layers, 'sand_footing.png', {'sand', 'wet_sand'})
    write_footing(footing_layers, 'soft_footing.png',
                  {k for k, base in BASE.items() if base in {'grass', 'soil', 'gravel'}}, cell_size=8)
    segments = interfaces(layers)
    for commercial in (False,True):
        write_edges(segments,commercial)
    from build_street_wear import build as build_wear
    build_wear()
    from build_chunks import bake as bake_chunks
    bake_chunks()
    print(f'{sum(map(len,segments.values()))} visible surface segments, '
          f'{len(set(pair for _,pair in segments))} material pairs')


if __name__=='__main__':
    build_joins()
