"""Draw the berth at map resolution, then pack the four fixed-camera views."""
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "beach"))
from draw_beach import Model, HEADINGS, render, turn, tube, chain, STEEL, WOOD, END_GRAIN

HULL = ("#a6aba1", "#d9d8c9", "#f3edda")
RIM = ("#bbb7a6", "#e4ddc9", "#fff2d8")
TEAL = ("#51766e", "#75a397", "#a2b9a1")
FLOOR = "#c4bdab"
SEAT = ("#ae9e88", "#d4c6ab", "#eadbc0")
MOTOR = ("#42494c", "#626968", "#878b81")
GLASS = ("#ba854f", "#d1a160", "#ebbf79")
LINE = ("#957859", "#ba9e76", "#d4b995")
RUBBER = ("#879a95", "#c8d0bf", "#eee8cf")
RED = ("#9b534a", "#ca6f5c", "#e68b70")
GREEN = ("#4f7863", "#719876", "#92b398")
METAL = ("#687977", "#a5b4ab", "#dce0ce")
WET = ("#488381", "#72a7a0", "#97bcb0")
INKS = {"#5d625b": HULL + RIM + SEAT, "#42675d": TEAL + GREEN,
        "#485958": METAL + RUBBER + STEEL, "#815044": RED,
        "#705744": WOOD + END_GRAIN + LINE, "#41494a": MOTOR,
        "#8a694b": GLASS, "#365d60": WET}


def oval(m, x, y, z, w, d, h, material, bevel=2):
    b = min(bevel, w / 3, d / 3)
    def ring(alt):
        return [(x+a,y+k,alt) for a,k in
                [(-w/2+b,-d/2),(w/2-b,-d/2),(w/2,-d/2+b),(w/2,d/2-b),
                 (w/2-b,d/2),(-w/2+b,d/2),(-w/2,d/2-b),(-w/2,-d/2+b)]]
    m.solid(ring(z), ring(z+h), material)


def cleat(m, x, y, z):
    m.box(x-1,y-1.6,z,2,3.2,1.6,METAL)
    tube(m,(x,y-3,z+1.6),(x,y+3,z+1.6),.85,METAL)


def boat():
    m = Model()
    # Stations from the broad transom to the peaked, slightly raised stem.
    stations = [(-43,17,14),(-38,19,14),(-16,20,14),(8,19,14),
                (22,16,15),(34,11,16),(44,5,17),(50,.8,18)]
    def shell(width, height):
        pairs=[(v*w,y,z*height) for y,w,z in stations for v in (-width,width)]
        return pairs[::2]+pairs[1::2][::-1]
    rings = [shell(.7,0),shell(.88,.31),shell(.93,.44),shell(.99,.77),shell(1,1)]
    for lo,hi,mat in zip(rings,rings[1:], [HULL,TEAL,HULL,RIM]):
        for i,a in enumerate(lo):
            j=(i+1)%len(lo)
            m.face([a,lo[j],hi[j],hi[i]],mat)
    m.face(rings[0],HULL)
    # Inset gunwale lip and deep, open cockpit.
    inner=[(x*.84,y*.89,z-.5) for x,y,z in rings[-1]]
    well=[(x*.91,y*.9,8) for x,y,_ in inner]
    for i,a in enumerate(rings[-1]):
        j=(i+1)%len(inner)
        m.face([a,rings[-1][j],inner[j],inner[i]],RIM[2])
        m.face([inner[i],inner[j],well[j],well[i]],"#a9ac9c")
    m.part("#888b79")
    m.face(well,FLOOR)
    for x in (-13,13):
        m.box(x-.45,-28,8.2,.9,47,.3,"#b3aa95")
    # Bow locker with inset hatch and dark latch.
    m.part("#8d8c79")
    bow=[(-13,19,13.2),(13,19,13.2),(10,32,15),(0,44,16.3),(-10,32,15)]
    m.face(bow,RIM[1])
    m.part("#807f6e")
    m.face([(-7,23,14.1),(7,23,14.1),(6,31,15),(0,36,15.6),(-6,31,15)],"#9f9e90")
    m.face([(-6,24,14.5),(6,24,14.5),(5,30,15.3),(0,35,15.6),(-5,30,15.3)],RIM[2])
    m.box(-1.4,24,14.8,2.8,1,.7,MOTOR)
    for y,w in [(-29,28),(-10,17)]:
        m.part("#8d816b")
        oval(m,0,y,8,w-2,7,4.5,SEAT)
        m.part("#918672")
        oval(m,0,y,12.5,w,8,2.5,RIM)
        for x in (-w*.27,w*.27):
            m.box(x-1.1,y-3.8,15.05,2.2,7.6,.15,TEAL)
    m.part("#858573")
    oval(m,0,4,8,16,13,10,RIM)
    # Low amber screen is sloped back toward the wheel and seat.
    m.part("#887047")
    screen=[(-8,8,18),(8,8,18),(7,5,25),(-7,5,25)]
    m.face(screen,GLASS[1])
    for a,b in zip(screen,screen[1:]+screen[:1]):
        tube(m,a,b,.62,METAL)
    tube(m,(-6,5.6,23.8),(-1,5.6,23.8),.65,GLASS[2])
    m.cylinder((0,-3.2,16.1),2.8,2.8,1,"y",MOTOR)
    m.cylinder((0,-3.4,16.1),1,1,.3,"y",METAL)
    m.part()
    for x,y in [(16,-37),(6.7,40),(-18,-15)]:
        cleat(m,x,y,14.6 if y<0 else 16)
    return m


