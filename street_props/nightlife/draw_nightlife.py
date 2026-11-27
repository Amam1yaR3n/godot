"""Native artwork for the IBIS commercial strip. Local +Y faces the viewer."""
from math import cos, sin, pi
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageColor, ImageFilter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "bridge"))
from draw_props import glyphs, GLYPHS
from draw_beach import Model, HEADINGS, STEEL, BRASS, WOOD, CANVAS, CORAL, chain, tube, bevel_box, render
from draw_traffic import turn, plate, panel, ink_silhouette

TEAL = ("#365e58", "#507d71", "#81aa96")
RED = ("#98564e", "#c57764", "#df9681")
CANE = ("#a37751", "#c49a68", "#ddba86")
IVORY = ("#b5a58e", "#dfcfac", "#f1e2bf")
STONE = ("#938879", "#b8ac99", "#d7cab0")
IRON = ("#4a544e", "#67726a", "#8d9988")
BACK = "#3d5149"
PINK_TUBE = "#d79885"
MINT_TUBE = "#accab1"
BULB = "#f4d593"
GLASS_RED = "#ca8374"
LAMPS = {PINK_TUBE:"#ffa99b", GLASS_RED:"#ff795f", MINT_TUBE:"#a1ffe6", BULB:"#ffdf98"}
INKS = {"#36564f":TEAL, "#784c43":RED+CORAL, "#725840":CANE+WOOD+BRASS,
        "#706454":IVORY+CANVAS+STONE, "#505b53":STEEL+IRON}
GLYPHS.setdefault("F",("111","100","110","100","100"))


def cabinet(w,low,high,r):
    return [(-w+r,low),(w-r,low),(w,low+r),(w,high-r),(w-r,high),
            (-w+r,high),(-w,high-r),(-w,low+r)]


def arrow_sign():
    m=Model()
    bevel_box(m,0,0,0,36,13,5,1.8,STONE)
    for x in (-12,12):
        m.box(x-2.6,-2.8,4.5,5.2,5.6,61,TEAL)
        m.box(x-3.5,-3.5,4,7,7,3,BRASS)
    for x,h in [(-10,105),(0,112),(10,108)]:
        m.box(x-2,-2,92,4,3,h-92,RED)
    shape=cabinet(23,62,99,4)
    plate(m,shape,-2,5,TEAL[1],TEAL[0])
    panel(m,cabinet(21,64,97,3),3.4,"#355f58")
    for z in (69,88):
        m.box(-17,-4,z,34,2,2,IRON)
    shape=[(-28,55),(23,55),(23,49),(40,64),(23,78),(23,71),(-28,71),(-31,68),(-31,58)]
    plate(m,shape,4,4,RED[1],RED[0])
    return m


def menu():
    m=Model()
    for face in (-1,1):
        def v(x,z): return (x,face*(9-z*.19),z)
        m.face([v(-13,4),v(13,4),v(13,38),v(-13,38)],WOOD)
        if face==1:
            m.face([(x,y+.2,z) for x,y,z in [v(-10.8,7),v(10.8,7),v(10.8,34),v(-10.8,34)]],BACK)
        for x in (-12,12):
            tube(m,v(x,.5),v(x,38),1.8,CANE,sides=4)
        if face==-1:
            for z in (12,24):
                tube(m,v(-10,z),v(10,z),.65,WOOD)
    for x in (-12,12):
        tube(m,(x,-6,15),(x,6,15),.7,BRASS)
    m.cylinder((-13,0,37),1.5,1.5,26,"x",BRASS)
    return m


def cup(m,x,y,z,r=2.5):
    m.cylinder((x,y,z),r*.72,r,3.5,"z",IVORY,12)
    m.cylinder((x,y,z+3.55),r*.67,r*.67,.25,"z","#665443",12)
    tube(m,(x+r*.75,y,z+2),(x+r+1,y,z+2),.65,IVORY)


def wicker_chair():
    m=Model()
    for x in (-6.7,6.7):
        for y in (-6,6):
            tube(m,(x*1.15,y*1.25,0),(x,y,12),.95,CANE)
        chain(m,[(x,5,13),(x,4,18),(x,-5,19),(x,-7,25)],.95,CANE)
    m.part("#896945")
    m.cylinder((0,0,11),8.2,8.6,2.5,"z",CANE,16)
    m.part("#9a8467")
    m.cylinder((0,0,13.4),7.3,7.3,1.2,"z",IVORY,16)
    m.part()
    back=[(-7,-5,15),(-8,-6.5,22),(-6,-8,27),(0,-9,29),(6,-8,27),(8,-6.5,22),(7,-5,15)]
    chain(m,back,1.1,CANE)
    for x in (-4,-1,2,5):
        tube(m,(x,-6,15),(x,-8,26-abs(x)*.24),.48,CANE)
    chain(m,[(-7,-6,20),(0,-8,21),(7,-6,20)],.55,CANE)
    return m


