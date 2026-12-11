"""Second-generation GT, with the flying buttresses suspended above the side passages."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import BULB, Model

BLUE=("#668fa2","#90bbcc","#b2d6df")
ORANGE=("#bc6d47","#e68b50","#f2aa68")
GRAPHITE=("#30333d","#464a55","#616570")
GLASS=("#354452","#495969","#657384")
WHEELS=(17.9,(-26,24.5),7.3,4.35)
SPOKE=((.14,-.3),(.43,-.18),(.72,-.32),(.73,-.16),(.49,-.02),(.72,.09),(.73,.24),(.36,.05))


def stripe(model,surface,back,front,width):
    rows=[back]+[row[0] for row in surface.stations if back<row[0]<front]+[front]
    for a,b in zip(rows,rows[1:]):
        for s in (-1,1):
            u0=s*width/surface.station(a)[0]
            u1=s*width/surface.station(b)[0]
            model.face([surface.at(0,a,.38),surface.at(u0,a,.38),
                        surface.at(u1,b,.38),surface.at(0,b,.38)],ORANGE)


def gt():
    m=Model()
    body=Skin((0,.49,.77,1),[
        (-42.2,6.4,14.9,14.6,13.7,11.6),(-35,6.7,16.5,16.5,15.3,13),
        (-25,5.8,20,19.6,18.5,14.6),(-16,7.2,22.5,22,20.4,15.7),
        (-10,11.1,21.5,20.7,18.6,15),(-5,17.1,18.7,18.2,16.5,13.2),
        (3,17.9,17.2,17,16.4,13.5),(15.5,18.5,16.6,16.3,17.3,14.6),
        (24.5,19.5,14.8,14.1,17.6,15.2),(31.5,19.3,12.6,13,15.5,13),
        (38.2,17.2,11.4,11.1,12,10.4),(42.2,12.2,9.6,9.7,10,8.6)])
    body.draw(m,(BLUE,BLUE,BLUE),BLUE,GRAPHITE)
    stripe(m,body,-42.2,-12.2,3.15)
    stripe(m,body,14.8,42.2,3.15)
    # Outboard rear fenders leave open road on either side of the narrow engine spine.
    for s in (-1,1):
        rows=[(-42,14.3,3.55,14.4,11.5),(-36,15.2,4.7,18.1,14),
              (-26,15.9,4.35,19.3,15.4),(-18,15.4,4.3,17.8,14.6),
              (-11,14.2,3.8,15.8,12.3),(-6,13.9,3.2,14.2,11.7)]
        rings=[[(s*(x+q*w),y,h) for q,h in [(-.86,5),(-1,shoulder),(-.63,top-.6),
                    (0,top),(.68,top-.75),(1,shoulder),(.93,5)]] for y,x,w,top,shoulder in rows]
        for a,b in zip(rings,rings[1:]):
            for i in range(6):
                m.face([a[i],a[i+1],b[i+1],b[i]],BLUE)
        for end in (rings[0],rings[-1]):
            m.face(end,BLUE)
        # Three visible faces give the suspended buttress thickness without filling the window.
        spans=[(-34.5,14.1,17.8,1.05),(-25.5,13.3,20.2,1.12),(-16,11.3,23.4,1.12),
               (-9.3,9.7,25.7,1.28),(-5.8,9.6,26.5,1)]
        beam=[[(s*(x+dx),y,z+dz) for dx,dz in [(-w,-.95),(-w,.1),(w,.36),(w,-1.05)]]
              for y,x,z,w in spans]
        for a,b in zip(beam,beam[1:]):
            for i,col in enumerate((GRAPHITE,BLUE,BLUE,GRAPHITE)):
                j=(i+1)%4
                m.face([a[i],a[j],b[j],b[i]],col)
        for axle in WHEELS[1]:
            arch(m,s,20.15,axle,7.3,.52,BLUE)
        for y in (-30,-28,-26):
            tube(m,(s*15.1,y,19.15),(s*17.5,y,19.12),.26,GRAPHITE[0],sides=6)
        # Rear lamp is a red ring around a recessed dark vent. Air escapes through its center.
        x=s*14.3
        m.cylinder((x,-42.7,11.7),3.47,3.45,1.22,"y",GRAPHITE,24)
        for i in range(24):
            face=[]
            for r,j in ((2.3,i),(3.04,i),(3.04,i+1),(2.3,i+1)):
                a=tau*j/24
                face.append((x+r*cos(a),-42.76,11.7+r*sin(a)))
            m.face(face,"#cd6a5b")
        m.cylinder((s*2.2,-43.1,11.6),1.6,1.6,1.25,"y",ALLOY,16)
        m.cylinder((s*2.2,-43.25,11.6),1.14,1.14,.25,"y",GRAPHITE[0],16)
        # The two tunnels finish against the rear crossmember immediately above the exhaust.
        m.face([(s*4.7,-42.1,14.9),(s*13.8,-41.9,14.8),(s*15,-37.1,17.2),
                (s*6.1,-37.7,16.1)],BLUE)
        m.face([(s*4.7,-42.24,14.9),(s*14.3,-42.25,14.7),(s*12.5,-42.25,9.1),
                (s*5.2,-42.25,9.2)],GRAPHITE[0])
        # A dark carbon wall leads the air beneath the inboard edge of each bridge.
        m.face([(s*11.6,-12.5,20.8),(s*14.6,-26,18.3),(s*14.7,-29.8,12.2),
                (s*12,-22.5,12.6),(s*10.8,-14.2,16.1)],GRAPHITE)
        # Solid lower rear bridge carries the diffuser, independent of the bridges above.
        m.face([(0,-40.5,8.3),(s*17,-40.5,8.7),(s*17,-42.1,7.5),(0,-42.4,7.2)],ORANGE)
        m.face([(0,-42.4,7.1),(s*16,-42.1,7.4),(s*15,-41.8,4.7),(0,-42.4,4.2)],GRAPHITE)
        # Hood extractors turn downward toward the central stripe.
        body.inlay(m,[(s*.22,28.8),(s*.25,23.5),(s*.55,22.5),
                      (s*.55,26.5),(s*.41,29)],GRAPHITE[0],.72)
        pts=[body.at(s*u,y,.8) for u,y in ((.60,35.9),(.73,32.2),(.89,28.3))]
        for a,b in zip(pts,pts[1:]):
            tube(m,a,b,1.08,GRAPHITE[0])
            tube(m,(a[0],a[1]+.29,a[2]+.53),(b[0],b[1]+.29,b[2]+.53),.43,BULB,sides=8)
        tube(m,(s*17.9,4.5,14.3),(s*17.4,-4,10.2),.27,BLUE[0])
        tube(m,(s*17.4,-4,10.2),(s*17.3,-5,7.1),.27,BLUE[0])
        # The central stripe wraps the rounded nose and orange bumper corners.
        fascia=[(s*x,y,z) for x,y,z in ((0,42.55,9.55),(12,42.55,9.5),(17.4,38.4,10.3),
                                         (17.4,38.5,7.5),(12,42.6,7.9),(0,42.6,8))]
        m.face(fascia,ORANGE)
        m.face([(0,42.65,5),(s*12,42.65,5),(s*9.8,42.62,7.85),(0,42.62,7.85)],GRAPHITE[0])
        tube(m,(s*13.55,12.8,17),(s*18.9,11.7,19.25),.65,GRAPHITE)
        m.cylinder((s*19.1,10.55,19.6),1.68,2.02,2.2,"y",ORANGE,14)
    canopy=Skin((0,.59,.82,1),[(-15.7,6.8,23.1,22.7,21.9,20),(-9,10.2,26.1,25.9,24.8,18.8),
       (-3.1,12.6,26.8,26.6,25,17.7),(2.5,13.9,26.2,25.9,24.2,17.3),
       (9.6,14.4,22.9,22.8,21.4,17),(16.2,13.9,17.8,17.6,17.4,16.9)])
    m.part("#3f5661")
    for s in (-1,1):
        for a,b in zip(canopy.stations,canopy.stations[1:]):
            for i,(u,v) in enumerate(zip(canopy.lateral,canopy.lateral[1:])):
                roof=a[0]<2 and i<2
                m.face([canopy.at(s*u,a[0]),canopy.at(s*v,a[0]),canopy.at(s*v,b[0]),canopy.at(s*u,b[0])],BLUE if roof else GLASS)
    m.part()
    stripe(m,canopy,-15.7,2.5,3.15)
    for s in (-1,1):
        tube(m,canopy.at(s*.82,2.5,.2),canopy.at(s*.99,15,.4),.45,GRAPHITE)
        canopy.inlay(m,[(s*.22,8),(s*.41,8),(s*.47,9.6),(s*.19,9.6)],"#896b66",.72)
        canopy.inlay(m,[(s*.19,9.6),(s*.47,9.6),(s*.5,13.7),(s*.18,13.7)],"#856962",.72)
        # Uprights support the deployable rear airfoil on the outer rear fenders.
        tube(m,(s*12,-35.7,15.5),(s*12,-40.1,21.7),.88,GRAPHITE)
    canopy.inlay(m,[(-.78,4),(-.63,4),(-.39,9.3),(-.5,9.3)],"#a0b0b7",.7)
    m.part("#546e7c")
    m.box(-17.1,-43,21,34.2,4.6,1.45,BLUE)
    m.part()
    m.box(-3.15,-43.05,21.05,6.3,4.7,1.53,ORANGE)
    for x in (-17.3,16.7):
        m.box(x,-43.6,20.8,.65,5.5,2.3,BLUE)
    for y in (-32.1,-29.7,-27.3,-24.9,-22.5,-20.1):
        row=body.at(0,y,1)
        tube(m,(-2.4,y,row[2]),(2.4,y,row[2]),.62,GRAPHITE)
    return m


if __name__=="__main__":
    bake_car(HERE,"FordGTGen2",gt(),WHEELS,SPOKE,5,half_width=20,rear=-43.6,front=42.6,
             lamp=(15.1,32,14.6),door_y=2,speed=379,acceleration=540,brake=750,turn=137,
             lateral_settle_time=.17,inks={"#526d7c":BLUE,"#885a42":ORANGE,"#39434d":GLASS})
