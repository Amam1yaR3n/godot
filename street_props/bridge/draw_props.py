"""Build the bridge furniture on a native pixel grid. Local +Y is the sign face."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "beach"))
from draw_beach import Model, HEADINGS, STEEL, BRASS, BLEACHED, CORD, chain, tube, render
from draw_traffic import FONT, plate, panel

INK = "#565e57"
CREAM = "#f2dfb7"
TEAL = "#477969"
GRAY = "#a7ada1"
CORK = ("#966f4f","#b78e5d","#cda676")
WHITE = ("#b3aa93","#dfd1b4","#f2e6cb")
CONCRETE = ("#958e82","#b9b0a0","#d6cbbb")
INKS = {"#58625d":STEEL, "#76644f":BLEACHED+CORK+CORD, "#75684e":BRASS,
        "#766c5a":WHITE+CONCRETE, "#3c6657":(TEAL,), "#7c6544":("#e4b55f",)}
GLYPHS = dict(FONT, **{
    "I":("111","010","010","010","111"), "D":("110","101","101","101","110"), "E":("111","100","110","100","111"),
    "K":("101","110","100","110","101"), "W":("10001","10001","10101","11011","10001"),
    "C":("111","100","100","100","111"),"2":("111","001","111","100","111"),
    "5":("111","100","111","001","111")})


def rail_section(m, left, right):
    # Folded W profile including the short return at the top and bottom.
    profile=[(-2,8),(0,8),(2,10),(2,11),(0,13),(2,15),(2,16),(0,18),(-2,18)]
    belt=["#919d94","#aeb8a9","#d4d7c4","#83938a","#687b72","#b9c4b4","#d5d8c7","#b6c0b1"]
    for (y,z),(yy,zz),col in zip(profile,profile[1:],belt):
        m.face([(left,y,z),(right,y,z),(right,yy,zz),(left,yy,zz)],col)
    for x in (left,right):
        m.face([(x,y,z) for y,z in profile],STEEL)
    m.face([(left,-2,8),(right,-2,8),(right,-2,18),(left,-2,18)],"#8f9e94")


def rail_post(m,x):
    m.box(x-3.2,-4.5,0,6.4,8,1.8,STEEL)
    m.box(x-1.7,-3,1.8,3.4,3.5,15,STEEL)


def rail():
    m=Model()
    for x in (-24,24):
        rail_post(m,x)
    rail_section(m,-40,40)
    for x in (-24,24):
        for z in (11,16):
            m.cylinder((x,2.1,z),1.1,1.1,.7,"y",STEEL,8)
    return m


def terminal():
    m=Model()
    rail_post(m,-7)
    rail_section(m,-8,0)
    # Rounded wraparound nose closes the exposed beam. Right end butts to the rail.
    perimeter=[(0,-2,8),(0,2,8),(-7,3.4,8),(-12,3.4,8),(-16,1,8),
               (-17,-2,8),(-15,-4.5,8),(-11,-5.2,8),(-8,-3,8)]
    m.solid(perimeter,[(x,y,18.6) for x,y,z in perimeter],STEEL)
    for z in (10,16):
        m.cylinder((-8,3.5,z),1,1,.5,"y",BRASS,8)
    return m


def rounded(w,z0,z1,b):
    return [(-w+b,z0),(w-b,z0),(w,z0+b),(w,z1-b),(w-b,z1),
            (-w+b,z1),(-w,z1-b),(-w,z0+b)]


def signpost(m,h):
    m.box(-1.5,-2,0,3,3,h,STEEL)
    for z in range(4,int(h),6):
        panel(m,[(-.6,z),(.6,z),(.6,z+1.1),(-.6,z+1.1)],1.1,"#6b796e")


def brackets(m,z,width):
    for offset in (-8,8):
        m.box(-width/2,-3.5,z+offset,width,2,2.4,STEEL)


def reflector():
    m=Model()
    signpost(m,38)
    plate(m,rounded(6.5,15,42,1.8),1,2,"#e4b55f",GRAY)
    brackets(m,28,8)
    return m


def speed():
    m=Model()
    signpost(m,65)
    plate(m,rounded(15,28,69,2),1,2,"#61665a",GRAY)
    panel(m,rounded(13.6,29.5,67.5,1.5),3.2,"#f1ebd7")
    brackets(m,48,16)
    return m


def welcome():
    m=Model()
    for x in (-36,36):
        m.cylinder((x,0,0),3.7,3.7,54,"z",BLEACHED,12)
        m.cylinder((x,0,50),4.4,4.4,2.4,"z",CORD)
        m.cylinder((x,0,53),3.8,3.2,1.2,"z",BLEACHED)
    for z in (25,42):
        m.box(-37,-5,z,74,3,3.7,BLEACHED)
    def crest(w,base,shoulder,crown):
        return [(-w+2,base),(w-2,base),(w,base+2),(w,shoulder-2),(w-2,shoulder),
                (20,shoulder),(16,shoulder+2),(12,crown-2),(7,crown),(-7,crown),
                (-12,crown-2),(-16,shoulder+2),(-20,shoulder),(-w+2,shoulder),(-w,shoulder-2),(-w,base+2)]
    shape=crest(43,18,47,55)
    plate(m,shape,2,3,CREAM,"#839a82")
    panel(m,crest(41,20,45,52),5.25,TEAL)
    return m


def rod_bucket():
    m=Model()
    m.cylinder((0,0,.2),7.6,10.2,16,"z",WHITE,24)
    m.cylinder((0,0,7),8.9,9.35,3.5,"z",("#58837a","#80a092","#a1b5a1"),24)
    m.cylinder((0,0,16),10.6,10.5,2,"z",WHITE,24)
    m.cylinder((0,0,18.1),8.8,8.8,.2,"z","#605849",24)
    chain(m,[(-9.7,1,14),(-9,5,8),(-5,8.5,5),(2,9,4.5),(7.5,7,6),(9.7,1,14)],.58,STEEL)
    for foot,grip,tip in [((-3,2,18),(-5,2,28),(-15,4,62)),((3,-2,18),(5,-3,27),(13,-7,51))]:
        tube(m,foot,grip,1.25,CORK)
        tube(m,grip,tip,.8,"#4f5a53",end_radius=.36)
        x,y,z=grip
        m.cylinder((x+.5,y,z-1),2,1.7,2.4,"x",STEEL)
        for t in (.29,.62,.92):
            px,py,pz=[a+(b-a)*t for a,b in zip(grip,tip)]
            tube(m,(px,py,pz),(px+1.15,py,pz+.65),.42,STEEL)
    return m


def closed_block():
    m=Model()
    for x in (-14,8):
        m.box(x,-4,0,6,8,1.8,CONCRETE)
    def ring(z,w,d):
        return [(-w,-d,z),(w,-d,z),(w,d,z),(-w,d,z)]
    rings=[ring(1.8,16.8,4.8),ring(4.5,16.8,4.8),ring(8,16.3,2.9),ring(16,16.1,2.3)]
    for low,high in zip(rings,rings[1:]):
        m.solid(low,high,CONCRETE)
    for side in (-1,1):
        y=side*3.05
        panel(m,[(-15.3,9),(15.3,9),(15.3,15.3),(-15.3,15.3)],y,"#efe2c4")
        for x in (-15,-5,5):
            panel(m,[(x,9.2),(x+4.3,9.2),(x+9.8,15),(x+5.5,15)],y+side*.1,"#bd7253")
    return m


def glyphs(draw,word,center,top,scale,color):
    widths=[len(GLYPHS[c][0]) for c in word]
    x=center-((sum(widths)+len(widths)-1)*scale)//2
    for ch,width in zip(word,widths):
        for row,bits in enumerate(GLYPHS[ch]):
            for col,bit in enumerate(bits):
                if bit=="1":
                    a,b=x+col*scale,top+row*scale
                    draw.rectangle((a,b,a+scale-1,b+scale-1),fill=color)
        x+=(width+1)*scale


def paint_face(image,name,anchor):
    # Native decals are inked only on the near plane, after the panel silhouette.
    ox,oy=anchor
    d=ImageDraw.Draw(image)
    if name=="welcome":
        glyphs(d,"WELCOME TO",ox+9,oy-31,1,CREAM)
        glyphs(d,"IBIS KEY",ox+9,oy-24,2,"#fff0cb")
        x,y=ox-31,oy-23
        d.pieslice((x-6,y-6,x+6,y+6),180,360,fill="#d99176")
        for dx,dy,n in [(-8,1,14),(-5,3,7),(0,5,7)]:
            d.line((x+dx,y+dy,x+dx+n,y+dy),fill="#b9ceb1")
    elif name=="speed":
        glyphs(d,"SPEED",ox,oy-50,1,"#494d46")
        glyphs(d,"LIMIT",ox,oy-43,1,"#494d46")
        glyphs(d,"25",ox,oy-35,2,"#353d37")
    elif name.startswith("marker"):
        for y in range(oy-30,oy-11):
            for x in range(ox-5,ox+6):
                slope=x-ox if name=="marker" else ox-x
                if (y-oy+slope)%10<5:
                    d.point((x,y),fill="#454941")


# Scene name, model builder, canvas, anchor and ground footprint (local XY).
SPECS={
    "rail":("BridgeGuardrail",rail,(94,88),(47,49),(-40,-3.5,40,3)),
    "terminal":("RailTerminal",terminal,(50,51),(24,31),(-17,-4,0,3)),
    "marker":("HazardMarker",reflector,(34,50),(17,39),(-2,-2,2,2)),
    "marker_reverse":("OppositeHazardMarker",reflector,(34,50),(17,39),(-2,-2,2,2)),
    "welcome":("IslandWelcome",welcome,(106,112),(52,76),(-38,-3.5,38,3.5)),
    "speed":("SpeedLimit",speed,(48,90),(23,68),(-2,-2,2,2)),
    "bucket":("FishingRodBucket",rod_bucket,(48,82),(23,67),(-8,-7,8,7)),
    "block":("ClosureBlock",closed_block,(46,50),(22,28),(-16.8,-4.8,16.8,4.8)),
}


def draw_all():
    for key,(_,build,size,anchor,_) in SPECS.items():
        model=build()
        sheets=[Image.new("RGBA",(size[0]*4,size[1])) for _ in range(2)]
        for i,heading in enumerate(HEADINGS):
            fg,shadow,_=render(model,heading,size,anchor,ink=INK,materials=INKS)
            if i==0:
                paint_face(fg,key,anchor)
            for atlas,frame in zip(sheets,(fg,shadow)):
                atlas.paste(frame,(size[0]*i,0))
        for atlas,suffix in zip(sheets,("","_shadow")):
            atlas.save(ROOT/(key+suffix+".png"))


if __name__=="__main__":
    draw_all()
