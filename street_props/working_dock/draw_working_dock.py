"""Native pixels for the public fishing corner and the salt-worn working berth."""
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "parking"))
from draw_parking import HEADINGS, Model, STEEL, render, write_prop
from draw_beach import bevel_box, chain, tube
from draw_traffic import ink_silhouette, turn

ORANGE = ("#ad6148", "#da7954", "#eba075")
WOOD = ("#846754", "#aa8767", "#c2a07d")
WET = ("#665b4c", "#7d7057", "#92826a")
MINT = ("#6d9384", "#8cb0a0", "#b0c2a7")
SEA = ("#42766f", "#63978a", "#91b5a4")
LINE = ("#a08056", "#c49f70", "#e3c692")
STRAND = "#9b7855"
RUBBER = ("#494a48", "#5b5a54", "#6d6b60")
POT = ("#526b60", "#728f7d", "#94a792")
OCHRE = ("#ab8752", "#c19a5e", "#d2b479")
BOARD = ("#b9b7a4", "#d8d5bd", "#ece4ce")
INK = "#595950"
INKS = {"#854a36": ORANGE, "#64503e": WOOD + WET, "#71583f": LINE + (STRAND,),
        "#3d5c53": SEA + MINT + POT, "#3e403d": RUBBER, "#786141": OCHRE,
        "#5a6660": STEEL, "#736e5e": BOARD}


def bait_bucket():
    m = Model()
    m.cylinder((0, 0, .2), 6.6, 8.2, 12.2, "z", ORANGE, 24)
    m.part("#925b40")
    m.cylinder((0, 0, 11.9), 8.8, 8.9, 1.8, "z", ORANGE, 24)
    m.part("#80563e")
    m.cylinder((0, 0, 13.73), 7.3, 7.3, .1, "z", "#985d3c", 24)
    m.cylinder((0, .4, 13.86), 6.7, 6.7, .1, "z", "#a27c48", 24)
    m.box(-4, -1, 14, 2.4, .8, .1, "#c2a269")
    handle = [(-8.5, 0, 12.2), (-8.3, -.7, 17.5), (-6.4, -1.5, 21),
              (-3.2, -2.2, 23.1), (3.2, -2.2, 23.1), (6.4, -1.5, 21),
              (8.3, -.7, 17.5), (8.5, 0, 12.2)]
    m.part("#707568")
    chain(m, handle, .63, STEEL)
    tube(m, handle[3], handle[4], 1.25, BOARD)
    return m


def coil_path():
    # A single continuous spiral with a blunt loose end; the middle stays open.
    path = []
    count = 108
    for i in range(count + 1):
        t = i / count
        a = .53 + 2 * pi * 2.42 * (t - 1)
        r = 6.2 + 11.7 * t
        path.append((r * cos(a), .81 * r * sin(a), 2.2))
    x, y, _ = path[-1]
    path.extend([(x+1.2, y+3, 2.1), (x+3.3, y+4.4, 1.9), (x+7, y+4.3, 1.9)])
    return path


def hawser():
    m = Model()
    chain(m,coil_path(),1.95,LINE)
    return m


def coil_pixels(size,anchor,heading):
    # Each turn gets a continuous shaded underside. A few angled lay marks read
    # as twisted strands without breaking up the coils at map scale.
    im=Image.new("RGBA",size)
    d=ImageDraw.Draw(im)
    path=coil_path()
    def project(p):
        x,y,z=turn(p,heading)
        return round(anchor[0]+x),round(anchor[1]+.6*y-.8*z)
    points=[project(p) for p in path]
    for start,stop in ((0,45),(45,89),(89,len(path)-1)):
        arc=points[start:stop+1]
        d.line([(x,y+1) for x,y in arc],fill="#8f704f",width=4,joint="curve")
        d.line(arc,fill="#bb966b",width=3,joint="curve")
        d.line([(x,y-1) for x,y in arc],fill="#d5b488",width=1)
    for i in range(5,108,6):
        x,y=points[i]
        d.line((x,y,x+1,y-1),fill="#a4825c")
    ink_silhouette(im,"#71583f")
    return im


def rect_loop(m, w, d, z, r, material):
    corners = [(-w,-d,z),(w,-d,z),(w,d,z),(-w,d,z),(-w,-d,z)]
    chain(m, corners, r, material)


