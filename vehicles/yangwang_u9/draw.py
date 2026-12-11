"""Yangwang U9 electric coupe. Segmented headlamp brackets and a top-mounted rear wing."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import arch, bake_car, tube
from vehicle_art import BULB, Model

VIOLET=("#73548b","#966bb1","#bc91ce")
CARBON=("#2b2e37","#40424d","#555663")
PANE=("#36404d","#4b5666","#6a7482")
RED="#cd6e73"
WHEELS=(18.7,(-25.3,24.9),7.6,4.4)
SPOKE=((.12,-.35),(.39,-.32),(.69,-.46),(.76,-.32),(.55,-.11),
       (.73,.12),(.71,.30),(.40,.08),(.18,.16))


def u9():
    m=Model()
    shell=Skin((0,.51,.78,1),[(-43.4,14.2,14.4,14.3,13.8,12),(-41.1,18.2,16.8,16.6,16.3,14),
       (-35.1,20.2,18.2,19,19.7,16.4),(-25.2,20.4,19,20.1,20.6,16.9),
       (-17.1,19.55,19.1,19,19.5,15.6),(-7.5,18.2,17.8,17.9,17.1,14.2),
       (3.7,18.25,16.7,17.4,17,14.4),(15.8,19.3,17.1,16.9,18.2,15.7),
       (25.2,20.1,15.5,16,18.3,15.9),(33.6,19.95,12.9,13.5,15.9,13.3),
       (39.4,18.1,11.5,11.7,13.4,11.4),(42.4,14.9,10.4,10.6,10.9,9.8)])
    shell.draw(m,(VIOLET,VIOLET,VIOLET),VIOLET,CARBON)
    cabin=Skin((0,.60,.84,1),[(-35.1,6.8,19.1,19.0,18.9,18.5),
       (-23.9,12.1,23.9,23.6,22.1,19.2),(-14.3,14,26.6,26.3,24.2,18),
       (-5.1,14.9,28,27.6,25.4,17.6),(2.4,15.1,27.6,27.3,24.7,17.6),
       (7.4,15.2,26.6,26.1,23.1,17.4),(13.8,15.0,21.4,21.2,19.6,17.4),
       (17.4,13.5,17.8,17.6,17.5,17.3)])
    for s in (-1,1):
        for a,b in zip(cabin.stations,cabin.stations[1:]):
            for i,(u,v) in enumerate(zip(cabin.lateral,cabin.lateral[1:])):
                col=PANE if a[0]>=7.4 or (i==2 and -14.3<=a[0]) else CARBON
                m.face([cabin.at(s*u,a[0]),cabin.at(s*v,a[0]),cabin.at(s*v,b[0]),cabin.at(s*u,b[0])],col)
        # Flush rear glazing narrows below the swan-neck feet; the roof panel has a separate seam.
        for a,b,u,v in ((-31.6,-23.9,.48,.65),(-23.9,-16.1,.65,.70)):
            cabin.inlay(m,[(0,a),(s*u,a),(s*v,b),(0,b)],"#4a505c",.70)
        roof_edge=[cabin.at(s*u,y,.75) for u,y in ((.58,-15.3),(.61,-5.1),(.57,5.7),(0,5.9))]
        for a,b in zip(roof_edge,roof_edge[1:]):
            tube(m,a,b,.28,"#717079",sides=6)
        tube(m,cabin.at(s*.84,7.4,.4),cabin.at(s*.99,15.7,.42),.56,CARBON[0])
        tube(m,cabin.at(s*.64,-23.8,.46),cabin.at(s*.79,-5,.43),.22,CARBON[2])
        for y0,y1,lo,hi in ((9,10.4,.24,.40),(10.4,13.8,.19,.47),(13.8,15.2,.19,.49)):
            cabin.inlay(m,[(s*lo,y0),(s*hi,y0),(s*hi,y1),(s*lo,y1)],"#795964",.77)
        # The upper lamp runs across the hood, folds down the outer cheek and returns along the sill.
        def bezel(x,z,d=0):
            return s*x,44.8-.38*(x-8)-.42*(z-10)+d,z
        outline=[bezel(x,z) for x,z in ((6.6,11.7),(18.9,17.25),(19.15,14.6),(18.3,6.5),
                 (14.2,5.8),(10.5,6),(10.8,7.9),(15.8,8.9),(16.3,12.7),(8.2,10.8))]
        m.solid([(x-s*.5,y-4.6,z+.3) for x,y,z in outline],outline,VIOLET)
        m.face([(x,y+.06,z+.01) for x,y,z in outline],CARBON[0])
        # Short disconnected LEDs remain legible individually at the native scale.
        for a,b,n in [((8,11.8),(18.12,16.1),4),((18.12,16.1),(17.65,7.3),3),
                      ((17.65,7.3),(11.55,6.95),2)]:
            for j in range(n):
                def led(t):
                    return bezel(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.37)
                tube(m,led((j+.07)/n),led((j+.91)/n),.48,BULB,sides=8)
        line=[shell.at(s*u,y,.38) for u,y in ((.72,17.6),(.58,23.4),(.46,32.3),(.36,38.8))]
        for a,b in zip(line,line[1:]):
            tube(m,a,b,.32,VIOLET[0])
        for axle in WHEELS[1]:
            arch(m,s,20.5,axle,7.6,.61,VIOLET)
        for y in (-34,-31.7,-29.4,-27.1):
            shell.inlay(m,[(s*.64,y),(s*.84,y+.5),(s*.83,y+1.8),(s*.66,y+1.15)],CARBON[0],.78)
        side=[(s*x,y,z) for x,y,z in ((19.2,-15.9,16.5),(18.8,-11.6,14.3),
                                      (18.1,-5.4,8.7),(18.8,-15.1,6.9))]
        m.face(side,CARBON[0])
        tube(m,(s*18.0,-6.7,8.8),(s*18.3,12.6,7.1),.64,VIOLET[0])
        tube(m,(s*15,13.1,18.1),(s*20.1,11.9,20.2),.59,CARBON)
        m.cylinder((s*20.2,10.9,20.5),1.66,1.95,2.3,"y",VIOLET,14)
        # A hook rises ahead of the wing, curves over the leading edge and rests on its upper skin.
        hook=[(s*8.8,y,z) for y,z in ((-31.4,19.5),(-32.8,24.6),(-35.5,27.5),(-39.2,27.6),(-40.1,25.6))]
        for a,b in zip(hook,hook[1:]):
            tube(m,a,b,.95,CARBON)
        m.box(s*8.8-1.27,-32.8,18.5,2.54,2.7,1.7,CARBON)
        light=[(s*x,y,z) for x,y,z in ((1.7,-43.67,14.1),(8.1,-43.65,14.2),
               (14.7,-42.9,14.75),(17.5,-41.7,15.1),(18.7,-40.5,12.5))]
        for a,b in zip(light,light[1:]):
            tube(m,a,b,.92,CARBON)
            near=tuple(x+(v-x)*.08 for x,v in zip(a,b))
            end=tuple(x+(v-x)*.92 for x,v in zip(a,b))
            tube(m,(near[0],near[1]-.48,near[2]+.26),(end[0],end[1]-.48,end[2]+.26),.43,RED)
        m.face([(s*18,-42,7.7),(s*12,-43.7,8.4),(s*7.2,-44,6.9),(0,-44,6.2),
                (0,-43.8,3.7),(s*16,-42.3,4.3)],CARBON)
        for x in (5.5,13.3):
            m.box(s*x-.29,-44,3.2,.58,3.25,3.8,CARBON)
    cabin.inlay(m,[(-.77,8.8),(-.62,8.8),(-.43,13.1),(-.54,13.1)],"#99a9b5",.79)
    m.part("#34343a")
    m.box(-19,-43.1,24.6,38,5,1.3,CARBON)
    for x in (-19.2,18.55):
        m.box(x,-43.8,23.9,.65,6.15,3.1,CARBON)
    m.part()
    m.box(-8.7,42.42,5.5,17.4,.6,2.6,CARBON[0])
    return m


if __name__=="__main__":
    bake_car(HERE,"YangwangU9",u9(),WHEELS,SPOKE,6,metal="#83828c",half_width=20.6,
             rear=-44.1,front=45,lamp=(16.4,40.5,12.8),door_y=3,combustion=False,
             speed=394,acceleration=602,brake=759,turn=127,lateral_settle_time=.18,
             inks={"#5c486c":VIOLET,"#38373f":CARBON,"#3b454f":PANE})
