"""Native, orthographic map sprites for the 07 beach activity area."""
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "parking"))
from draw_parking import write_prop
from draw_traffic import turn, ink_silhouette
from draw_beach import HEADINGS, Model, STEEL, chain, tube, bevel_box, render

CORAL = ("#ac544e","#d36e60","#ed9780")
CREAM = ("#bfae91","#e2d4b7","#f4e5c6")
MINT = ("#548d81","#7fafa0","#9ec7b1")
GREEN = ("#3e685f","#5a8778","#83a28c")
GOLD = ("#c39651","#dfb461","#f3cb7f")
WOOD = ("#97755c","#b89570","#cfb38a")
CORD = ("#9d805b","#c0a173","#dfc698")
PAD = ("#505c5b","#64716c","#798781")
TIRE = ("#827f73","#9f9a89","#b9b4a1")
NET = "#68716a"
INKS = {"#864d44":CORAL,"#786958":CREAM,"#536c60":MINT+GREEN,"#876d43":GOLD+CORD,
        "#715640":WOOD,"#454e4c":PAD,"#615f56":TIRE,"#59645e":STEEL, "#525a55":(NET,)}


def plaque_number(m,center,right,normal):
    # One texel per stroke when that face points at the camera.
    for offset,rows in [(-3,("111","101","101","101","111")),(1,("111","001","001","010","010"))]:
        for row,bits in enumerate(rows):
            for col,bit in enumerate(bits):
                if bit=="1":
                    u=offset+col
                    m.letters.append(((center[0]+right[0]*u,center[1]+right[1]*u,
                                       center[2]+(2-row)*1.25),normal,"#fff0cf"))


def chair():
    m=Model()
    for side in (-1,1):
        x=side*12.5
        tube(m,(side*16,-18,1.2),(side*16,19,1.2),1.45,STEEL)
        tube(m,(side*16,-16,1.4),(x,-8.2,47),1.65,STEEL)
        tube(m,(side*16,16.8,1.4),(x,8.4,46),1.65,STEEL)
        chain(m,[(x,-8.4,44),(x,-11,68)],1.35,CORAL)
        tube(m,(side*15.2,-13.5,9),(x,8.7,35),1,STEEL)
        tube(m,(x,10.5,46),(x,10.5,53.1),1.15,CREAM)
        bevel_box(m,x,.4,53,3.8,22.5,2.7,.6,CREAM)
        # The small wheels are used only when the empty chair is tilted back.
        m.cylinder((side*15.2-1.7,-16.8,4.2),3.8,3.8,3.4,"x",PAD)
        m.cylinder((side*15.2-2,-16.8,4.2),1.6,1.6,4,"x",STEEL)
    m.part("#b7745e")
    bevel_box(m,0,0,43,28,21,3,1,CORAL)
    m.detail()
    for y in (-5,1,7):
        m.box(-12,y,46.05,24,.7,.1,"#b76858")
    # Three high back slats form a stepped Miami-style crown.
    m.part("#9b584c")
    for x,height in [(-9,20),(0,23),(9,20)]:
        low=[(x-4.5,-9.6,45.8),(x+4.5,-9.6,45.8),(x+4.5,-7.9,45.8),(x-4.5,-7.9,45.8)]
        cap=[(a,b-3,45.8+height) for a,b,_ in low]
        m.solid(low,cap,CORAL)
        m.box(x-3.2,-12.3,45.8+height,6.4,1.9,1,CORAL)
    m.part()
    for x in (-11,11):
        tube(m,(x,28.4,1),(x,15.7,32),1.35,STEEL)
        tube(m,(x,15.7,32),(x,7.5,43.7),1.15,STEEL)
    for z in (6,14,22):
        y=28.4-12.7*(z-1)/31
        m.part("#99564a")
        bevel_box(m,0,y,z-1,23.5,5.0,2.4,.45,CORAL)
    m.part("#b7745e")
    bevel_box(m,0,10,30,28.4,15.5,3.5,.6,CORAL)
    m.part()
    m.box(-8.4,9.2,34.8,16.8,1.8,8.8,CORAL)
    plaque_number(m,(0,11.1,39),(1,0),(0,1,0))
    for side in (-1,1):
        m.box(side*13.2-.65,-6.6,33,1.3,15.6,9.7,CORAL)
        plaque_number(m,(side*13.94,1.2,38),(0,-side),(side,0,0))
    return m


