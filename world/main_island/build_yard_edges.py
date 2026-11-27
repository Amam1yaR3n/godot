"""Fit intact native boundary modules to the surveyed sides and rear of each home."""
from collections import defaultdict
from zlib import crc32

import numpy as np
from shapely import contains_xy
from shapely.geometry import box
from shapely.ops import unary_union
from shapely.prepared import prep

from boundary_materials import PROFILES, RUN_MODULES, enclosure_material

HOMES = {'ConchCottage','MobileHome','CarportBungalow','CanalStiltHouse','CanalVilla',
         'CourtyardApartments','CourtyardRentals','BayResidences','UrbanTownhouses',
         'ShopfrontFlats','HardwareFlats'}
SHARED = {'CourtyardApartments','CourtyardRentals','BayResidences','UrbanTownhouses',
          'ShopfrontFlats','HardwareFlats'}


def home_plot(scene, family, lot, front):
    """Split the gap between neighboring buildings; the open flank gets the deeper yard."""
    l,t,r,b = lot.bounds
    seed = crc32(f'{family}/{int(l)}/{int(t)}'.encode())
    rng = np.random.default_rng(seed)
    margins = []
    for dx,dy in ((-1,0),(0,-1),(1,0),(0,1)):
        outward = dx*front[0]+dy*front[1]
        cap = rng.uniform(34,52) if outward==1 else rng.uniform(78,160) if outward==-1 else rng.uniform(58,119)
        # Deep side plots on quieter streets can hold a working yard or shared
        # terrace. The same neighbour bisector still limits every extension.
        # Preserve the surveyed open garden between the Orchard Lane houses.
        if ((round(l),round(t)) != (-14256,10406) and seed%5==2 and outward<=0
                and PROFILES[scene.block] in ('grove','gardens','cape','marsh')):
            cap += 85 if outward==-1 else 54
        probe = (box(r,t,r+2*cap,b) if dx==1 else box(l-2*cap,t,l,b) if dx==-1 else
                 box(l,b,r,b+2*cap) if dy==1 else box(l,t-2*cap,r,t))
        for idx in scene.neighbors.query(probe,predicate='intersects'):
            other = scene.neighbors.geometries[idx]
            if not other.equals(lot):
                cap = min(cap, max(16, lot.distance(other)*.5))
        margins.append(round(cap))
    w,n,e,s = margins
    return box(l-w,t-n,r+e,b+s), seed


# Frame order shared by both hedge families and the masonry wall atlas.
PORT_FRAME = {frozenset(ports): frame for frame, ports in
              enumerate(('EW','NS','NE','ES','SW','WN','E','S','W','N'))}


def connected_boundaries(edges):
    neighbors = defaultdict(set)
    for p,q in edges:
        neighbors[p].add(q)
        neighbors[q].add(p)
    groups = []
    remaining = set(neighbors)
    while remaining:
        group = {remaining.pop()}
        stack = list(group)
        while stack:
            adjacent = neighbors[stack.pop()] & remaining
            remaining.difference_update(adjacent)
            group.update(adjacent)
            stack.extend(adjacent)
        groups.append(group)
    return groups,neighbors