def outboard():
    m=Model()
    # Bracket, leg and faceted graphite cowling are all behind the transom.
    for x in (-3.5,3.5):
        m.box(x-1,-47,6,2,6,7,MOTOR)
    oval(m,0,-50,0,6,8,13,MOTOR)
    oval(m,0,-50,12,12,13,3,MOTOR)
    m.part("#494f4f")
    oval(m,0,-50,15,14,15,8,MOTOR,3)
    oval(m,0,-50,23,11,12,1.4,("#747c77","#89918a","#a4a69a"))
    m.box(-4.5,-57.6,17,9,.25,1.1,TEAL)
    for side in (-1,1):
        m.box(side*7-.15,-54,19.3,.3,7,1.1,"#afbaa9")
    return m


def fenders(phase=0):
    m=Model()
    # Two hanging fenders on the dock side. Shoulder, neck and lanyard meet.
    for i,y in enumerate((-22,16)):
        rise=1.6*sin(phase+i*2.3)
        chain(m,[(17.7,y,15),(19.4,y,15.4),(21.9,y,12.6+rise*.55)],.7,LINE)
        tube(m,(21.9,y,12.6+rise*.55),(22.3,y,11+rise),1.3,TEAL)
        tube(m,(22.3,y,11+rise),(23,y,9+rise),1.5,RUBBER,2.7)
        tube(m,(23,y,9+rise),(24,y,3.4+rise),2.7,RUBBER,2.5)
        tube(m,(24,y,3.4+rise),(24.3,y,2+rise),2.5,RUBBER,.9)
    return m


def pier():
    m=Model()
    m.box(-22,-116,3,44,169,6,WOOD)
    for i in range(22):
        y=-116+i*7.7
        end=min(53,y+7.7)
        m.box(-22,y,9,44,end-y,1.2,["#c4a27f","#d0ac86","#c9a783","#d5b38e"][i%4])
        if i:
            m.face([(-22,y,10.25),(22,y,10.25),(22,y+.6,10.25),(-22,y+.6,10.25)],"#ab8b6e")
        for x in (-18,18):
            m.box(x,y+2,10.21,.8,.8,.1,"#99836e")
        if i%4==1:
            m.box(-10+(i%3)*4,y+4,10.21,6+i%5,.55,.1,"#b49270")
    for x in (-17,17):
        for y in (-111,48):
            m.cylinder((x,y,-1),3.7,3.5,5,"z",WOOD)
            m.cylinder((x,y,-.5),3.76,3.7,1.7,"z","#585d4d")
    return m