def patio():
    m=Model()
    for x,angle in [(-28,-pi/3),(28,pi/3)]:
        m.append(wicker_chair(),(cos(angle),sin(angle)),(x,7,0))
    for angle in (0,2*pi/3,4*pi/3):
        tube(m,(0,0,3),(8*cos(angle),8*sin(angle),1),1.2,IRON)
    m.cylinder((0,0,2),2.2,1.6,21,"z",IRON,12)
    m.part("#86775e")
    m.cylinder((0,0,22),15,16.5,3,"z",STONE,24)
    m.cylinder((0,0,25),16.3,15.7,1,"z",IVORY,24)
    m.part("#947e65")
    cup(m,-7,2,26);cup(m,7,-1,26)
    m.part()
    m.cylinder((0,0,26),1.25,1.1,44,"z",WOOD,10)
    for i in range(8):
        a,b=(i-.5)*pi/4,(i+.5)*pi/4
        def vertex(t,r,z):return (r*cos(t),r*sin(t),z)
        mat=TEAL if i%2==0 else IVORY
        edge=[vertex(a,31,61),vertex((a+b)/2,32,60),vertex(b,31,61)]
        hem=[(x,y,z-3) for x,y,z in edge]
        m.face([(0,0,74),*edge],mat)
        m.face(edge+hem[::-1],mat[0 if i%2==0 else 1])
        x,y,z=hem[1]
        m.cylinder((x*.995,y*.995,z-2.3),1.45,1.25,2.6,"z",BULB,8)
    m.cylinder((0,0,73),2.25,1.2,2.4,"z",BRASS,10)
    return m


def wheel(m,x,y,z,r):
    # Spoked wheels have real gaps between the hub and tyre.
    ring=[(x+r*cos(i*pi/12),y,z+r*sin(i*pi/12)) for i in range(25)]
    chain(m,ring,1.35,IRON)
    for i in range(0,24,3):
        tube(m,(x,y,z),ring[i],.65,BRASS)
    m.cylinder((x,y-1.4,z),2.3,2.3,2.8,"y",BRASS,10)


def coffee_cart():
    m=Model()
    for x in (-16,16):
        for y in (-11,11):wheel(m,x,y,8,7.5)
    bevel_box(m,0,0,10,50,20,23,1.8,RED)
    m.box(-24,-10.3,12,48,20.6,2.3,BRASS)
    m.part("#ac8c66")
    bevel_box(m,0,0,32,55,24,3,1.2,CANE)
    m.part()
    for x in (-23,23):
        for y in (-8,8):
            m.cylinder((x,y,35),1.05,1.05,29,"z",BRASS,8)
    chain(m,[(25,7,24),(31,7,27),(33,7,32),(33,-6,32),(25,-6,26)],1.15,BRASS)
    # Eight-sided moka pot: boiler, narrow waist, upper chamber, lid, spout and handle.
    m.part("#697569")
    x=-13
    for z,r,top,h in [(35,3.9,3,5.5),(40.5,2.1,4.9,6),(46.5,5,1.1,2)]:
        m.cylinder((x,1,z),r,top,h,"z",STEEL,8)
    m.cylinder((x,1,48.5),1,1,1.8,"z",IRON)
    chain(m,[(x+4,1,45.5),(x+7,1,45.5),(x+7,1,41),(x+4,1,40)],.8,IRON)
    tube(m,(x-3,1,44),(x-6,1,46.5),1.25,STEEL,end_radius=.6)
    m.part("#94816b")
    for j in range(3):cup(m,2,3,35+j*1.5,2.7)
    m.part("#7e6651")
    m.cylinder((14,0,35),3.6,3.6,8,"z",("#826650","#a28362","#b2946d"),12)
    m.cylinder((14,0,43),3.9,3.7,1.4,"z",BRASS,12)
    # Narrow crowned awning. Alternating fabric strips wrap over both valances.
    m.part()
    for i in range(8):
        l=-28+i*7;r=l+7
        mat=IVORY if i%2==0 else RED
        for a,b,za,zb in [(-14,0,61,67),(0,14,67,61)]:
            m.face([(l,a,za),(r,a,za),(r,b,zb),(l,b,zb)],mat)
        for y in (-14,14):
            m.face([(l,y,61),(r,y,61),(r,y,58),(r-1,y,57),(l+1,y,57),(l,y,58)],mat[1])
    m.box(-6,5,60,12,2,1.5,BULB)
    return m