def join_boundaries(edges, scene, allowed, hw, hh, lot, front):
    # Short steps at an angled curb can fail on one side of a grid corner.
    # Try the two orthogonal ways around it, keeping gates and drives clear.
    groups,neighbors = connected_boundaries(edges)
    owners = {p:i for i,group in enumerate(groups) for p in group}
    ends = sorted(p for p,other in neighbors.items() if len(other)==1)
    candidates = []
    for i,p in enumerate(ends):
        for q in ends[i+1:]:
            steps = abs(q[0]-p[0])//32 + abs(q[1]-p[1])//20
            if owners[p]!=owners[q] and steps<=4:
                candidates.append((steps,p,q))
    l,t,r,b = lot.bounds
    frontage = max(x*front[0]+y*front[1] for x,y in ((l,t),(r,b),(l,b),(r,t)))
    for _,p,q in sorted(candidates):
        if owners[p]==owners[q] or len(neighbors[p])!=1 or len(neighbors[q])!=1:
            continue
        for bend in ((p[0],q[1]),(q[0],p[1])):
            path = [p]
            for target in (bend,q):
                x,y = path[-1]
                dx,dy = target[0]-x,target[1]-y
                count = abs(dx)//32 + abs(dy)//20
                path.extend((x+dx*i//count,y+dy*i//count) for i in range(1,count+1))
            if any(v in neighbors or v[0]*front[0]+v[1]*front[1]>frontage+4 for v in path[1:-1]):
                continue
            links = [tuple(sorted(pair)) for pair in zip(path,path[1:])]
            feet = [box(a[0]-hw,a[1]-hh,b[0]+hw,b[1]+hh) for a,b in links]
            if not all(allowed.covers(foot) and scene.free(foot) for foot in feet):
                continue
            for (a,b),foot in zip(links,feet):
                edges[a,b] = foot
                neighbors[a].add(b)
                neighbors[b].add(a)
            first,second = owners[p],owners[q]
            groups[first].update(groups[second])
            groups[first].update(path)
            for v in groups[first]:
                owners[v] = first
            groups[second].clear()
            break
    # A side clipped away from the rest by an access easement cannot form
    # a continuous enclosure. Use the longest connected boundary of the lot.
    if edges:
        lengths = defaultdict(int)
        for a,b in edges:
            lengths[owners[a]] += b[0]-a[0]+b[1]-a[1]
        best = min(lengths,key=lambda i:(-lengths[i],min(groups[i])))
        return {pair:data for pair,data in edges.items() if owners[pair[0]]==best}
    return {}


def straighten_jogs(edges, scene, allowed, hw, hh):
    """Flatten a one-cell detour where a straight side can continue safely."""
    _, neighbors = connected_boundaries(edges)
    for p in sorted(neighbors):
        for a in sorted(neighbors[p]):
            if a not in neighbors[p]:
                continue
            for step_end in neighbors[a] - {p}:
                dx, dy = step_end[0]-a[0], step_end[1]-a[1]
                if (a[0]-p[0])*dx + (a[1]-p[1])*dy != 0:
                    continue
                # The new line must extend an existing straight boundary.
                if (p[0]-dx,p[1]-dy) not in neighbors[p]:
                    continue
                detour, direct = [p,a], [p]
                for i in range(1,4):
                    b = a[0]+i*dx, a[1]+i*dy
                    q = p[0]+i*dx, p[1]+i*dy
                    if b not in neighbors[detour[-1]]:
                        break
                    detour.append(b)
                    direct.append(q)
                    if q not in neighbors[b]:
                        if q in neighbors:
                            break
                        continue
                    detour.append(q)
                    replacement = {}
                    for v,w in zip(direct,direct[1:]):
                        start,end = sorted((v,w))
                        foot = box(start[0]-hw,start[1]-hh,end[0]+hw,end[1]+hh)
                        if not allowed.covers(foot) or not scene.free(foot):
                            break
                        replacement[start,end] = foot
                    if len(replacement)==i:
                        for v,w in zip(detour,detour[1:]):
                            del edges[tuple(sorted((v,w)))]
                            neighbors[v].remove(w)
                            neighbors[w].remove(v)
                        edges.update(replacement)
                        for v,w in replacement:
                            neighbors[v].add(w)
                            neighbors[w].add(v)
                    break


def fit_edges(scene, rows, allowed, lot, front, family, seed):
    l,t,r,b = lot.bounds
    hedge = 'RoundedHedge' if family in SHARED or seed%3 else 'BroadHedge'
    w,h = (7,5) if hedge == 'RoundedHedge' else (11,7)
    edges = {}
    for (vertical,fixed),starts in sorted(rows.items()):
        pitch = 20 if vertical else 32
        starts = sorted(set(starts))
        cuts = [0,*[i for i in range(1,len(starts)) if starts[i]!=starts[i-1]+pitch],len(starts)]
        for a,z in zip(cuts,cuts[1:]):
            begin,end = starts[a],starts[z-1]+pitch
            cx,cy = (fixed,(begin+end)/2) if vertical else ((begin+end)/2,fixed)
            rear = (cx-(l+r)/2)*front[0]+(cy-(t+b)/2)*front[1] < -4
            material = hedge
            rail = rear and not vertical and seed%3 != 0 and end-begin>=96
            masonry_return = (family in SHARED and rear and seed%4==0) or (not rear and seed%8==0)
            if masonry_return and not rail:
                material = 'YardWall'
            hw,hh = (6,4) if material=='YardWall' else (w,h)
            for start in starts[a:z]:
                p,q = ((fixed,start),(fixed,start+pitch)) if vertical else ((start,fixed),(start+pitch,fixed))
                foot = box(p[0]-hw,p[1]-hh,q[0]+hw,q[1]+hh)
                if allowed.covers(foot) and scene.free(foot):
                    edges[p,q] = foot

    # A diagonal cell contact has no native three- or four-way module.
    degree = defaultdict(int)
    for p,q in edges:
        degree[p] += 1
        degree[q] += 1
    edges = {pair:data for pair,data in edges.items() if all(degree[v]<=2 for v in pair)}
    edges = join_boundaries(edges,scene,allowed,w,h,lot,front)
    straighten_jogs(edges,scene,allowed,w,h)
    return edges if len(edges) >= 2 else {}


def emit_edges(scene, edges, kind):
    ports = defaultdict(set)
    spans = defaultdict(list)
    for (p,q),foot in sorted(edges.items()):
        vertical = p[0]==q[0]
        forward,back = ('S','N') if vertical else ('E','W')
        ports[p].add(forward)
        ports[q].add(back)
        spans[vertical,p[0] if vertical else p[1]].append((p,q,foot))
    pieces = {point:(kind,PORT_FRAME[frozenset(links)]) for point,links in ports.items()}
    runs = []
    for edges_on_line in spans.values():
        cuts = [0,*[i for i in range(1,len(edges_on_line)) if edges_on_line[i-1][1]!=edges_on_line[i][0]],len(edges_on_line)]
        for a,z in zip(cuts,cuts[1:]):
            span = unary_union([foot for _,_,foot in edges_on_line[a:z]]).envelope
            scene.reserve(span)
            runs.append(span)
    # Store a straight hedge as one body. Cap just the ends that do not
    # connect to another module. Each elbow retains its own L-shaped collider.
    for point in sorted(pieces):
        if point not in pieces:
            continue
        kind,frame = pieces.pop(point)
        length = 1
        if kind in RUN_MODULES and frame in (0,1,6,7):
            axis = frame % 2
            dx,dy = (0,20) if axis else (32,0)
            last_frame = frame
            while last_frame != 8+axis:
                nxt = point[0]+dx*length,point[1]+dy*length
                if pieces.get(nxt) not in ((kind,axis),(kind,8+axis)):
                    break
                _,last_frame = pieces.pop(nxt)
                length += 1
            if length>1:
                scene.hedge_runs[kind,point] = length
                scene.hedge_links[kind,point] = int(frame==axis) + 2*int(last_frame==axis)
                frame = axis
        scene.emit(kind,point,None,None)
        scene.court_options[kind,point] = ('piece',str(frame))
    return runs


def boundary_runs(scene, yard, lot, front, family, seed, clearances):
    # Trace the outside of the clipped holding on a 32 x 20 module grid. Looking at
    # filled cells also resolves diagonal curbs into short orthogonal returns.
    outline = yard.union(lot).buffer(-12,join_style='mitre')
    if outline.is_empty:
        return []
    l,t,r,b = outline.bounds
    xs = np.arange(round(l)+1,r,32)
    ys = np.arange(round(t)+1,b,20)
    if len(xs)<2 or len(ys)<2:
        return []
    valid = contains_xy(outline,xs[None,:],ys[:,None])
    cells = valid[:-1,:-1] & valid[1:,:-1] & valid[:-1,1:] & valid[1:,1:]
    rows = defaultdict(list)
    l,t,r,b = lot.bounds
    front_line = max(x*front[0]+y*front[1] for x,y in ((l,t),(r,b),(l,b),(r,t)))
    # The frontage opens onto its original walk. Side wings may reach the
    # front corner but never span a door or driveway.
    for j,i in zip(*np.nonzero(cells)):
        x,y = int(xs[i]),int(ys[j])
        for vertical,fixed,start,neighbor in (
                (False,y,x,(j-1,i)),(False,y+20,x,(j+1,i)),
                (True,x,y,(j,i-1)),(True,x+32,y,(j,i+1))):
            jj,ii = neighbor
            if 0<=jj<cells.shape[0] and 0<=ii<cells.shape[1] and cells[jj,ii]:
                continue
            # A cut-out for an existing porch or service apron can create a
            # second parallel edge facing back at the house. Only the outside
            # of the holding is a property boundary.
            if vertical and ((ii<i and fixed>l) or (ii>i and fixed<r)):
                continue
            if not vertical and ((jj<j and fixed>t) or (jj>j and fixed<b)):
                continue
            cx,cy = (fixed,start+10) if vertical else (start+16,fixed)
            if cx*front[0]+cy*front[1] > front_line+4:
                continue
            rows[vertical,fixed].append(start)
    forbidden = [clearances.geometries[i] for i in clearances.query(yard,predicate='intersects')]
    allowed = prep(yard.difference(unary_union(forbidden)).difference(lot.buffer(14)))
    profile = PROFILES[scene.block]
    # Larger shared developments also occur on the residential high streets.
    if family in SHARED and profile in ('grove','gardens','cape') and seed % 2:
        profile = 'residences'
    material = enclosure_material(profile,seed)
    if scene.block in ('CanalLane','BayGardens','LagoonRoad','ShorebirdLane') and family not in SHARED and seed % 3 == 1:
        if material in ('TimberFence','CedarSlatRail','PicketPanel'):
            material = 'QuayRopePanel'
    edges = fit_edges(scene,rows,allowed,lot,front,family,seed)
    span = sum(q[0]-p[0]+q[1]-p[1] for p,q in edges)
    if span < 96:
        # Narrow courts can fall between grid lines. Fit one complete run to
        # the longest available side/rear edge, using the actual free strip.
        limit = box(l-320 if front[0]!=-1 else l,t-320 if front[1]!=-1 else t,
                    r+320 if front[0]!=1 else r,b+320 if front[1]!=1 else b)
        safe = prep(yard.intersection(limit).difference(unary_union(forbidden)).difference(lot.buffer(2)))
        best = None
        best_length = span
        for vertical in (r-l < b-t, r-l >= b-t):
            lo,hi = (yard.bounds[0],yard.bounds[2]) if vertical else (yard.bounds[1],yard.bounds[3])
            begin,end = (yard.bounds[1],yard.bounds[3]) if vertical else (yard.bounds[0],yard.bounds[2])
            pitch = 20 if vertical else 32
            for fixed in range(round(lo)+5,round(hi)-3,4):
                for offset in (0,pitch//2):
                    run = 0
                    for start in range(round(begin)+offset,round(end)-pitch+1,pitch):
                        x,y = (fixed,start+pitch//2) if vertical else (start+pitch//2,fixed)
                        hw,hh = (6,10) if vertical else (16,4)
                        foot = box(x-hw,y-hh,x+hw,y+hh)
                        run = run+1 if safe.covers(foot) and scene.free(foot) else 0
                        extent = (run-1)*pitch
                        if extent >= 64 and extent > best_length:
                            best_length = extent
                            first = start-extent
                            best = ((fixed,first) if vertical else (first,fixed),start+pitch,vertical)
        if best:
            start,end,vertical = best
            # This strip was surveyed for a slim footprint. Broad planting
            # can move to a narrow masonry boundary on the entire property.
            result = scene.yard_run(material,start,end,vertical,safe)
            if not result:
                result = scene.yard_run('YardWall',start,end,vertical,safe)
            return result
        # An open court reads better than a detached pair of end posts.
        if span < 64:
            return []
    return emit_edges(scene,edges,material)