def swim_ladder():
    m=Model()
    # Both mount flanges share the end plank. Treads run across its short edge.
    for x in (-9,9):
        m.cylinder((x,43.5,10.25),2.4,2.2,.9,"z",METAL)
        path=[(x,43.5,11),(x,43.5,17)]
        path.extend((x,51-7.5*cos(i*pi/12),18+7.5*sin(i*pi/12)) for i in range(13))
        path.append((x,58.5,0))
        chain(m,path,1.25,METAL)
        tube(m,(x,58.5,0),(x,58.5,-6),1.2,WET)
    for z in (12.3,6.3,.3,-5):
        oval(m,0,58.5,z,18.2,2.8,1.6,WET if z<0 else METAL,.8)
    return m


def piling(wet_height=5.5):
    m=Model()
    m.cylinder((0,0,-1),4.8,4.5,23,"z",WOOD)
    m.cylinder((0,0,-1.05),4.89,4.78,wet_height+1,"z",("#615b49","#756b53","#8e8166"))
    m.cylinder((0,0,wet_height-.65),4.85,4.81,1.65,"z","#535849")
    m.cylinder((0,0,22),4.5,4.15,1,"z",END_GRAIN)
    m.cylinder((-.3,.3,23.05),2.6,2.6,.1,"z","#b49872")
    m.part("#8e7455")
    for z in (14.8,16.8):
        m.cylinder((0,0,z),4.95,4.95,1.2,"z",LINE)
    return m


def mooring(dx,dy,end_z):
    m=Model()
    # Start at the exposed side of the coil, finish at the boat's cleat.
    pts=[(dx*i/10,dy*i/10,16.2+(end_z-16.2)*i/10-4.2*sin(pi*i/10)) for i in range(11)]
    chain(m,pts,1.05,LINE)
    return m


def lifering():
    m=Model()
    for x in (-10.5,10.5):
        m.box(x-1.4,-1.6,10,2.8,3.2,25,WOOD)
    m.box(-12,-1,31,24,2.3,2.6,END_GRAIN)
    m.part("#8a5c4c")
    center=23.5
    # Build a true torus so the hole remains open edge-on and from behind.
    for i in range(32):
        mat=RIM if i%8 in (2,3) else RED
        for j in range(8):
            face=[]
            for u,v in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]:
                a,b=2*pi*u/32,2*pi*v/8
                r=8.8+2.7*cos(b)
                face.append((r*cos(a),2.6+2.7*sin(b),center+r*sin(a)))
            m.face(face,mat)
    return m


def buoy(red):
    m=Model()
    mat=RED if red else GREEN
    for z,r,s,h,material in [(0,7.7,8.9,2,mat),(2,8.9,9.2,3.2,RIM),
                             (5.2,9.2,7,5,mat),(10.2,7,2.8,2.4,mat),
                             (12.6,2,1.8,7.2,METAL)]:
        m.cylinder((0,0,z),r,s,h,"z",material)
    m.part("#88544d" if red else "#4e7560")
    m.cylinder((0,0,19),5.6,.65 if red else 5.6,7,"z",mat)
    return m


def gangway():
    m=Model()
    m.box(-87,-15,3,174,30,6,WOOD)
    for i in range(23):
        x=-87+i*7.6
        m.box(x,-15,9,min(7.6,87-x),30,1.2,["#c9a783","#d1af8a","#c6a482"][i%3])
        if i:
            m.box(x,-15,10.2,.5,30,.1,"#ad9071")
        for y in (-12,12):
            m.box(x+2,y,10.21,.7,.7,.12,"#9d8166")
    for x in (-60,10,78):
        for y in (-12,12):
            m.cylinder((x,y,-1),2.9,2.9,4,"z",WOOD)
            m.cylinder((x,y,-.7),2.98,2.98,1.4,"z","#66614e")
    return m


