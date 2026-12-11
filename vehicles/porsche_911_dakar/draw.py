"""Raised 992. Rounded fenders carry the Rallye livery around the nose and engine deck."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, RUBBER, arch, bake_car, tube
from vehicle_art import BULB, Model

WHITE = ("#b6ac9d","#d9cdba","#f1e8d7")
BLUE = ("#38445e","#45567a","#586a90")
GLASS = ("#354349","#4d5d65","#70828a")
RACK = ("#323339","#48484a","#63625e")
OLIVE = ("#65634f","#8c8869","#aaa27c")
TAN = ("#9b805c","#c1a275","#dfc298")
RED, GOLD = "#bc5752", "#dfb566"
WHEELS = (17.0,(-23.5,23.9),8.45,4.15)
SPOKE = ((.17,-.43),(.52,-.25),(.63,-.32),(.70,-.24),(.66,.04),(.44,.17),(.20,.41))


def basket(m):
    z = 32.9
    for x in (-8.55,8.55):
        for y in (-9.7,2.8):
            m.box(x-1.04,y-1.0,30.0,2.08,2.0,z-30.0,RACK)
    # Slatted floor and open perimeter with crossbars bolted to the roof.
    for x in (-9,-4.5,0,4.5,9):
        tube(m,(x,-12.75,z),(x,4.7,z),.48,RACK)
    footprint=[(-9.4,-12.8),(9.4,-12.8),(10.6,-11.3),(10.6,3.8),(9.5,5.1),
               (-9.5,5.1),(-10.6,3.8),(-10.6,-11.3)]
    for h in (z,z+2.1):
        for a,b in zip(footprint,footprint[1:]+footprint[:1]):
            tube(m,(*a,h),(*b,h),.54,RACK)
    for x in (-10.55,10.55):
        for y in (-10.9,-3.4,3.2):
            tube(m,(x,y,z),(x,y,z+2.1),.40,RACK)
    # Two fabric bags with chamfered ends and folded-over webbing.
    for x,y,w,l,h,material in ((-9.55,-11.9,19.1,6.05,3.45,TAN),(-9.6,-5.1,6.85,8.95,3.20,OLIVE)):
        contour=[(x+.8,y),(x+w-.8,y),(x+w,y+.75),(x+w,y+l-.75),
                 (x+w-.8,y+l),(x+.8,y+l),(x,y+l-.75),(x,y+.75)]
        lo=[(a,b,z+.45) for a,b in contour]
        hi=[(x+w/2+.93*(a-x-w/2),y+l/2+.90*(b-y-l/2),z+h) for a,b in contour]
        m.solid(lo,hi,material)
        for sx in ([x+4.25,x+w-4.25] if w>10 else [x+w/2]):
            m.box(sx-.48,y+.16,z+h, .96,l-.32,.18,RACK)
            m.box(sx-.48,y+l-.2,z+.68,.96,.28,h-.61,RACK)
            m.box(sx-.65,y+l*.65,z+h+.19,1.3,.66,.19,ALLOY)
    # Flat spare has a clear central opening and five radial alloy spokes.
    cx,cy,r=3.43,-.66,5.17
    def point(radius,angle,h):
        return cx+radius*cos(angle),cy+radius*sin(angle),h
    for i in range(24):
        a,b=i*tau/24,(i+1)*tau/24
        for r0,h0,r1,h1,mat in ((r-.25,z+.69,r,z+1.28,RUBBER),(r,z+1.28,r,z+3.07,RUBBER),
             (r,z+3.07,r-.62,z+3.53,RUBBER),(r-.62,z+3.53,2.76,z+3.53,RUBBER),
             (2.76,z+3.53,2.47,z+3.34,ALLOY),(2.47,z+3.34,2.47,z+1.65,RACK)):
            m.face([point(r0,a,h0),point(r0,b,h0),point(r1,b,h1),point(r1,a,h1)],mat)
        if i%2==0:
            m.face([point(r+.01,a,z+2.1),point(r+.01,b,z+2.4),point(r-.42,b+.06,z+3.57),
                    point(r-.42,a+.06,z+3.57)],RUBBER[2])
    for i in range(5):
        a=i*tau/5
        m.face([point(.66,a-.4,z+3.12),point(2.56,a-.20,z+3.25),
                point(2.56,a+.18,z+3.25),point(.66,a+.45,z+3.12)],ALLOY)
    for dx,dy in ((1,0),(0,1)):
        nx,ny=-dy*.46,dx*.46
        m.face([(cx+dx*t+nx*k,cy+dy*t+ny*k,z+3.77) for t,k in
                ((-r,1),(r,1),(r,-1),(-r,-1))],GOLD)
    m.box(cx-.67,cy-.67,z+3.79,1.34,1.34,.24,ALLOY)


def dakar():
    m=Model()
    skin=Skin((0,.46,.7,.86,1),[
        (-40.8,10.8,16.3,16.8,16.7,16.2,15.6),(-38.9,15.45,18.45,18.55,18.65,18.3,16.9),
        (-34,18.35,19.9,20.6,21.2,21.0,17.9),(-28.4,19.4,21.1,21.7,22.2,22.1,18.6),
        (-23.4,19.8,22.0,22.5,22.55,22.0,18.6),(-17,19.1,21.5,21.7,21.4,20.4,17.6),
        (-10,17.65,20.7,20.6,19.9,19.2,16.7),(-2,17.25,20.3,20.2,19.5,18.9,16.4),
        (8,17.6,20.0,20.05,19.7,19.4,16.4),(15,18.2,18.6,18.9,20.1,20.4,17.3),
        (21,18.85,17.55,17.9,20.45,21.3,18.25),(25.3,19.1,16.85,17.15,20.4,21.4,18.55),
        (29.8,18.9,16.1,16.5,19.4,20.15,17.9),(34.6,17.8,15.25,15.6,17.5,18.35,16.5),
        (38.3,16.25,14.55,14.8,15.6,16.2,14.9),(40.8,11.4,14.45,14.45,14.7,14.75,14.15)])
    skin.draw(m,(WHITE,WHITE,WHITE,WHITE))
    for s in (-1,1):
        # Curved color break climbs over the arch crowns and falls across the doors.
        for a,b in zip(skin.stations,skin.stations[1:]):
            def flank(row,drop,offset=0):
                x,y,z=skin.at(s,row[0])
                return x+s*offset,y,z-drop
            for hi,lo,material in ((0,.67,RED),(.67,1.3,GOLD),(1.3,6.0,BLUE)):
                m.face([flank(a,hi),flank(b,hi),flank(b,lo),flank(a,lo)],material)
            m.face([flank(a,6),flank(b,6),(s*(b[1]-.35),b[0],7.0),(s*(a[1]-.35),a[0],7.0)],BLUE)
            m.face([(s*(a[1]-.35),a[0],7.0),(s*(b[1]-.35),b[0],7.0),
                    (s*(b[1]-1.12),b[0],5.65),(s*(a[1]-1.12),a[0],5.65)],RACK)
        for end in (skin.stations[0],skin.stations[-1]):
            for u,v in zip(skin.lateral,skin.lateral[1:]):
                a,b=skin.at(s*u,end[0]),skin.at(s*v,end[0])
                for hi,lo,mat in ((0,.67,RED),(.67,1.3,GOLD),(1.3,6.35,BLUE)):
                    m.face([(x,y,z-d) for (x,y,z),d in ((a,hi),(b,hi),(b,lo),(a,lo))],mat)
        for axle in WHEELS[1]:
            arch(m,s,19.14,axle,8.45,1.35,RACK)
        tube(m,(s*17.35,-12.8,7.2),(s*17.07,13,7.2),.63,ALLOY)
        outline=[(s*17.85,-11.5,17.4),(s*17.63,-10.1,11.1),(s*17.38,-8.6,8.1),
                 (s*17.2,9.2,8.1),(s*17.61,11.0,16.3)]
        for a,b in zip(outline,outline[1:]):
            tube(m,a,b,.22,BLUE[0])
        m.box(s*17.62-.18,-7,16.65,.36,2.8,.55,ALLOY)
        tube(m,(s*14.1,9.1,19.3),(s*18.5,8.5,21.5),.7,RACK)
        m.cylinder((s*18.6,7.45,21.8),1.72,1.87,2.45,"y",WHITE,16)
        # Convex, slanted headlight bowls with four separate points inside each bezel.
        def lamp(x,y):
            return s*(13.9+x),31.0+y,20.35-.54*y-.18*x
        ring=[lamp(2.8*cos(i*tau/20),3.15*sin(i*tau/20)) for i in range(20)]
        m.solid([(x,y-1.6,z-1.85) for x,y,z in ring],ring,WHITE)
        m.face([(x,y,z+.12) for x,y,z in ring],ALLOY[0])
        m.face([(x,y,z+.25) for x,y,z in [lamp(2.34*cos(i*tau/20),2.62*sin(i*tau/20)) for i in range(20)]],RACK[0])
        for x in (-.98,.98):
            for y in (-1.05,1.05):
                m.face([(a,b,c+.44) for a,b,c in [lamp(x+.57*cos(i*tau/10),y+.60*sin(i*tau/10)) for i in range(10)]],BULB)
        seam=[skin.at(s*u,y,.27) for u,y in ((.62,13),(.58,19),(.57,23),(.54,29.8),(.50,34.6),(.43,38.3))]
        for a,b in zip(seam,seam[1:]):
            tube(m,a,b,.26,WHITE[0])
        m.box(s*9.0-.8,-35.3,19.9,1.6,2.45,3.34,RACK)
        m.cylinder((s*8.1,-41.18,8.25),1.34,1.34,1.10,"y",ALLOY,20)
        m.cylinder((s*8.1,-41.24,8.25),.93,.93,.22,"y",RACK[0],20)
    dome=Skin((0,.62,.78,1),[(-28.0,10.6,22.2,22.0,21.9,21.35),(-21.8,12.9,26.3,25.8,24.9,21.35),
        (-14.5,14.0,29.65,29.1,27.9,20.1),(-9.4,14.25,31.15,30.8,29.6,19.8),
        (-1.0,14.45,31.6,31.3,30.2,19.6),(5.3,14.6,30.65,30.35,29.4,19.5),
        (9.8,14.5,27.55,27.2,26.45,19.5),(15.4,13.6,22.45,22.3,21.9,19.2),
        (17.5,12.3,19.45,19.55,19.5,19.18)])
    for s in (-1,1):
        for a,b in zip(dome.stations,dome.stations[1:]):
            for idx,(u,v) in enumerate(zip(dome.lateral,dome.lateral[1:])):
                glass=a[0]>=5.3 or (a[0]<-14.5 and idx<2) or (idx==2 and -14.5<=a[0]<5.3)
                m.face([dome.at(s*u,a[0]),dome.at(s*v,a[0]),dome.at(s*v,b[0]),dome.at(s*u,b[0])],GLASS if glass else WHITE)
            tube(m,dome.at(s*.78,a[0],.31),dome.at(s*.78,b[0],.31),.47,WHITE)
        tube(m,dome.at(s*.78,-5.1,.38),dome.at(s,-3.6,.25),.53,RACK)
        tube(m,dome.at(s*.78,5.3,.36),dome.at(s,15.6,.37),.55,WHITE)
        for y in (-30.7,-29.4,-28.1):
            tube(m,skin.at(0,y,.45),skin.at(s*.47,y,.45),.34,RACK)
    dome.inlay(m,[(-.60,7.3),(-.45,7.3),(-.20,12.8),(-.35,13.15)],"#8ca0a3",.67)
    basket(m)
    m.part("#898277")
    blade=[(x,y,23.43) for x,y in ((-13.9,-37.2),(-12.7,-38.0),(12.7,-38.0),(13.9,-37.2),
             (13.2,-33.85),(8.1,-34.4),(-8.1,-34.4),(-13.2,-33.85))]
    m.solid([(x,y,z-.82) for x,y,z in blade],blade,WHITE)
    m.part()
    # A single red lamp follows the curvature of the rear haunches. Skid plates are recessed.
    for s in (-1,1):
        tail=[(0,-40.96,13.5),(s*10.9,-40.96,13.55),(s*14.3,-39.95,14.3),(s*16.42,-38.05,14.9)]
        for a,b in zip(tail,tail[1:]):
            tube(m,a,b,.79,RACK)
            tube(m,(a[0],a[1]-.43,a[2]+.2),(b[0],b[1]-.43,b[2]+.2),.42,RED)
        m.box(s*9.85-1.85,40.58,8.8,3.7,.52,2.1,RACK)
        m.box(s*9.85-1.38,41.13,10.30,2.76,.17,.41,ALLOY)
    for y,depth in ((40.2,1.12),(-41.1,.89)):
        plate=[(-7.4,y,5.58),(7.4,y,5.58),(8.2,y,6.25),(6.25,y,8.34),(-6.25,y,8.34),(-8.2,y,6.25)]
        m.solid(plate,[(x,y+depth,z) for x,y,z in plate],ALLOY)
        for x in (-4.25,0,4.25):
            m.box(x-.75,y-.06,6.63,1.5,depth+.14,.67,RACK)
    skin.oval(m,0,35.9,.040,.71,GOLD,.36)
    return m


if __name__ == "__main__":
    bake_car(HERE,"Porsche911Dakar",dakar(),WHEELS,SPOKE,5,hub=.23,lugs=True,
             half_width=19.75,rear=-41.4,front=41.4,lamp=(13.9,32,20.0),door_y=1.9,speed=315,
             acceleration=473,brake=657,turn=153,lateral_settle_time=.22,
             inks={"#827c76":WHITE,"#303b53":BLUE,"#364447":GLASS})
