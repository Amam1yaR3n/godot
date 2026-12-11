"""Road Valkyrie with a central tub, four sculpted wheel pods and open aero tunnels."""
from math import sqrt
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import bake_car, tube
from vehicle_art import BULB, Model

GREEN=("#35554e","#4c7464","#799b81")
CARBON=("#2d3035","#42434a","#5a5960")
GLASS=("#38424f","#53606d","#707d86")
ACID="#c6c656"
SPIN=("#66696c","#898c8e","#a4a8a5")
WHEELS=(18.45,(-25.4,25.1),7.55,4.3)
SPOKE=((.13,-.25),(.45,-.13),(.75,-.23),(.76,-.09),(.49,.03),(.74,.14),(.73,.23),(.34,.09))


def wheel_pod(m,side,rows,headlamps):
    # Each transverse ring is independent of the tub. Gaps stay open above the suspension.
    rings=[]
    axle=WHEELS[1][1 if headlamps else 0]
    # The outer cheek cuts up over the tire, unlike the deep inboard tunnel wall.
    stations=set(row[0] for row in rows)
    stations.update(axle+dy for dy in (-8.2,-6,-3.5,0,3.5,6,8.2))
    for y in sorted(stations):
        a,b=next((a,b) for a,b in zip(rows,rows[1:]) if a[0]<=y<=b[0])
        t=(y-a[0])/(b[0]-a[0])
        c,w,top,flank,floor=(p+t*(q-p) for p,q in zip(a[1:],b[1:]))
        arch=7.55+sqrt(max(0,8.2**2-(y-axle)**2)) if abs(y-axle)<=8.2 else floor
        rings.append([(side*(c+x*w),y,z) for x,z in
                      [(-.94,floor),(-1,flank),(-.69,top-.6),(0,top),
                       (.68,top-.7),(1,max(flank,arch+.45)),(.94,max(floor,arch))]])
    m.part("#354e47")
    for a,b in zip(rings,rings[1:]):
        for i,mat in enumerate([CARBON,GREEN,GREEN,GREEN,GREEN,GREEN]):
            m.face([a[i],b[i],b[i+1],a[i+1]],mat)
        m.face([a[-1],b[-1],b[0],a[0]],CARBON)
    for end in (rings[0],rings[-1]):
        m.face(end,CARBON)
    m.part()
    if headlamps:
        # Vertical lens blade follows the outer pod down toward the splitter.
        def point(x,y):
            z=15.7-(y-31)*.69
            return side*x,y,z
        m.face([point(x,y) for x,y in ((15.6,32.3),(18.7,31.3),(18.1,37.5),(16.4,38.9))],CARBON[0])
        for y in (33.1,35.1,37.1):
            a,b=point(16.5,y),point(17.7,y-.28)
            tube(m,(a[0],a[1]+.22,a[2]+.36),(b[0],b[1]+.22,b[2]+.36),.41,BULB,sides=8)


