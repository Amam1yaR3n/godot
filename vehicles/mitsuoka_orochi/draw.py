"""Orochi. Curving brows, a pinched waist and a crescent-shaped lower opening."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import AMBER, BULB, Model

LILAC=("#a48eaa","#c4acc6","#e2d1df")
SHADE=("#9e88a0","#baa1ba","#d4bed0")
PANE=("#38464b","#4d6063","#667a79")
TRIM=("#69616d","#9b929b","#d0c2bc")
DARK=("#323037","#49434a","#60575c")
WHEELS=(17.9,(-24.5,23.7),7.15,4.05)
SPOKE=((.16,-.50),(.40,-.41),(.64,-.53),(.76,-.36),(.65,-.16),(.48,-.01),
       (.68,.17),(.75,.33),(.67,.45),(.39,.27),(.15,.26))


def orochi():
    m=Model()
    hull=Skin((0,.43,.64,.83,1),[(-41,11.4,13.4,13.6,13.4,13,11),
        (-39.4,15.2,15.2,15.7,15.6,15.3,12.7),(-35.5,18.4,16.4,17.5,17.4,17.2,14.3),
        (-29.2,19.5,17.6,18.3,19.3,19.9,15.9),(-23,19.7,18,18.2,19.4,20.3,16.3),
        (-16,18.7,18.7,18.1,18.6,18.4,14.7),(-8,17,17.3,16.9,16.4,15.8,13.4),
        (2,16.9,16.9,16.7,16.2,15.4,13.1),(11,18.0,16.6,16.0,16.7,17.2,14.3),
        (19.5,19.55,15.3,15.3,17.3,19,15.8),(24.5,19.95,14.45,14.5,16.9,19.2,16.2),
        (30.5,19.4,13.2,13.2,15,17.2,15.0),(36.2,18,11.7,11.6,13.1,14.5,12.9),
        (39.4,16,10.9,10.9,11.7,12,11.1),(41.5,12.6,10.7,10.4,10.5,10.4,9.1),
        (42.3,8,10.6,10.4,10.1,9.8,8.8)])
    hull.draw(m,(LILAC,LILAC,LILAC,LILAC),SHADE,SHADE)
    cabin=Skin((0,.58,.8,1),[(-24.1,7,19.1,19.1,18.6,18.3),(-19,9.9,22.3,22.1,21,18.9),
         (-13.8,12.7,25.4,25.0,23.5,18.4),(-8.2,13.8,27.8,27,24.9,17.6),
         (-1.1,14.1,28.2,27.4,25.3,17.2),(3.7,14.0,27.4,26.7,24.8,16.9),
         (9,13.7,24.9,24.2,22.6,17.0),(13.9,12.7,20.9,20.6,19.8,17.0),
         (16.6,10.6,17.6,17.4,17.1,16.7)])
    for s in (-1,1):
        for a,b in zip(cabin.stations,cabin.stations[1:]):
            for i,(u,v) in enumerate(zip(cabin.lateral,cabin.lateral[1:])):
                glass=a[0]>=3.7 or (i==2 and -13.8<=a[0])
                m.face([cabin.at(s*u,a[0]),cabin.at(s*v,a[0]),cabin.at(s*v,b[0]),cabin.at(s*u,b[0])],PANE if glass else LILAC)
        # Bright inner windshield bead follows the panoramic curve into the front cowl.
        curve=[cabin.at(s*u,y,.45) for u,y in ((0,3.7),(.58,3.7),(.8,4.4),(.91,7.6),
              (.96,11.6),(.96,14.2),(.81,15.8),(.55,16.6),(0,16.6))]
        for a,b in zip(curve,curve[1:]):
            tube(m,a,b,.42,TRIM)
        for a,b,lo,hi in ((7.6,9,.26,.45),(9,12.9,.19,.49),(12.9,14.1,.2,.5)):
            cabin.inlay(m,[(s*lo,a),(s*hi,a),(s*hi,b),(s*lo,b)],"#8b7366",.73)
        # The sweeping bonnet seam draws away from the brow and curls inward at the nose.
        edges=[hull.at(s*u,y,.42) for u,y in ((.69,13.6),(.60,17),(.58,21),(.60,25),
               (.59,29),(.54,32.6),(.46,36.6),(.33,39.4),(0,40.1))]
        for a,b in zip(edges,edges[1:]):
            tube(m,a,b,.28,SHADE[0],sides=6)
        # The fender highlight sweeps forward on the crown and curls inward toward the eye.
        for a,b in zip(((.87,19),(.86,23),(.84,26.4),(.79,29.7)),((.86,23),(.84,26.4),(.79,29.7),(.72,32.3))):
            u,y=a;v,k=b
            hull.inlay(m,[(s*u,y),(s*(u+.038),y),(s*(v+.036),k),(s*v,k)],"#e9dbe3",.52)
        spine=[hull.at(s*u,y,.40) for u,y in ((.31,-38),(.46,-35),(.48,-31.4),(.45,-26),(.41,-23))]
        for a,b in zip(spine,spine[1:]):
            tube(m,a,b,.25,SHADE[0],sides=6)
        # A narrow crescent is carried on a tapered piece of the fender, with individual pupils.
        profile=[(7.0,11.3),(8.8,12.1),(11,13.9),(13.2,15.8),(15.4,16.4),
                 (17.6,16.4),(18.45,16.8),(17.6,15.6),(15.8,14.2),(13.3,13.7),
                 (11,13.1),(9.2,11.9)]
        def eye(x,z,d=0):
            return s*x,43-.48*(x-8)-.45*(z-11)+d,z
        ring=[eye(x,z) for x,z in profile]
        m.solid([(x-s*.2,y-3.5,z+.48) for x,y,z in ring],ring,LILAC)
        m.face([(x,y+.10,z) for x,y,z in ring],DARK[0])
        for x,z,r,mat in ((11.7,13.65,.59,BULB),(14.1,15,.72,BULB),(16.5,15.65,.44,AMBER)):
            m.face([eye(x+r*cos(i*tau/14),z+r*sin(i*tau/14),.34) for i in range(14)],mat)
        for axle in WHEELS[1]:
            arch(m,s,19.92,axle,7.15,.5,SHADE)
        # Blade-shaped side hollow sweeps rearward under the door.
        side=[(s*x,y,z) for x,y,z in ((18.5,-16.3,9.6),(18.4,-13,10.6),(17.7,-8,9.7),
             (17.0,-3.4,8.3),(17.45,-10,8),(18.5,-15.6,7.5))]
        m.face(side,DARK[1])
        outline=[(s*x,y,z) for x,y,z in ((17.4,-8.8,15.5),(17.5,-9.8,13.1),
                 (17.2,-8.5,10.6),(17,0,9.1),(17.6,8.5,9.9),(18,10.3,13.5))]
        for a,b in zip(outline,outline[1:]):
            tube(m,a,b,.24,SHADE[0],sides=6)
        tube(m,(s*13.8,9.6,17.2),(s*18.7,8.3,20.1),.61,SHADE)
        m.cylinder((s*18.9,7.65,20.65),1.68,1.89,2.0,"y",LILAC,16)
        for y in (-34,-32,-30,-28.1):
            tube(m,hull.at(s*.43,y,.63),hull.at(s*.65,y+.45,.63),.37,DARK[1],sides=6)
        tail=[(s*x,y,z) for x,y,z in ((7.8,-40.95,13.1),(12.2,-40.75,13.5),
                    (15.4,-39.7,14.2),(17.2,-38.2,15.3))]
        for a,b in zip(tail,tail[1:]):
            tube(m,a,b,.81,DARK)
            tube(m,(a[0],a[1]-.44,a[2]+.28),(b[0],b[1]-.44,b[2]+.28),.46,"#be6a69")
        m.cylinder((s*8.2,-41.5,6.35),1.3,1.3,1.1,"y",ALLOY,18)
        m.cylinder((s*8.2,-41.64,6.35),.91,.91,.3,"y",DARK[0],18)
    m.face([(-7.7,-41.14,8.5),(7.7,-41.14,8.5),(6.5,-41.22,5.8),(-6.5,-41.22,5.8)],DARK[1])
    m.box(-1.5,-41.32,5.25,3,.26,.64,"#b76969")
    cabin.inlay(m,[(-.71,5.5),(-.53,5.2),(-.36,9.2),(-.49,10.7)],"#92a5a3",.83)
    # The lower grille rises at both corners. Its curved lip is part of the painted bumper.
    grille=[(-14,7.7),(-12.2,8.1),(-8.5,8.2),(-3.5,7.7),(0,7.65),
       (3.5,7.7),(8.5,8.2),(12.2,8.1),(14,7.7),(11.6,6.2),(7.6,5.3),
       (0,4.8),(-7.6,5.3),(-11.6,6.2)]
    def mouth(x,z):
        return x,43.45-.009*x*x,z
    points=[mouth(x,z) for x,z in grille]
    # Subdivide strips at the changing curvature instead of spanning the whole grille with a plane.
    for i in range(-13,14):
        top=7.65+.56*sin(min(1,abs(i)/13)*2.05)**2
        low=4.88+.0127*i*i
        m.face([mouth(i,low),mouth(i+1,low+.03*i),mouth(i+1,top),mouth(i,top)],DARK[0])
    for a,b in zip(points[8:],points[9:]+points[:1]):
        tube(m,a,b,.4,LILAC)
    return m


if __name__=="__main__":
    bake_car(HERE,"MitsuokaOrochi",orochi(),WHEELS,SPOKE,5,metal=ALLOY,
             half_width=20,rear=-41.7,front=43.6,lamp=(13.4,38.7,14.5),door_y=2,
             speed=289,acceleration=447,brake=647,turn=146,lateral_settle_time=.23,
             inks={"#79667a":LILAC+SHADE,"#394648":PANE})
