"""Bacalar barchetta with twin body-colour cowls, quilted seats and diamond radiator mesh."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import arch, bake_car, tube
from vehicle_art import BULB, Model
from driver_art import bake_rider, wheel_holds, write_steering_scene

GOLD=("#bb8a3f","#dda947","#f1c768")
DECK=("#46424a","#5b555f","#736b72")
LEATHER=("#302e35","#454149","#56515b")
METAL=("#838087","#b8b5af","#e6ddcd")
WHEELS=(18.2,(-26,27.4),7.75,4.25)
SPOKE=((.16,-.33),(.40,-.22),(.72,-.19),(.76,.04),(.48,.05),(.18,.17))
STEERING=(7.1,5.1,19.6)
INKS={"#806338":GOLD,"#464047":DECK,"#353139":LEATHER}


def bacalar():
    m=Model()
    hull=Skin((0,.49,.77,1),[(-44.3,14.8,16.1,16.1,15.7,13.3),
        (-41.4,18.0,17.9,17.9,17.5,15.3),(-33,19.6,19.1,19.4,19.7,16.5),
        (-26,20.0,19.4,19.8,20.4,17.6),(-18.4,19.1,19.1,19.4,19.5,16.4),
        (-14.4,18.6,18.1,18.4,19.2,16.1),(-11.2,18.2,11.7,11.7,18.2,15.9),
        (3.2,18.15,11.8,11.8,18,15.8),(7.7,18.4,18.3,18.8,19.0,16.1),
        (16,18.9,19.1,19.1,19.3,16.8),(27.3,19.8,18.5,18.8,19.3,17.2),
        (35.7,19.4,17.4,17.7,18.1,15.8),(41.2,18.1,15.9,16.1,16.3,14.6),
        (44.2,15.6,14.7,15.1,15.2,13.7),(45.2,11.8,14.4,14.6,14.5,13.3)])
    hull.draw(m,(GOLD,GOLD,GOLD),GOLD,GOLD)
    m.box(-12.8,-11.5,11.7,25.6,16.4,.55,LEATHER)
    mantle=Skin((0,.67,1),[(-42,10,17.8,17.8,17.5),(-37.6,14.6,19,19.1,18.7),
             (-27.4,16.1,20.1,20.3,20.1),(-18.7,15.5,19.9,19.9,19.7),
             (-14,14.8,19.1,19.4,19.2)])
    m.part("#524a51")
    mantle.draw(m,(DECK,DECK))
    m.part()
    for s in (-1,1):
        cx=s*7.3
        # Each cowling has its own shoulder, root seam and tapered trailing tip.
        fair=Skin((0,.58,1),[(-37.9,1.6,19.85,19.8,19.45),(-34.2,3.0,21.7,21.4,19.9),
                   (-27,4.2,24.8,24.1,20.2),(-20,4.63,26.5,26,20.1),
                   (-15.3,4.7,27.0,26.5,19.4),(-13.6,4.2,25.7,25.4,19.2)])
        unit=Model()
        unit.part("#90733e")
        fair.draw(unit,(GOLD,GOLD))
        face=[fair.at(u,-13.6) for u in (-1,-.58,0,.58,1)]
        unit.face(face+[(4.2,-13.6,16.9),(-4.2,-13.6,16.9)],LEATHER)
        m.append(unit,(1,0),(cx,0,0))
        m.part("#343038")
        m.box(cx-4.6,-8.8,12.2,9.2,11,2.0,LEATHER)
        lower=[(cx+x,y,13) for x,y in ((-4.7,-8.6),(4.7,-8.6),(4.7,-5.6),(-4.7,-5.6))]
        upper=[(cx+x,y,22.2) for x,y in ((-3.8,-12),(3.8,-12),(3.8,-9.2),(-3.8,-9.2))]
        m.solid(lower,upper,LEATHER)
        m.box(cx-2.72,-12.4,21.3,5.44,2.95,3.8,LEATHER)
        m.part()
        # Stitched lozenges lie on the rake of the backrest, below its head cushion.
        def stitch(x,z):
            return cx+x,-5.52-(z-13)*3.6/9.2,z
        for z in (16.5,19):
            for x in (-2,0,2):
                diamond=[stitch(x+u,z+v) for u,v in ((0,-1.2),(1,0),(0,1.2),(-1,0))]
                for a,b in zip(diamond,diamond[1:]+diamond[:1]):
                    tube(m,a,b,.155,"#6d656a",sides=5)
        for axle in WHEELS[1]:
            arch(m,s,20.35,axle,7.75,.51,GOLD)
        tube(m,(s*18.95,11.4,12.3),(s*19.19,17.1,12.3),.55,METAL)
        door=[(s*x,y,z) for x,y,z in ((18.8,-13.1,16.5),(18.4,-11.8,10.4),
                    (18.3,-8.7,8.3),(18.5,6.5,8.4),(18.5,8.4,9.5))]
        for a,b in zip(door,door[1:]):
            tube(m,a,b,.25,GOLD[0],sides=6)
        tube(m,(s*18.5,-8.2,15),(s*18.5,-5.5,15),.40,GOLD[2])
        tube(m,(s*15,6.8,18),(s*20.1,5.1,20.7),.65,LEATHER)
        m.cylinder((s*20.2,4.4,21),1.79,2.04,2.1,"y",GOLD,14)
        # Large single-round lamp and separate swept wing run outboard from the radiator.
        x=12.55*s
        m.cylinder((x,42.8,14.3),2.85,2.7,2.7,"y",GOLD,20)
        m.cylinder((x,45.48,14.3),2.48,2.48,.38,"y",METAL,20)
        m.cylinder((x,45.9,14.3),2,2,.22,"y",LEATHER[1],20)
        for z in (13.65,15):
            tube(m,(x-.82,46.16,z),(x+.82,46.16,z),.38,BULB,sides=8)
        ends=[(s*14.7,44.9,14.25),(s*16.5,43.9,14.7),(s*18.3,41.5,15.7)]
        for a,b in zip(ends,ends[1:]):
            tube(m,a,b,.67,LEATHER)
            tube(m,(a[0],a[1]+.25,a[2]+.35),(b[0],b[1]+.25,b[2]+.35),.35,BULB,sides=8)
        line=[hull.at(s*u,y,.36) for u,y in ((.80,8.6),(.74,17.2),(.67,27.6),(.59,35.7),(.51,43.1))]
        for a,b in zip(line,line[1:]):
            tube(m,a,b,.28,GOLD[0],sides=6)
        tail=[(s*x,y,z) for x,y,z in ((6.9,-44.7,14.8),(11.3,-44.65,14.6),(14.2,-44.2,15.1),(17.4,-41.9,16.0))]
        for a,b in zip(tail,tail[1:]):
            tube(m,a,b,.75,LEATHER)
            tube(m,(a[0],a[1]-.33,a[2]+.27),(b[0],b[1]-.33,b[2]+.27),.40,"#c4665c")
        # Shallow, horizontal oval tailpipe surrounds within the dark rear valance.
        for rx,rz,y,mat in ((2.36,1.22,-44.68,METAL[1]),(1.78,.76,-44.84,LEATHER[0])):
            m.face([(s*12.0+rx*cos(i*tau/18),y,6.7+rz*sin(i*tau/18)) for i in range(18)],mat)
    m.box(-15.1,-44.5,4.9,30.2,.6,3.8,DECK)
    m.box(-1.45,-11.6,12.3,2.9,17.5,3.8,DECK)
    low=[(-15,6.9,18.5),(-12.8,9.7,18.4),(12.8,9.7,18.4),(15,6.9,18.5)]
    high=[(-14.0,1.8,26.3),(-12.0,3.3,26.9),(12,3.3,26.9),(14,1.8,26.3)]
    for a,b,c,d in zip(low,low[1:],high,high[1:]):
        def middle(lo,hi):
            return tuple(x+.48*(y-x) for x,y in zip(lo,hi))
        m.face([a,b,middle(b,d),middle(a,c)],"#74848e")
        tube(m,a,b,.55,LEATHER)
        tube(m,c,d,.60,METAL)
    for i in (0,3):
        tube(m,low[i],high[i],.72,METAL)
    cx,cy,cz=STEERING
    ring=[(cx+3.0*cos(i*tau/16),cy+.45*sin(i*tau/16),cz+3.0*sin(i*tau/16)) for i in range(16)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        tube(m,a,b,.46,LEATHER)
    for i in (0,8,12):
        tube(m,STEERING,ring[i],.28,METAL)
    # Clip the diagonal mesh to the radiator's curved, tapered lower corners.
    grille=[(-8.7,14.3),(8.7,14.3),(9.7,13.3),(9.2,11),(7.8,7.1),(-7.8,7.1),(-9.2,11),(-9.7,13.3)]
    front=[(x,45.9,z) for x,z in grille]
    m.face(front,LEATHER[0])
    for a,b in zip(front,front[1:]+front[:1]):
        tube(m,a,b,.38,METAL)
    for slope in (-.72,.72):
        for step in range(-6,7):
            offset=10.6+step*2.4
            hits=[]
            for (x,z),(u,v) in zip(grille,grille[1:]+grille[:1]):
                da,db=z-slope*x-offset,v-slope*u-offset
                if da*db<0:
                    t=da/(da-db)
                    hits.append((x+t*(u-x),46.03,z+t*(v-z)))
            if len(hits)==2:
                tube(m,*hits,.17,"#69656a",sides=6)
    tube(m,(0,46.13,7.3),(0,46.13,14.2),.20,METAL)
    for s in (-1,1):
        tube(m,(0,45.3,15.45),(s*2.0,45.1,15.8),.34,METAL)
    return m


if __name__=="__main__":
    car=bacalar()
    bake_car(HERE,"BentleyBacalar",car,WHEELS,SPOKE,8,hub=.26,half_width=20.4,rear=-44.9,front=46.3,
             lamp=(13.4,45.6,14.4),door_y=0,speed=337,acceleration=478,brake=676,turn=127,
             lateral_settle_time=.24,inks=INKS,driver_scene="BacalarDriver.tscn")
    holds=[wheel_holds(STEERING,3.0,.45,3.0,a) for a in (0,-28,28)]
    bake_rider(HERE,car,INKS,seat=(7.3,-3.4,13.9),poses=[(-12,0)]*3,hand_poses=holds,
               torso_height=9.8,body_scale=.78,half_width=44)
    write_steering_scene(HERE,"BacalarDriver",holds,body_scale=.78)