# Board profiles share a longitudinal coordinate t: tail=0, nose=1. The caller
# places that plane flat on the sand or tipped back into a rack slot.
PROFILE = [(0,.43),(.035,.72),(.14,.9),(.35,1),(.62,.99),(.79,.9),(.9,.69),(.965,.4),(1,.08)]


def board_shape(m,point,half,paint):
    edge=[(half*r,t) for t,r in PROFILE]+[(-half*r,t) for t,r in reversed(PROFILE)]
    m.solid([point(u*.93,t,0) for u,t in edge],[point(u,t,1.1) for u,t in edge],paint)
    m.solid([point(u,t,1.1) for u,t in edge],[point(u*.95,t,2.2) for u,t in edge],paint)


def decal(m,point,uv,color,height=2.26):
    m.face([point(u,t,height) for u,t in uv],color)


def rescue_board():
    m=Model()
    def point(x,t,h):
        return (x,25-53*t,.35+h+1.8*max(0,(t-.8)/.2)**2)
    board_shape(m,point,7.3,GOLD)
    decal(m,point,[(-6.6,.65),(6.6,.65),(6.1,.78),(-6.1,.78)],CORAL)
    decal(m,point,[(-1.2,.675),(1.2,.675),(1.2,.75),(-1.2,.75)],CREAM,2.32)
    decal(m,point,[(-2.5,.70),(2.5,.70),(2.5,.73),(-2.5,.73)],CREAM,2.34)
    m.part("#52685e")
    decal(m,point,[(-3.7,.14),(3.7,.14),(4.9,.23),(4.9,.53),(3.4,.59),
                   (-3.4,.59),(-4.9,.53),(-4.9,.23)],PAD)
    m.detail()
    for t in (.22,.33,.44):
        decal(m,point,[(-3.3,t),(3.3,t),(3.3,t+.011),(-3.3,t+.011)],"#84948a",2.32)
    m.part()
    for s in (-1,1):
        for t in (.26,.49):
            chain(m,[point(s*6.2,t,1.85),point(s*8.8,t+.018,2.6),
                     point(s*8.8,t+.10,2.6),point(s*6.5,t+.116,1.85)],.83,CORAL)
    chain(m,[point(0,.035,2.4),(1,26,1.2),(3.5,28,.8),(6,28.7,.65),(6.8,27.7,.65)],.67,CORD)
    return m


def rental_rack():
    m=Model()
    for x in (-24,24):
        bevel_box(m,x,0,0,5.6,27,3.8,.7,WOOD)
        bevel_box(m,x,-8.9,3.8,4.1,4.1,41,1,WOOD)
    m.box(-25,-11,31.2,50,4,3.7,WOOD)
    m.box(-25,-9,2.2,50,18,3.6,WOOD)
    for x in (-21,-7,7,21):
        bevel_box(m,x,4,4.6,2.3,14,3.6,.55,WOOD)
        tube(m,(x,-8,29.5),(x,1.4,29.5),1.3,GREEN)
    for x,height,paint in [(-14.8,52,MINT),(0,57,GOLD),(14.8,53,CORAL)]:
        def point(u,t,h):
            return (x+u,6.4-16.2*t+h,5.5+height*t)
        m.part({MINT:"#537c6e",GOLD:"#967341",CORAL:"#985749"}[paint])
        board_shape(m,point,6.65,paint)
        m.part("#52665d")
        decal(m,point,[(-3.6,.14),(3.6,.14),(4.5,.25),(4.3,.55),(2.9,.60),
                       (-2.9,.60),(-4.3,.55),(-4.5,.25)],PAD)
        m.detail()
        decal(m,point,[(-5.6,.69),(5.9,.75),(5.7,.79),(-5.7,.73)],CREAM)
        decal(m,point,[(-.6,.36),(.6,.36),(.6,.43),(-.6,.43)],"#b8c3ac",2.37)
    m.part("#866648")
    m.box(-26,9.2,5,52,2.8,3.3,WOOD)
    # A rental paddle rests on the end bracket, its blade above the sand.
    m.part()
    tube(m,(-28.8,7.2,9),(-24.8,-6.4,41.5),.95,WOOD)
    tube(m,(-27.4,-6.4,41.5),(-22.3,-6.4,41.5),1.2,GREEN)
    m.face([(-30.9,9.4,1.3),(-26,9.4,1.3),(-25.7,8.1,7),(-28,6.6,12.2),
            (-30,6.6,12.2),(-31.6,8.1,7)],MINT)
    return m