def front_details(name,art,anchor):
    x,y=anchor
    d=ImageDraw.Draw(art)
    if name=="arrow":
        path=[(-28,-48),(-26,-50),(24,-50),(24,-55),(36,-46),(24,-36),(24,-40),(-26,-40),(-28,-42),(-28,-48)]
        d.line([(x+u,y+v) for u,v in path],fill=GLASS_RED)
        glyphs(d,"IBIS",x,y-73,2,PINK_TUBE)
        d.line([(x-27,y-46),(x+30,y-46)],fill=MINT_TUBE,width=2)
        d.line([(x+24,y-52),(x+32,y-46),(x+24,y-40)],fill=MINT_TUBE,width=2)
        d.line([(x-16,y-75),(x+16,y-75)],fill="#77a092")
    elif name=="menu":
        glyphs(d,"CAFE",x,y-23,1,"#efe0b7")
        d.point((x+7,y-25),fill="#efe0b7")
        d.line((x-8,y-16,x-1,y-16),fill="#b5c4a6")
        d.arc((x-9,y-12,x-2,y-5),0,180,fill="#f0ddb8")
        d.line((x-8,y-11,x-3,y-11),fill="#dfc3a1")
        d.point((x-5,y-13),fill="#d6ccb0")
        for dx,dy,n in [(1,-14,5),(2,-11,5),(1,-8,3)]:
            d.line((x+dx,y+dy,x+dx+n,y+dy-1),fill="#d5c9a9")
        d.line((x+4,y-5,x+8,y-6),fill="#dc9880")
    elif name=="cart":
        glyphs(d,"CAFE",x,y-15,1,"#f4d6a4")
        d.point((x+7,y-17),fill="#f4d6a4")


SPECS={
    "arrow":(arrow_sign,(94,145),(45,104),"#40534e"),
    "menu":(menu,(48,60),(24,42),"#705640"),
    "patio":(patio,(100,122),(49,84),"#625a4a"),
    "cart":(coffee_cart,(92,102),(43,73),"#6e5144")}


def draw():
    lamp_inks={ImageColor.getrgb(k):ImageColor.getrgb(v) for k,v in LAMPS.items()}
    for name,(make,size,anchor,ink) in SPECS.items():
        w,h=size
        atlases={k:Image.new("RGBA",(4*w,h)) for k in ("art","shadow","over","emission")}
        model=make()
        for i,heading in enumerate(HEADINGS):
            art,shadow,over=render(model,heading,size,anchor,
                                  separate_head=name in ("patio","cart"),ink=ink,materials=INKS)
            if name=="cart" and i<2:
                d=ImageDraw.Draw(art)
                for offset in (-16,16):
                    x,y=anchor[0]+offset,anchor[1]
                    d.ellipse((x-8,y-7,x+8,y+7),outline="#4b5149")
                    d.ellipse((x-6,y-5,x+6,y+5),outline="#bf9e6b")
                    d.line((x-5,y,x+5,y),fill="#ac8c5f")
                    d.line((x,y-5,x,y+5),fill="#c4aa71")
                    d.rectangle((x-1,y-1,x+1,y+1),fill="#74664f")
            if i==0:front_details(name,art,anchor)
            if name=="arrow" and i in (2,3):
                d=ImageDraw.Draw(art)
                # Exposed ends of the two glass runs project onto the cabinet return.
                side=-1 if i==2 else 1
                d.line((anchor[0]+side*2,anchor[1]-70,anchor[0]+side*2,anchor[1]-62),fill=PINK_TUBE)
            # The bulbs under the front hem are deliberately one native pixel wide.
            if name=="patio":
                d=ImageDraw.Draw(over)
                for a in (pi/8,3*pi/8,5*pi/8,7*pi/8):
                    u=round(anchor[0]+30*cos(a));v=round(anchor[1]+18*sin(a)-.8*58)
                    d.point((u,v),fill=BULB)
            if name=="cart":
                d=ImageDraw.Draw(over)
                if i<2:
                    d.line((anchor[0]-4,anchor[1]-39,anchor[0]+4,anchor[1]-39),fill=BULB)
            for layer in (art,over):
                if layer.getbbox():ink_silhouette(layer,ink,INKS)
            emission=Image.new("RGBA",size)
            merged=Image.alpha_composite(art,over)
            for pos in range(w*h):
                x,y=pos%w,pos//w
                rgb=merged.getpixel((x,y))
                if rgb[3] and rgb[:3] in lamp_inks:
                    emission.putpixel((x,y),lamp_inks[rgb[:3]]+(255,))
            if emission.getbbox():
                # Glow is a separate effects layer; its falloff never alters the solid atlas.
                haze=emission.filter(ImageFilter.GaussianBlur(2.1))
                haze.putalpha(haze.getchannel("A").point(lambda a:min(145,round(a*1.7))))
                emission=Image.alpha_composite(haze,emission)
            for kind,im in [("art",art),("shadow",shadow),("over",over),("emission",emission)]:
                atlases[kind].paste(im,(w*i,0))
        for kind,im in atlases.items():
            if im.getbbox():
                im.save(ROOT/(name+("" if kind=="art" else "_"+kind)+".png"))


if __name__=="__main__":
    draw()
