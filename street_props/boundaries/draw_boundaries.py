"""Native courtyard panels (48 px between posts) and ten-port 32 × 20 modules."""
from math import sqrt
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PORTS = ("EW", "NS", "NE", "ES", "SW", "WN", "E", "S", "W", "N")
PLANTS = {"PittosporumHedge", "HibiscusHedge"}
WALLS = {"PrecastWall", "FieldstoneWall", "BrickGardenWall", "BreezeBlockWall"}
INK = dict(PittosporumHedge="#415952", HibiscusHedge="#40503e", PrecastWall="#686762",
           FieldstoneWall="#63584c", BrickGardenWall="#68564e", BreezeBlockWall="#877a69")


def axes(ports, x, y):
    """Distance to the two connected arms in ground coordinates."""
    west, east = (-64 if "W" in ports else 0), (64 if "E" in ports else 0)
    north, south = (-60 if "N" in ports else 0), (60 if "S" in ports else 0)
    return max(west-x, 0, x-east), max(north-y, 0, y-south)


def leaf_clusters(kind, ports, height):
    # Model overlapping crowns on the continuous ground grid. A bay has a
    # tall back crown and a lower, offset spray that drapes over its face.
    axis = {(0,0)}
    for side,dx,dy in (("E",16,0),("W",-16,0),("S",0,10),("N",0,-10)):
        if side in ports:
            axis.update((dx*i,dy*i) for i in range(1,5))
    clusters = []
    for x,y in sorted(axis):
        odd = (x//16 + y//10) % 2
        clusters.append((x-1, y-1+odd, 10, 6, height-odd))
        if kind == "PittosporumHedge":
            clusters.append((x+4, y+2, 8, 5, height-3+odd))
            clusters.append((x-5, y+2, 6, 4, height-5))
        else:
            clusters.append((x+5, y+1, 8, 5, height-2))
            clusters.append((x-4, y+3, 6, 4, height-4+odd))
    return clusters


def leaf_surface(clusters, x, y):
    best, shade = -1, 0
    for cx,cy,width,depth,height in clusters:
        dx,dy = (x-cx)/width, (y-cy)/depth
        r2 = dx*dx + dy*dy
        if r2 > 1:
            continue
        dome = sqrt(1-r2)
        z = 2 + (height-2)*dome
        if z > best:
            best = z
            shade = dome - .30*dx - .65*dy
    return round(best), shade


def leaf_color(kind, x, y, z, top, shade):
    if kind == "PittosporumHedge":
        deep, mid, leaf, light = "#526f62", "#718c72", "#95a888", "#b3c09a"
    else:
        deep, mid, leaf, light = "#4d6145", "#6b8157", "#93a16c", "#acb67a"
    if z < top:
        return deep
    if shade < .45:
        return mid if (x-y)%8 < 3 else deep
    if shade < .83:
        return mid
    if shade > 1.12 and (x+y//2)%8 < 5:
        return light
    return leaf


def wall_contains(ports, x, y, width, depth):
    dx, dy = axes(ports,x,y)
    return (dx < width and abs(y) < depth) or (abs(x) < width and dy < depth)


def masonry(kind, ports, x, y, z, height):
    cap = z >= height-2
    if not wall_contains(ports,x,y,5 if cap else 4,4 if cap else 3):
        return None
    horizontal = ("W" in ports or "E" in ports) and abs(y) < 4
    travel = x if horizontal else y
    if kind == "BreezeBlockWall" and horizontal and not cap:
        # Splay the vents through the wall so the far rim is visible at 37°.
        front_z = z - y + 2
        if 3 <= front_z < height-3 and abs(x%8-4) + abs(front_z-(height//2)) <= 3:
            return None
    tops = {"PrecastWall":"#cec9ba", "FieldstoneWall":"#d3b68c",
            "BrickGardenWall":"#b8a791", "BreezeBlockWall":"#dfcfad"}
    lips = {"PrecastWall":"#a5a398", "FieldstoneWall":"#b69a79",
            "BrickGardenWall":"#938779", "BreezeBlockWall":"#bdab8e"}
    if z == height:
        if (kind != "PrecastWall" and travel % 16 == 7) or (kind == "PrecastWall" and travel % 32 == 15):
            return lips[kind]
        return tops[kind]
    if cap:
        return lips[kind]
    if kind == "PrecastWall":
        if z <= 2:
            return "#797b76"
        return "#92958d" if travel % 32 == 14 else "#b2b2a8"
    if kind == "BreezeBlockWall":
        return "#b8a68d" if travel % 16 == 7 or z == 2 else "#d4c3a4"
    if kind == "BrickGardenWall":
        joint = (travel + 4*(z//4)) % 8
        return "#b19b81" if joint == 0 or z % 4 == 0 else ("#b87e63" if joint < 4 else "#aa735e")
    # Three uneven courses; the sloping joints stagger around the corner.
    seam = 6 + (travel % 16 in range(5,12)) - (travel % 16 in range(0,3))
    course = int(z > seam)
    u = (travel + 7*course + z//3) % 16
    if z == seam or u in (0,9):
        return "#93836c"
    if z == seam+1 or z == 2:
        return "#998670"
    return "#b5a38b" if u < 9 else "#a99982"


RAILS = {
    # Post outline, main face, sun-facing edge, rail face.
    "SteelPaling": ("#40534f","#677c73","#acb8a9","#81938a"),
    "CedarSlatRail": ("#694e43","#9b7157","#c89970","#b38362"),
    "PicketPanel": ("#847c69","#c4b99d","#e1d7bd","#d8cdb2"),
    "CrossBracePanel": ("#485b57","#657670","#a6b0a3","#86978c"),
    "QuayRopePanel": ("#6d6052","#9b876e","#cfb58e","#bdab88"),
    "TimberFence": ("#644d3b","#997854","#cfac7c","#9ca18a"),
    "PierRail": ("#625d52","#a28e72","#d5c3a3","#818b80"),
}


def rail_voxel(kind, ports, x, y, z, height):
    ink, post, light, beam = RAILS[kind]
    width = 3 if kind=="PierRail" and z in (0,1,height-2,height-1) else 2
    if abs(x) <= width and abs(y) <= 2:
        if kind=="PierRail" and z in (1,height-2):
            return light
        if z >= height-1:
            if kind == "PicketPanel" and z==height and abs(x)+abs(y)>1:
                return None
            return light if z == height else ink
        return ink if x==2 else light if x==-2 else post
    # In ground coordinates each branch begins at a post and ends half way
    # across the bay. A bay on the receding axis is foreshortened to 20 px.
    for side,along,across,pitch in (("E",x,y,32),("W",-x,y,32),("S",y,x,20),("N",-y,x,20)):
        if side not in ports or not 0 < along <= pitch or abs(across)>1:
            continue
        if across != 0 and kind in ("CedarSlatRail","CrossBracePanel","QuayRopePanel","PicketPanel"):
            continue
        t = along / pitch
        if kind == "QuayRopePanel":
            sag = round(3 * 4*t*(1-t))
            if z in (height-3-sag, height//2-1-sag):
                return light if across<=0 else beam
        elif kind == "PicketPanel":
            picket = (along + 2) % (8 if pitch==32 else 5)
            if picket < (4 if pitch==32 else 3) and 1 <= z <= height-2-(picket%3 != 1):
                return light if picket==0 else beam if picket==1 else post
            if z in (height//3, height*2//3):
                return post
        else:
            if kind == "SteelPaling" and along % (8 if pitch==32 else 5) == 0 and 2 <= z < height-2:
                return beam if across==0 else ink
            if kind == "CrossBracePanel" and abs(z-(2+(height-6)*(1-abs(2*t-1)))) < 1:
                return beam
            if kind == "CrossBracePanel" and abs(z-(2+(height-6)*abs(2*t-1))) < 1:
                return beam
            levels = (3,height//2,height-3) if kind=="CedarSlatRail" else (3,height-3)
            if z in levels:
                return light
            if z+1 in levels:
                return beam
    return None


def module(kind, ports, height):
    # Draw the extended surface before cutting a tile. The nearest contributing
    # ground slice owns each screen pixel, including at elbows and vertical joins.
    canopy = kind in PLANTS
    rail = kind in RAILS
    pixels = {}
    foot = set()
    clusters = leaf_clusters(kind,ports,height) if canopy else []
    for x in range(-23,18):
        for y in range(-30,31):
            top, tone = leaf_surface(clusters,x,y) if canopy else (height,0)
            for z in range(top+1):
                if canopy:
                    color = leaf_color(kind,x,y,z,top,tone)
                elif rail:
                    color = rail_voxel(kind,ports,x,y,z,height)
                else:
                    color = masonry(kind,ports,x,y,z,height)
                if color:
                    pixels[x,y-z] = (y,color)
                    if z == 0 or rail:
                        foot.add((x,y))
    art = Image.new("RGBA",(32,36))
    draw = ImageDraw.Draw(art)
    for (x,screen_y),(gy,color) in pixels.items():
        if not (-16 <= x < 16 and -10 <= gy < 10):
            continue
        if any((x+dx,screen_y+dy) not in pixels for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))):
            color = RAILS[kind][0] if rail else INK[kind]
        draw.point((x+16,screen_y+10+height),color)
    if kind == "HibiscusHedge":
        # The corolla and anther occupy six native pixels across.
        for cx,cy in [(16,10 if height == 15 else 8),(5,14)]:
            petals = [(-2,-1),(-1,-2),(0,-2),(1,-1),(2,-1),(2,0),(1,1),(0,2),(-1,1),(-2,1)]
            if all(art.getpixel((cx+dx,cy+dy))[3] for dx,dy in petals):
                draw.polygon([(cx+dx,cy+dy) for dx,dy in petals],fill="#c56d57")
                draw.line((cx-1,cy-1,cx,cy-1),fill="#e49a73")
                draw.point((cx,cy),"#ebc37c")
    shadow = Image.new("RGBA",(32,20))
    for x in range(-16,16):
        for y in range(-10,10):
            if (x-height//3,y-2) in foot and (x,y) not in foot:
                shadow.putpixel((x+16,y+10),(65,57,60,48))
    return art,shadow


def gate(kind):
    ink, post, light, beam = RAILS[kind]
    atlas = Image.new("RGBA",(110,55))
    for opened in (False,True):
        leaf = Image.new("RGBA",(55,55))
        d = ImageDraw.Draw(leaf)
        if opened:
            # The hinge stays at (3,51); the open leaf recedes 29px in plan.
            d.polygon([(4,36),(7,6),(9,6),(7,38),(7,49),(4,49)],fill=ink)
            d.line((6,35,8,7),fill=light)
            d.line((5,46,7,18),fill=beam)
        else:
            if kind=="SteelPaling":
                for x in range(11,49,8):
                    d.rectangle((x,38,x+1,48),fill=ink)
                    d.line((x,39,x,46),fill=beam)
            elif kind=="PicketPanel":
                for x in range(8,48,6):
                    d.polygon([(x-2,39),(x,36),(x+2,39),(x+2,50),(x-2,50)],fill=beam,outline=ink)
            elif kind=="CrossBracePanel":
                for a,b in ((38,48),(48,38)):
                    d.line((6,a,47,b),fill=beam,width=2)
            for y in ((38,43,48) if kind=="CedarSlatRail" else (38,47)):
                d.rectangle((5,y,49,y+2),fill=ink)
                d.line((6,y+1,48,y+1),fill=beam)
            d.line((45,41,50,41),fill=ink,width=2)
            d.point((46,41),fill=light)
        for x in (3,51):
            d.rectangle((x-2,34,x+2,52),fill=post,outline=ink)
            d.line((x-1,35,x+1,35),fill=light)
            if kind=="PierRail":
                d.rectangle((x-3,35,x+3,37),fill=light,outline=ink)
            if kind=="PicketPanel":
                d.polygon([(x-2,35),(x,32),(x+2,35)],fill=beam,outline=ink)
        atlas.paste(leaf,(55*int(opened),0))
    atlas.save(HERE/f"{kind}_gate.png")


if __name__ == "__main__":
    for kind in sorted(PLANTS | WALLS | RAILS.keys()):
        atlas, shade = Image.new("RGBA",(320,72)), Image.new("RGBA",(320,40))
        for row,height in enumerate((15,8)):
            for col,ports in enumerate(PORTS):
                art,shadow = module(kind,ports,height)
                atlas.paste(art,(col*32,row*36))
                shade.paste(shadow,(col*32,row*20))
        atlas.save(HERE/f"{kind}.png")
        shade.save(HERE/f"{kind}_shadow.png")
    for kind in ("SteelPaling","PicketPanel","CrossBracePanel","CedarSlatRail","PierRail"):
        gate(kind)