def crab_pot():
    m = Model()
    w, d, height = 16, 10.5, 15.4
    for z in (1, height):
        rect_loop(m, w, d, z, .95, POT)
        for x in (-w,w):
            for y in (-d,d):
                tube(m,(x,y,z),(x*.83,y,z),1.1,OCHRE)
    for x in (-w,w):
        for y in (-d,d):
            tube(m,(x,y,1),(x,y,height),.88,POT)
        for y in (0,):
            tube(m,(x,y,1),(x,y,height),.22,POT)
        tube(m,(x,-d,7.4),(x,d,7.4),.22,POT)
    # Broad wire openings on every face. Leave a break in the front mesh for the funnel.
    for x in (-8,0,8):
        tube(m,(x,-d,height),(x,d,height),.24,POT)
        tube(m,(x,-d,1),(x,-d,height),.20,POT)
    for y in (0,):
        tube(m,(-w,y,height),(w,y,height),.20,POT)
    tube(m,(-w,-d,7.4),(w,-d,7.4),.20,"#657c6e")
    for side in (-1,1):
        tube(m,(side*9,d,1),(side*9,d,height),.23,POT)
        tube(m,(side*7,d,7.4),(side*w,d,7.4),.23,POT)
    mouth = [(-7,d,3),(7,d,3),(7,d,13),(-7,d,13)]
    throat = [(-3,1,6),(3,1,6),(3,1,10),(-3,1,10)]
    chain(m, mouth+[mouth[0]], .74, "#566d5f")
    chain(m, throat+[throat[0]], .46, "#536557")
    for a,b in zip(mouth,throat):
        tube(m,a,b,.31,POT)
    # The hand loop falls beside the trap so another trap can sit flat on the lid.
    chain(m,[(15,-7,15.7),(18.8,-6,14.8),(20,-4,12.1),(18.7,-2,10.8),(16,-3,12.5)],.8,OCHRE)
    return m


def stacked_pots():
    m = crab_pot()
    upper = crab_pot()
    for points, mat in upper.faces:
        m.face([(x+1,y-.8,z+15.8) for x,y,z in points],mat)
    return m


def weathered_pile(wear=0):
    m = Model()
    bevel_box(m,0,0,0,11,10,32.5,1,WOOD)
    m.box(-5.52,-5.02,0,11.04,10.04,6.2,WET)
    tide = (5.4, 6.3, 5.9)[wear]
    m.box(-5.59,-5.09,tide-1,11.18,10.18,(1.8,2.7,1.25)[wear],
          ("#53594c","#605b49","#706749")[wear])
    # Uneven paint islands wrap all four faces. The top remains bare end grain.
    for i,heading in enumerate(HEADINGS):
        face = Model()
        w = 5.5 if i<2 else 5
        y = 5.07 if i<2 else 5.57
        edges = [(-w,27),(-w+1.5,27),(-w+1.5,23),(-1,24),(-1,26),
                 (1,26),(1,28.5),(3.2,28.5),(3.2,25.5),(w,26.2),(w,31.4),(-w,31.4)]
        face.face([(x,y,z+(i%2)*.55) for x,z in edges], MINT)
        for j in range((2,3,1)[wear]):
            x=-4+((i*3+j*4+wear)%7)
            face.face([(x,y+.1,tide),(x+1.5,y+.1,tide),(x+1.5,y+.1,tide+2.1),
                       (x,y+.1,tide+1.4)],"#66664e")
        face.face([(-3.4,y,21.7),(-2,y,21.7),(-2,y,23.8),(-3.4,y,24.1)], MINT)
        face.face([(.3,y,6),(.3,y,10.5),(1.1,y,12),(1.1,y,7.1)],"#927255")
        face.face([(-4.2,y,6),(-3.7,y,10.5),(-2.6,y,9.1),(-2.4,y,6)],WET)
        face.face([(2.4,y,25),(2.4,y,28.5),(3.1,y,28.5),(3.1,y,25.8)],WOOD)
        m.append(face,heading)
    m.part("#896d4b")
    for z in (15,17.2):
        rect_loop(m,5.7,5.2,z,.96,LINE)
    chain(m,[(3.9,5.3,17.6),(4.5,6.1,15.9),(5,5.9,13.7)],.9,LINE)
    m.part()
    m.box(-2.8,-2.1,32.51,5.5,.8,.1,"#af906f")
    m.box(1.7,-1.6,32.52,.8,2,.1,"#af906f")
    return m


def cooler():
    m = Model()
    for x in (-11,8):
        m.box(x,-5.5,0,3,11,2,RUBBER)
    bevel_box(m,0,0,1.4,28,17,13.8,1.5,SEA)
    m.part("#ada993")
    bevel_box(m,0,0,14.3,29.6,18.4,4.7,1.5,BOARD)
    m.detail()
    bevel_box(m,0,0,18.9,24.5,13.6,.7,.45,"#e1dbc4")
    rect_loop(m,10.8,5.1,19.67,.44,"#c9c2ab")
    m.part("#a09c86")
    for x in (-8,8):
        m.box(x-1.5,8.8,11.1,3,1.3,5,BOARD)
        m.box(x-.6,10.15,12.3,1.2,.25,1.2,"#7b7b67")
        m.box(x-2,-9,13.8,4,1,2.5,STEEL)
    for side in (-1,1):
        m.part()
        x = side*14.2
        chain(m,[(x,-3.6,12.5),(x+side,-3.6,9.2),(x+side,-2.5,8),
                 (x+side,2.5,8),(x+side,3.6,9.2),(x,3.6,12.5)],.88,RUBBER)
    return m