def net_and_posts():
    m=Model()
    for side in (-1,1):
        x=side*69
        m.cylinder((x,0,0),1.9,1.75,55.6,"z",GREEN,12)
        m.cylinder((x,0,54.6),2.1,1.6,1.6,"z",CREAM,10)
        tube(m,(x,0,51.5),(side*82,3,1),.65,CORD)
        m.cylinder((side*82,3,0),1.6,1.3,2.5,"z",WOOD)
        for z in (28.2,50.9):
            tube(m,(side*65,0,z),(x,0,z+.6),.75,CORD)
    def bow(x):
        return 1.65*(1-(x/65)**2)
    def hem(z,h,color,thickness=0):
        for x in range(-65,65,5):
            a=z-bow(x); b=z-bow(x+5)
            face=[(x,0,a),(x+5,0,b),(x+5,0,b+h),(x,0,a+h)]
            if thickness:
                m.solid([(u,-thickness/2,v) for u,_,v in face],
                        [(u,thickness/2,v) for u,_,v in face],color)
            else:
                m.face(face,color)
    for z in (29,36,43,50):
        hem(z,.55,NET)
    for x in range(-65,66,6):
        m.face([(x,-.05,29-bow(x)),(x+.42,-.05,29-bow(x)),
                (x+.42,-.05,50.6-bow(x)),(x,-.05,50.6-bow(x))],NET)
    hem(49.8,2.65,CREAM,.9)
    hem(27.7,1.8,CREAM,.8)
    for side in (-1,1):
        m.box(side*65-.9,-.55,27.8,1.8,1.1,24.4,CORAL)
    return m


def wagon():
    m=Model()
    for y in (-13.3,13.3):
        tube(m,(-12,y,6.1),(12,y,6.1),1.25,STEEL)
        for s in (-1,1):
            x=s*12
            m.cylinder((x-3.7,y,6.3),5.6,6.25,1.1,"x",TIRE,16)
            m.cylinder((x-2.6,y,6.3),6.25,6.25,5.2,"x",TIRE,16)
            m.cylinder((x+2.6,y,6.3),6.25,5.6,1.1,"x",TIRE,16)
            tube(m,(x+s*3.7,y,6.3),(x+s*4.1,y,6.3),3,GREEN,sides=12)
            tube(m,(x+s*4.15,y,6.3),(x+s*4.45,y,6.3),1.2,STEEL)
    bevel_box(m,0,0,8.1,22,36,2.2,.6,STEEL)
    def ring(w,l,z):
        return [(-w,-l,z),(w,-l,z),(w,l,z),(-w,l,z)]
    m.part("#4e7565")
    lo=ring(9.8,16.5,10)
    hi=ring(12.4,18.4,21)
    for i in range(4):
        j=(i+1)%4
        m.face([lo[i],lo[j],hi[j],hi[i]],GREEN)
        tube(m,hi[i],hi[j],1.0,CREAM)
    m.face(lo,"#577d6c")
    for s in (-1,1):
        for a,b in [(-16.5,16.5),(16.5,-16.5)]:
            tube(m,(s*10.6,a,9.8),(s*12.6,b,20.8),.81,STEEL)
    # A rolled striped towel and a drawstring gear bag fill only part of the cart.
    m.part("#965d4a")
    m.cylinder((-6.8,-8,21.1),3.7,3.7,13.6,"x",CORAL,16)
    for x in (-4.4,1.4):
        m.cylinder((x,-8,21.1),3.85,3.85,1.7,"x",CREAM,16)
    m.part("#8a734e")
    m.cylinder((-2,5,12),3.2,5.6,5,"z",CORD)
    m.cylinder((-2,5,17),5.6,3.1,5,"z",CORD)
    m.cylinder((-2,5,22),2.4,1.7,1.7,"z",CORD)
    m.part()
    tube(m,(0,17.4,8.5),(0,30.5,22.3),1.05,STEEL)
    chain(m,[(0,30.5,22.3),(-3.6,31.2,23.5),(-3.6,33.4,25.8),
             (3.6,33.4,25.8),(3.6,31.2,23.5),(0,30.5,22.3)],1.05,GREEN)
    return m


