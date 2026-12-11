"""Roof-off 918 Spyder. The twin top-exit exhausts are inlays flush with the rear deck."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import BULB, Model
from driver_art import bake_rider, wheel_holds, write_steering_scene

SILVER=("#a6a4a8","#c8c5c8","#e4e1dc")
CARBON=("#303338","#43484b","#5a5b5c")
LEATHER=("#37393d","#4a4b4e","#5d5d60")
LIME="#b4c65a"
WHEELS=(17.85,(-24,25),7.25,4.1)
SPOKE=((.17,-.36),(.58,-.24),(.76,-.31),(.77,.06),(.54,.12),(.27,.28))
STEERING=(6.7,8.7,18.5)
INKS={"#77747a":SILVER,"#373a3c":CARBON,"#3b3b40":LEATHER}


def spyder():
    m=Model()
    # Drop the middle stations to cushion level, then raise independent door shoulders.
    hull=Skin((0,.53,.79,1),[(-41,13.5,14.2,14.2,13.9,11.8),(-38.5,17.4,16.1,16.1,16.7,13.6),
       (-30,19.3,17.6,17.7,18.9,15.4),(-23.2,19.4,18.6,18.6,19.2,15.8),
       (-16.4,18.3,18.5,18.6,18.4,14.8),(-11.8,17.7,10.5,10.5,16.9,14.3),
       (-4,17.25,10.4,10.4,16.6,13.5),(7.6,17.5,10.7,10.8,16.5,13.9),
       (12.1,18,15.7,15.7,17.1,14.4),(23.8,19.5,15.2,15.5,17.8,15.1),
       (31,19.2,13.7,14.2,16.1,13.6),(37.2,17.8,11.3,12,13.3,11.3),
       (40.7,14.6,10.2,10.4,11.1,9.6),(42.1,9.4,9.3,9.4,9.6,8.6)])
    hull.draw(m,(SILVER,SILVER,SILVER),SILVER,CARBON)
    m.box(-12.5,-12,10.45,25,20.8,.4,CARBON)
    # A dark perforated engine cover sits on the silver deck directly behind the seats.
    cover=Skin((0,.65,1),[(-37.4,6.8,16.65,16.65,16.55),(-32,9.1,17.8,17.8,17.65),
          (-24.6,9.8,18.9,18.9,18.75),(-18,9.6,19.13,19.13,19.03),
          (-15.7,8.5,19.1,19.1,19.0)])
    m.part("#4e5051")
    cover.draw(m,(CARBON,CARBON))
    m.part()
    for y in (-34,-31.5,-29,-26.5,-24,-21.5):
        for u in (-.26,0,.26):
            cover.oval(m,u,y,.056,.47,CARBON[0],.23)
    for s in (-1,1):
        # Two flat dark ovals and a one-pixel titanium lip; there is no extruded tube.
        cover.oval(m,s*.55,-22.8,.247,1.62,"#c0ad8e",.27)
        cover.oval(m,s*.55,-22.8,.194,1.05,"#1f2326",.32)
        # Headrest fairings flank the exhaust openings and descend toward the tail.
        fair=Skin((0,.65,1),[(-34,1.1,17.9,17.9,17.5),(-26,2.35,20.5,20.2,18.3),
             (-18,3.0,23.4,22.7,18.5),(-13.1,3.36,24.6,24.1,17.4)])
        part=Model()
        part.part("#88858a")
        fair.draw(part,(SILVER,SILVER))
        part.part()
        ring=[fair.at(u,-13.1) for u in (-1,-.65,0,.65,1)]
        part.face(ring+[(3.36,-13.1,16.6),(-3.36,-13.1,16.6)],CARBON)
        m.append(part,(1,0),(s*10,0,0))
        cx=s*6.6
        m.part("#37383b")
        m.box(cx-4.5,-7.2,10.9,9,12,1.7,LEATHER)
        base=[(cx+x,y,12) for x,y in ((-4.6,-6.8),(4.6,-6.8),(4.6,-3.6),(-4.6,-3.6))]
        top=[(cx+x,y,20.3) for x,y in ((-3.9,-9.5),(3.9,-9.5),(3.9,-7),(-3.9,-7))]
        m.solid(base,top,LEATHER)
        m.box(cx-2.65,-9.65,20,5.3,2.75,2.6,LEATHER)
        m.part()
        tube(m,(cx,-4.05,13),(cx,-6.99,20.05),.26,LIME,sides=6)
        for axle in WHEELS[1]:
            arch(m,s,19.74,axle,7.25,.54,SILVER)
        duct=[(s*x,y,z) for x,y,z in ((18.72,-16.2,16),(18.25,-11.5,15.1),
                    (17.94,-6.5,9.9),(18.22,-10.6,8.5),(18.65,-14.4,10.2))]
        m.face(duct,CARBON[0])
        tube(m,duct[-1],duct[-2],.33,LIME,sides=6)
        tube(m,(s*15,10.8,16.8),(s*19.8,9.4,19.1),.58,CARBON)
        m.cylinder((s*19.9,8.85,19.2),1.73,1.8,1.8,"y",SILVER,16)
        def lamp(u,v,d=0):
            return s*(14.35+u+v*.17),35.8+v,15.7-.46*v+.06*u+d
        # Four individual lens points in a rounded dark recess.
        rim=[lamp(2.9*cos(i*tau/20),3.43*sin(i*tau/20)) for i in range(20)]
        m.solid([(x*.99,y-.55,z-2.15) for x,y,z in rim],rim,SILVER)
        m.face([(x,y,z+.1) for x,y,z in rim],CARBON[0])
        for u in (-1.05,1.05):
            for v in (-1.13,1.13):
                m.face([lamp(u+.63*cos(i*tau/10),v+.65*sin(i*tau/10),.37) for i in range(10)],BULB)
        line=[hull.at(s*u,y,.32) for u,y in ((.68,13),(.64,23),(.61,31),(.54,36.5),(.38,39.3))]
        for a,b in zip(line,line[1:]):
            tube(m,a,b,.22,"#9b989d",sides=6)
        # Fine acid-green returns on the front side openings.
        inlet=[(s*x,y,z) for x,y,z in ((8,41.95,8.7),(13.5,40.9,9.25),
                     (17,38.5,9.8),(16.2,39.7,6.9),(12.2,41.6,6.2),(9.3,42,6.8))]
        m.face(inlet,CARBON[0])
        for a,b in zip(inlet[2:5],inlet[3:6]):
            tube(m,(a[0],a[1]+.14,a[2]),(b[0],b[1]+.14,b[2]),.29,LIME)
        lights=[(s*x,y,z) for x,y,z in ((7,-41.15,13.2),(13.1,-41.3,13.1),(16.8,-39.8,14.1))]
        for a,b in zip(lights,lights[1:]):
            tube(m,a,b,.83,CARBON)
            tube(m,(a[0],a[1]-.42,a[2]+.17),(b[0],b[1]-.42,b[2]+.17),.38,"#cf6e66")
    m.face([(-8.6,-40.9,4.7),(-6.3,-41.3,8.3),(6.3,-41.3,8.3),
            (8.6,-40.9,4.7)],CARBON[0])
    for x in (-5.7,0,5.7):
        m.box(x-.25,-41.46,4.35,.5,2.0,2.95,CARBON)

    m.box(-1.4,-10.7,11,2.8,17,3.9,CARBON)
    # Framed glass is clear above the low tinted panel so the seated driver remains visible.
    bottom=[(-14.5,10.7,16.5),(-11.8,13.6,16),(11.8,13.6,16),(14.5,10.7,16.5)]
    upper=[(-13.7,4.9,24.7),(-10.9,6.1,25.9),(10.9,6.1,25.9),(13.7,4.9,24.7)]
    for a,b,c,d in zip(bottom,bottom[1:],upper,upper[1:]):
        def tint(lo,hi):
            return tuple(x+(y-x)*.49 for x,y in zip(lo,hi))
        m.face([a,b,tint(b,d),tint(a,c)],"#729091")
        tube(m,a,b,.50,CARBON)
        tube(m,c,d,.58,SILVER)
    for i in (0,3):
        tube(m,bottom[i],upper[i],.65,SILVER)
    cx,cy,cz=STEERING
    rim=[(cx+2.85*cos(i*tau/16),cy+.5*sin(i*tau/16),cz+2.85*sin(i*tau/16)) for i in range(16)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        tube(m,a,b,.48,CARBON)
    for i in (0,8,12):
        tube(m,STEERING,rim[i],.28,ALLOY)
    return m


if __name__=="__main__":
    car=spyder()
    bake_car(HERE,"Porsche918Spyder",car,WHEELS,SPOKE,5,half_width=19.8,rear=-41.5,front=42.3,
             lamp=(14.3,35.8,15.6),door_y=1,speed=380,acceleration=568,brake=772,turn=140,
             lateral_settle_time=.17,inks=INKS,driver_scene="SpyderDriver.tscn")
    holds=[wheel_holds(STEERING,2.85,.5,2.85,a) for a in (0,-28,28)]
    bake_rider(HERE,car,INKS,seat=(6.6,-.8,12.6),poses=[(-12,0)]*3,hand_poses=holds,
               torso_height=9.5,body_scale=.77,half_width=44)
    write_steering_scene(HERE,"SpyderDriver",holds,body_scale=.77)