def cleaning_table():
    m = Model()
    for x in (-22,22):
        for y in (-8,8):
            m.box(x-1.6,y-1.6,.2,3.2,3.2,27,WOOD)
        m.box(x-1.15,-8,7,2.3,16,2.3,WOOD)
    m.box(-22,-9,7,44,2,2.7,WOOD)
    m.part("#725b46")
    m.box(-25,-10,24,50,2.4,3.8,WOOD)
    m.box(-25,7.6,24,50,2.4,3.8,WOOD)
    # Make a true recessed basin: rim strips around the hole and four sloped sides.
    m.part("#a09b87")
    bevel_box(m,-10.3,0,27.3,31.4,23,2.5,.9,BOARD)
    for x,y,w,d in [(5.4,-11.5,20.6,3.4),(5.4,8.1,20.6,3.4),
                    (5.4,-8.2,2.1,16.4),(23.9,-8.2,2.1,16.4)]:
        m.box(x,y,27.3,w,d,2.5,BOARD)
    m.part("#6f7b72")
    top = [(7.5,-8.1,29.75),(23.9,-8.1,29.75),(23.9,8.1,29.75),(7.5,8.1,29.75)]
    bottom = [(9.4,-5.6,26.8),(21.9,-5.6,26.8),(21.9,5.6,26.8),(9.4,5.6,26.8)]
    for i in range(4):
        j=(i+1)%4
        m.face([top[i],top[j],bottom[j],bottom[i]],STEEL)
    m.face(bottom,"#9da69d")
    m.part("#65706c")
    m.cylinder((16.8,1,26.85),1.4,1.4,.2,"z","#737e75",8)
    m.detail()
    for x in range(-22,0,3):
        m.box(x,7.9,29.84,.65,1.9 if x%2 else 1.1,.08,"#a5a18c")
    for x in (1,3):
        m.box(x,-4,29.84,.55,10,.08,"#cac7b3")
    # Drain and trap visibly run beneath the sink into the rear of the stand.
    m.part("#657368")
    chain(m,[(16,1,26.7),(16,1,20.3),(17,1,18.5),(19,1,18.5),
             (20,1,20.3),(20,-7,20.3)],1.15,STEEL)
    m.cylinder((18,-9.7,29.8),1.9,1.7,1.2,"z",STEEL)
    chain(m,[(18,-9.7,30),(18,-9.7,38),(18,-8.6,40),(18,-5,41),
             (18,-2.5,39.5),(18,-2.5,36.7)],1.1,STEEL)
    tube(m,(21.5,-9.5,30),(21.5,-9.5,32.5),.85,STEEL)
    tube(m,(21.5,-9.5,32.4),(24,-9.5,32.4),.75,STEEL)
    return m


def tire_fender(rise=0):
    m = Model()
    # A profiled tire casing instead of a filled disc. Local +Y faces the boat.
    section = [(5.2,-2.6),(6.3,-3.3),(9.1,-3.3),(10.3,-2.2),
               (10.7,-1.4),(10.7,1.6),(10.1,2.5),(9,3.2),(6.5,3.2),
               (5.2,2.3),(5.1,1),(5.1,-1.5)]
    n = 32
    for i in range(n):
        for j,(r,y) in enumerate(section):
            rn,yn = section[(j+1)%len(section)]
            pts=[]
            for step,radius,depth in [(i,r,y),(i+1,r,y),(i+1,rn,yn),(i,rn,yn)]:
                a=2*pi*step/n
                pts.append((radius*cos(a),depth,11.1+rise+radius*sin(a)))
            color = "#4d4e49" if j in (4,5) and i%4==1 else RUBBER
            m.face(pts,color)
    for s in (-1,1):
        m.box(s*7-.9,-3,24.1,1.8,1.8,2.1,STEEL)
        chain(m,[(s*7,-2.5,25.5),(s*6,-1.6,21.4+rise*.35),(s*5.3,2.8,18.6+rise),
                 (s*4.2,3.2,16.1+rise),(s*3.5,1.4,15.7+rise),(s*3.5,-2,16.3+rise)],.86,LINE)
    return m