def boundary():
    w,h=130,156
    im=Image.new("RGBA",(w+5,h+5))
    d=ImageDraw.Draw(im)
    for i,(dx,dy) in enumerate(((2,2),(2+w,2),(2+w,2+h),(2,2+h))):
        nx,ny=((2+w,2),(2+w,2+h),(2,2+h),(2,2))[i]
        d.line((dx,dy,nx,ny),fill="#849586",width=2)
        d.rectangle((dx-1,dy-1,dx+1,dy+1),fill="#8e8973")
    im.save(ROOT/"court_lines.png")


def angled_number(frame,rotation,anchor):
    # At a raking angle subpixel letter strokes merge. Hint the more visible
    # badge on the same native grid and follow its projected baseline.
    nx,ny=rotation
    if abs(ny)>abs(nx):
        side=1 if ny>0 else -1
        center=(side*13.94,1.2,38)
        right=(0,-side,0)
    elif nx>0:
        center=(0,11.1,39)
        right=(1,0,0)
    else:
        return
    x,y,z=turn(center,rotation)
    dx,dy,_=turn(right,rotation)
    ox=anchor[0]+x
    oy=anchor[1]+.6*y-.8*z
    d=ImageDraw.Draw(frame)
    for left,rows in [(-3,("111","101","101","101","111")),(1,("111","001","001","010","010"))]:
        for row,bits in enumerate(rows):
            for col,bit in enumerate(bits):
                if bit=="1":
                    u=left+col
                    px,py=round(ox+u),round(oy+.6*dy*(left+1)/dx)+row-2
                    r,g,b,a=frame.getpixel((px,py))
                    if a and r>g*1.17:
                        d.point((px,py),fill="#fff0cf")
    ink_silhouette(frame,"#595c53",INKS)


def footprint(w,l):
    return [(-w,-l),(w,-l),(w,l),(-w,l)]


if __name__=="__main__":
    for key,name,build,size,anchor,foot in [
        ("chair","LifeguardChair",chair,(78,105),(39,78),[(-16,-17),(16,-17),(16,18),(12,28),(-12,28),(-16,18)]),
        ("rescue","RescueBoard",rescue_board,(70,58),(35,30),[(-4,-25),(4,-25),(7,-14),(7,18),(4,25),(-4,25),(-7,18),(-7,-14)]),
        ("net","VolleyballNet",net_and_posts,(182,164),(91,103),[(-83,0),(-69,-2),(69,-2),(83,0),(83,4),(69,2),(-69,2),(-83,4)]),
        ("rack","PaddleboardRack",rental_rack,(80,85),(40,60),footprint(25.5,12)),
        ("wagon","BeachGearWagon",wagon,(82,75),(41,45),[(-14,-18),(14,-18),(15,16),(4,21),(3,33),(-3,33),(-4,21),(-15,16)])]:
        m=build()
        headings=HEADINGS
        if key=="chair":
            a=pi/6
            headings=(*HEADINGS,*[(c*cos(a)-s*sin(a),s*cos(a)+c*sin(a)) for c,s in HEADINGS])
        atlas=Image.new("RGBA",(size[0]*len(headings),size[1]))
        shadows=Image.new("RGBA",atlas.size)
        for i,rotation in enumerate(headings):
            frame,shade,_=render(m,rotation,size,anchor,ink="#595c53",materials=INKS)
            if key=="chair" and i>=4:
                angled_number(frame,rotation,anchor)
            atlas.paste(frame,(size[0]*i,0))
            shadows.paste(shade,(size[0]*i,0))
        atlas.save(ROOT/(key+".png"))
        shadows.save(ROOT/(key+"_shadow.png"))
        write_prop(key,name,anchor,foot,ROOT)
        if key=="chair":
            scene=ROOT/(name+".tscn")
            scene.write_text(scene.read_text().replace("beach/ground_footprint.gd",
                             "beach_sports/lifeguard_chair.gd").replace("hframes = 4","hframes = 8"))
    boundary()