# Positions in unprojected ground pixels. All attachments rotate with the berth.
def parts():
    return [
        ("Deck",0,0,pier()), ("Ladder",0,52,swim_ladder()),
        ("Skiff",-53,0,boat()), ("SternPile",-19,-48,piling(4.6)),
        ("MidPile",-19,-2,piling()), ("BowPile",-19,31,piling(6.7)),
        ("SternLine",-22.8,-48,mooring(-14.2,11,16)),
        ("BowLine",-22.8,31,mooring(-23.5,9,17)),
        ("LifeRing",10,-112,lifering()), ("RedNun",-58,102,buoy(True)),
        ("GreenCan",39,102,buoy(False))]


def place(m,x,y):
    moved=Model()
    moved.append(m,(1,0),(x,y,0))
    return moved


def bake_phase(phase):
    size=(286,232)
    ox,oy=143,123
    visible_parts=parts()
    items=visible_parts + [("Fenders",-53,0,fenders(phase)), ("Outboard",-53,0,outboard())]
    world=[]
    ids=Model()
    for i,(name,x,y,model) in enumerate(items):
        # The ladder's mounting coordinates are defined against the deck directly.
        moved=place(model,0,0) if name=="Ladder" else place(model,x,y)
        world.append(moved)
        ids.faces.extend((vertices, f"#{i+1:02x}0000") for vertices,_ in moved.faces)
    frames={name:[] for name,_,_,_ in visible_parts}
    frames["WaterShadow"]=[]
    for heading in HEADINGS:
        index,shadow,_=render(ids,heading,size,(ox,oy))
        frames["WaterShadow"].append((shadow,ox,oy))
        boat_layers = Image.new("RGBA",size)
        for i,(name,x,y,_) in enumerate(items):
            if phase and name not in ("Skiff","Outboard","Fenders"):
                continue
            art,_,_=render(world[i],heading,size,(ox,oy),ink="#6c5d4e",materials=INKS)
            # Keep only the nearest surface. A distant rung cannot paint over
            # the end board, even when their projected pixels coincide.
            visible=index.getchannel("R").point(lambda value:255 if value==i+1 else 0)
            art.putalpha(ImageChops.darker(art.getchannel("A"),visible))
            px,py,_=turn((x,y,0),heading)
            if name in ("Skiff", "Fenders", "Outboard"):
                boat_layers.alpha_composite(art)
                if name=="Outboard":
                    frames["Skiff"].append((boat_layers,ox+round(px),oy+round(.6*py)))
            else:
                frames[name].append((art,ox+round(px),oy+round(.6*py)))
    return frames


def bake():
    frames=bake_phase(0)
    extra_boat=[bake_phase(i*pi/4)["Skiff"] for i in range(1,8)]
    for name,views in frames.items():
        rows=[views]+(extra_boat if name=="Skiff" else [])
        extents=[]
        for im,x,y in (view for row in rows for view in row):
            l,t,r,b=im.getbbox()
            extents.append((max(x-l,r-x),max(y-t,b-y)))
        rx=max(v[0] for v in extents)+1
        ry=max(v[1] for v in extents)+1
        sheet=Image.new("RGBA",(8*rx,2*ry*len(rows)))
        for row,angles in enumerate(rows):
            for i,(im,x,y) in enumerate(angles):
                sheet.paste(im.crop((x-rx,y-ry,x+rx,y+ry)),(i*2*rx,row*2*ry))
        sheet.save(HERE/(name+".png"))
    bridge,_,_=render(gangway(),HEADINGS[0],(184,50),(92,25),ink="#80674f",materials=INKS)
    bridge.save(HERE/"ShoreGangway.png")


if __name__=="__main__":
    bake()