def landing():
    # Native ground plane; land at the left threshold, water under the wider head.
    im = Image.new("RGBA",(353,95))
    d = ImageDraw.Draw(im)
    # Shadows are on the water under the fascia and pile ends only.
    d.polygon([(98,75),(347,75),(351,82),(348,87),(102,87)],fill=(68,79,73,64))
    for x in (88,113,208,320,342):
        edge = 47 if x<99 else 74
        d.rectangle((x,edge+3,x+5,edge+12),fill="#716556",outline="#5b594f")
        d.line((x+1,edge+4,x+1,edge+11),fill="#9c8971")
        d.rectangle((x+1,edge+9,x+4,edge+10),fill="#54594b")
    def boards(left,top,right,bottom,width):
        colors=["#b29f85","#b9a78e","#b7a58c","#b0a08b","#bdad94","#b7a48a","#b5a48e"]
        d.rectangle((left,top,right,bottom),fill=colors[0],outline="#776c5c")
        for row,y in enumerate(range(top+1,bottom,width)):
            last=min(y+width-1,bottom-1)
            d.rectangle((left+1,y,right-1,last),fill=colors[row%len(colors)])
            d.line((left+1,y,right-1,y),fill="#998b76")
            x=left+39+(row*31)%62
            while x<right-4:
                d.line((x,y+1,x,last),fill="#948672")
                d.point((x-3,y+2),fill="#8e816e")
                d.point((x+3,y+2),fill="#8e816e")
                x+=83+(row%3)*9
            if row%3==1:
                x=left+13+row*3
                d.line((x,y+3,min(right-2,x+12),y+3),fill="#ab9981")
        d.rectangle((left,bottom,right,bottom+7),fill="#8f7f6b",outline="#716959")
        d.line((left+1,bottom+1,right-1,bottom+1),fill="#baa78a")
        for x in range(left+10,right-4,36):
            d.point((x,bottom+4),fill="#6c6356")
    boards(0,23,102,47,6)
    boards(98,9,347,74,7)
    # Paired rub planks and plated repair joints mark the working face.
    d.rectangle((99,78,347,83),fill="#827460",outline="#6b6354")
    for x in (103,183,266,341):
        d.line((x,79,x,82),fill="#b0a18b")
        d.point((x,80),fill="#68665a")
    im.save(ROOT/"landing.png")


def footprint(w,d):
    return [(-w,-d),(w,-d),(w,d),(-w,d)]


def bake():
    from parked_vehicles import trailer_winch
    props = [
        ("bait","BaitBucket",bait_bucket,(28,38),(14,27),footprint(6,5.8)),
        ("coil","CoiledHawser",hawser,(58,42),(29,22),footprint(15,10)),
        ("pot","CrabPot",crab_pot,(54,54),(27,33),footprint(16,10.5)),
        ("pots","StackedCrabPots",stacked_pots,(54,70),(27,48),footprint(16,10.5)),
        ("cooler","PortableCooler",cooler,(46,48),(23,31),footprint(13,7.6)),
        ("table","FishCleaningTable",cleaning_table,(70,82),(35,57),footprint(23,9)),
        ("tire","TireFender",tire_fender,(32,41),(16,29),footprint(9,3.2)),
        ("pile","WeatheredPile",weathered_pile,(26,47),(13,35),footprint(5.5,5)),
        ("winch","TrailerWinch",trailer_winch,(34,44),(17,30),footprint(4,5))]
    for key,name,build,size,anchor,foot in props:
        poses = (0, .9, 1.6, .9, 0, -.9, -1.6, -.9) if key=="tire" else (0,)
        if key=="pile":
            poses = (0,1,2)  # Three salt / algae wear profiles at the same tidal datum.
        art = Image.new("RGBA",(size[0]*4,size[1]*len(poses)))
        shadows = Image.new("RGBA",art.size)
        for row,pose in enumerate(poses):
            model = build(pose) if key in ("tire","pile") else build()
            for i,head in enumerate(HEADINGS):
                frame,shade,_ = render(model,head,size,anchor,ink=INK,materials=INKS)
                if key=="coil":
                    frame=coil_pixels(size,anchor,head)
                art.paste(frame,(size[0]*i,row*size[1]))
                shadows.paste(shade,(size[0]*i,row*size[1]))
        art.save(ROOT/(key+".png"))
        shadows.save(ROOT/(key+"_shadow.png"))
        write_prop(key,name,anchor,foot,ROOT,animation_rows=len(poses) if key=="tire" else 1)
        if key=="pile":
            scene=ROOT/(name+".tscn")
            scene.write_text(scene.read_text().replace("beach/ground_footprint.gd","working_dock/tide_mark.gd")
                             .replace("hframes = 4","hframes = 4\nvframes = 3"))
    landing()


if __name__ == "__main__":
    bake()