def valkyrie():
    m=Model()
    tub=Skin((0,.57,.84,1),[
        (-41.4,3,12.1,11.9,11.7,10),(-34,5.5,17.9,17.5,16,12.5),
        (-23,7.5,21.2,20.7,18.4,13),(-11,10,22,21.3,19.6,14.7),
        (0,11.1,19.7,19.5,18.7,13.4),(9.5,10.6,18.1,17.9,17.2,12.1),
        (18.2,8.2,16.3,16,14.4,10.5),(28.7,4.7,12.5,12.1,11.5,8.3),
        (38.5,2.9,9.5,9.2,8.9,6.4),(42,1.8,7,6.9,6.6,5.4)])
    tub.draw(m,(GREEN,GREEN,GREEN),CARBON,CARBON)
    front=[(10.8,15.9,2.6,13.7,10.3,6),(17.4,16.3,4.55,16.3,12.2,5.8),
           (24.6,16.25,4.9,18.3,14,5.6),(30.5,16.6,4.6,16.8,12.2,5.3),
           (36.4,17.15,3.6,12.5,9.3,4.9),(40.1,17.5,1.55,8.9,7,4.4)]
    rear=[(-41.6,15.9,2.8,14.3,10.8,5.2),(-36.5,15.95,4.7,17.3,12.8,6),
          (-26.1,16.2,4.85,19.1,14.7,6),(-18,15.8,4.3,18.8,14,6.5),
          (-10.2,14.6,2.9,16.3,12.6,7),(-4.9,13.4,1.2,13.6,11.6,8)]
    for s in (-1,1):
        wheel_pod(m,s,front,True)
        wheel_pod(m,s,rear,False)
        # Curved tunnel roofs taper away before the nose; the roads remain visible through both throats.
        inner=[(s*x,y,z) for x,y,z in ((8.4,18,12),(12,13.9,13.8),(14.6,15,13.8),
               (12.1,25,10.1),(10.3,30.8,6.7),(8,32.5,5.8),(8.8,24,10))]
        m.face(inner,CARBON)
        for a,b in zip(inner[3:5],inner[4:6]):
            tube(m,a,b,.38,"#66666a")
        # Shoulder bridges share the rear pod and engine cover while the diffuser mouths stay open below.
        points=[(s*x,y,z) for x,y,z in ((4,-38.7,15.4),(7,-28,19.1),(9.2,-17.3,20.2),
                      (12,-14.9,16.9),(14.2,-19.1,17.5),(13.1,-29,17.2),(13.9,-38.7,16.4))]
        for i in range(1,len(points)-1):
            m.face([points[0],points[i],points[i+1]],CARBON)
        # Raised suspension bridges and the thin outer sill bound real apertures.
        for x,y,z,u,v,k in ((6.9,21,10.6,14.7,24,12),(8.8,16,11,15,15,13),
                            (7,-21,11.6,14,-24,14.5),(6,-30,13,14,-34,11.5)):
            tube(m,(s*x,y,z),(s*u,v,k),.75,CARBON,sides=6)
        guard=[(s*x,y,z) for x,y,z in ((15.8,-15,9.7),(16.1,-9,6.5),(16.8,6,6.1),(16.7,16.1,8.3))]
        for a,b in zip(guard,guard[1:]):
            tube(m,a,b,.81,CARBON)
        tube(m,(s*9,17.1,11.5),(s*14.6,17.7,13.3),.37,ACID)
        # Small splitter returns hook toward the pods, leaving open road behind the leading edge.
        blade=[(s*x,y,z) for x,y,z in ((.8,41.6,3.9),(7.7,41.6,4.1),(11,40,4.2),
                   (16.9,40.8,4.2),(20.2,35.3,4),(20.2,38.2,4.1),(17.8,43,3.7),(.8,43.6,3.6))]
        m.face(blade,CARBON)
        for a,b in zip(blade[5:],blade[6:]):
            tube(m,a,b,.31,ACID)
        for y in (-31.3,-28.9,-26.5,-24.1):
            tube(m,(s*15.2,y,19.0),(s*17.9,y,18.9),.32,CARBON[0],sides=6)
        # Low integrated trailing element is borne by the shoulders at either end.
        m.face([(s*2,-38.5,15.1),(s*13.8,-38.1,16.9),(s*17.3,-39.7,15.7),
                (s*16,-42.3,14.8),(s*3,-42.6,14.4),(0,-42.6,14.4),(0,-38.5,15.1)],CARBON)
        m.face([(s*16,-42.3,14.8),(s*3,-42.6,14.4),(s*3,-42.7,12.8),(s*16,-42.4,13.2)],CARBON[0])
        tube(m,(s*9.1,-42.72,13.7),(s*15.6,-42.51,14.1),.42,"#be706d")
        for x in (4.6,13.4):
            m.face([(s*x,-42.3,3.8),(s*x,-30,4.2),(s*x,-31.5,7.6),(s*x,-42,10.3)],CARBON)
    canopy=Skin((0,.63,.83,1),[(-19,4.4,23.4,23.2,22.3,20),
        (-12,8.1,26.4,26.1,24.5,18.8),(-5.5,10.4,27.8,27.4,25.7,18.6),
        (1.1,11.8,27.2,26.6,24.6,17.7),(7.7,11.6,24.9,24.3,22.5,17.5),
        (14.2,9.3,20.8,20.4,19.3,16.7),(18.5,4.2,17.7,17.5,17,16.2)])
    m.part("#373c42")
    canopy.draw(m,(GLASS,GLASS,GLASS))
    m.part()
    for s in (-1,1):
        for a,b in zip(canopy.stations[:3],canopy.stations[1:4]):
            for lo,hi in ((0,.63),(.63,.8)):
                m.face([canopy.at(s*lo,a[0],.5),canopy.at(s*hi,a[0],.5),
                        canopy.at(s*hi,b[0],.5),canopy.at(s*lo,b[0],.5)],GREEN)
        a,b=canopy.at(s*.79,1.1,.55),canopy.at(s*.97,11,.45)
        tube(m,a,b,.5,CARBON)
        tube(m,canopy.at(s*.80,-7,.45),canopy.at(s,-9,.4),.48,CARBON)
        canopy.inlay(m,[(s*.18,4.5),(s*.48,4.5),(s*.49,7.7),(s*.17,7.7)],"#565c62",.7)
        tube(m,canopy.at(s*.50,5,.8),canopy.at(s*.50,7.5,.8),.25,"#938d5f")
    canopy.inlay(m,[(-.73,8.1),(-.6,8.1),(-.40,12.0),(-.5,12.0)],"#95a2a8",.75)
    scoop=Skin((0,.67,1),[(-22,1.3,22.8,22.6,22),(-14,2.6,26.8,26.4,25),
        (-6,2.75,29.5,29.2,27.6),(-2,2.65,30.1,29.9,28)])
    scoop.draw(m,(GREEN,GREEN))
    m.box(-2.2,-2,28.1,4.4,.32,1.4,CARBON[0])
    m.cylinder((0,-43.3,12.1),1.8,2.1,2,"y","#898a87",16)
    m.cylinder((0,-43.5,12.1),1.27,1.27,.34,"y",CARBON[0],16)
    return m


if __name__=="__main__":
    bake_car(HERE,"AstonMartinValkyrie",valkyrie(),WHEELS,SPOKE,9,metal=SPIN,hub=.19,
             half_width=20.9,rear=-43.6,front=43.6,lamp=(17.2,34.6,13.5),door_y=0,
             speed=404,acceleration=590,brake=804,turn=143,lateral_settle_time=.15,
             inks={"#324a42":GREEN,"#343439":CARBON,"#39434b":GLASS})
