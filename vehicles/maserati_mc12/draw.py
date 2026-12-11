"""MC12 Stradale in pearl and blue, with its long tail and overhead intake."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import BULB, Model

PEARL=("#bbb3a5","#e0d8c8","#f3ecdf")
NAVY=("#343e58","#445572","#627390")
GLASS=("#353e4c","#4b5563","#656f7b")
MESH=("#32353b","#44484e","#595d65")
WHEELS=(18.65,(-28,27),7.45,4.2)
SPOKE=((.12,-.35),(.67,-.14),(.75,-.14),(.73,.02),(.23,.10))


def mc12():
    m=Model()
    hull=Skin((0,.49,.78,1),[
        (-48.4,15.3,14.3,14.3,14.2,12.7),(-46,18.1,16.1,16.2,16.3,14),
        (-40.2,19.9,17.2,17.6,18.3,15.4),(-29,20.2,19.1,19.3,20,17.1),
        (-20,19.4,19.7,19.6,19.1,16.1),(-9,18.1,18.4,18,17.3,14.8),
        (2,17.9,17.1,16.9,16,14.5),(14.5,18.5,17,17.3,17.7,15.2),
        (25.2,19.8,14.9,15.5,17.4,15.4),(32.4,19.5,13.1,14,15.7,13.4),
        (39,18,11.1,11.8,13.4,11.3),(43.8,14.6,9.7,10,10.7,9.3),
        (46.1,10.3,9.2,9.3,9.7,8.9)])
    hull.draw(m,(PEARL,PEARL,PEARL))
    for s in (-1,1):
        for a,b in zip(hull.stations,hull.stations[1:]):
            top,end=hull.at(s,a[0]),hull.at(s,b[0])
            def shoulder(p):
                x,y,z=p
                return x-.20*s,y,8.1+max(0,abs(y)-32)*.10
            low,far=shoulder(top),shoulder(end)
            m.face([top,end,far,low],PEARL)
            m.face([low,far,(far[0]-.8*s,far[1],4.5),(low[0]-.8*s,low[1],4.5)],NAVY)
        for axle in WHEELS[1]:
            arch(m,s,20.43,axle,7.45,.52,PEARL)
        m.face([(s*18.55,-12.5,16.6),(s*18.3,-8.5,16.3),(s*18.25,-9.8,8.2),
                (s*18.6,-12,9.5)],MESH[0])
        tube(m,(s*18.25,-6.8,14.5),(s*18.18,-4.2,14.5),.32,"#9c988f",sides=8)
        door=[(s*x,y,z) for x,y,z in ((18.1,-6.6,16.6),(18.1,-6.1,11.3),
             (18.15,-3.9,9.2),(18.4,10.5,9.4),(18.6,12.7,11.2))]
        for a,b in zip(door,door[1:]):
            tube(m,a,b,.22,"#aba499",sides=6)
        # In each enclosed teardrop headlamp the bigger projector sits outboard.
        def optic(u,v,lift=0):
            return (s*(14.0+u+v*.18),36.9+v,15.1-.43*v+.04*u+lift)
        shape=[(-2.5,2.8),(-2.9,1),(-2.65,-1.3),(-1.7,-2.9),(.15,-3.5),(1.8,-2.9),
               (2.4,-1.7),(2.3,.7),(1.2,2.2),(-.7,3.1)]
        m.face([optic(u,v) for u,v in shape],MESH[0])
        for u,v,r,mat in ((.82,-.95,1.04,BULB),(-1.19,1.19,.70,BULB),(1.01,-2.42,.5,"#d2955b")):
            for frac,lift,ink in ((1.16,.23,ALLOY[0]),(.82,.45,mat)):
                m.face([optic(u+frac*r*cos(i*tau/16),v+frac*r*sin(i*tau/16),lift) for i in range(16)],ink)
        for y in (23.6,26.1,28.6,-28,-31,-34,-37):
            u,v=(.38,.59) if y>0 else (.34,.60)
            tube(m,hull.at(s*u,y,.68),hull.at(s*v,y+.4,.68),.37,MESH[0],sides=8)
        lines=[hull.at(s*u,y,.32) for u,y in ((.70,16),(.64,23),(.54,30),(.39,39),(.26,43.5))]
        for a,b in zip(lines,lines[1:]):
            tube(m,a,b,.27,"#b8b1a6",sides=6)
        tube(m,(s*14,11.1,18.2),(s*19.8,10.4,20.3),.63,MESH)
        m.cylinder((s*19.8,9.5,20.4),1.86,1.98,1.9,"y",PEARL,16)
        # Wing uprights are separate from the engine cover and vent banks.
        strut=[(s*x,y,z) for x,y,z in ((11.7,-44.9,15.5),(11.7,-41,15.5),
                                        (11.7,-42.6,24.1),(11.7,-44.7,24.1))]
        m.solid(strut,[(x+s*.92,y,z) for x,y,z in strut],NAVY)
    deck=Skin((0,.63,.85,1),[(-29.6,6.4,20.3,20.2,19.8,19.4),
        (-19,11,24.4,24,22.5,19.2),(-10.4,13,26.9,26.3,24.4,18.2),
        (-1.5,14,27.0,26.5,24.2,17.6),(4.8,14.4,26,25.6,23.2,17.3),
        (12.4,14.5,21.3,21.1,19.6,17.2),(16.6,13.1,17.6,17.6,17.3,17.1)])
    for s in (-1,1):
        for a,b in zip(deck.stations,deck.stations[1:]):
            for i,(u,v) in enumerate(zip(deck.lateral,deck.lateral[1:])):
                window=a[0]>=4.8 or (i==2 and -19<=a[0]<4.8)
                m.face([deck.at(s*u,a[0]),deck.at(s*v,a[0]),deck.at(s*v,b[0]),deck.at(s*u,b[0])],GLASS if window else PEARL)
        tube(m,deck.at(s*.85,4.8,.4),deck.at(s*.99,14,.5),.51,MESH)
        tube(m,deck.at(0,4.8,.24),deck.at(s*.83,4.8,.24),.36,MESH)
        deck.inlay(m,[(s*.2,8),(s*.42,8),(s*.48,11),(s*.19,11)],"#60687b",.76)
        deck.inlay(m,[(s*.19,11),(s*.48,11),(s*.49,13),(s*.18,13)],"#59637a",.77)
    deck.inlay(m,[(-.77,6),(-.62,6),(-.37,11.8),(-.50,11.9)],"#a6b4bb",.7)
    scoop=Skin((0,.65,1),[(-32,1.4,19.4,19.3,19.2),(-22,2.27,24.3,23.9,22.1),
                 (-13,2.95,28.5,28.1,26.2),(-6,3.15,29.4,29.1,26.5)])
    m.part("#938c82")
    scoop.draw(m,(PEARL,PEARL))
    m.part()
    m.face([(-2.65,-5.95,26.8),(2.65,-5.95,26.8),(2.4,-5.95,28.8),(-2.4,-5.95,28.8)],MESH[0])
    # Straight navy airfoil with a slim upper highlight and deeper end plates.
    m.part("#374159")
    m.box(-19.1,-46,23.6,38.2,4.15,1.36,NAVY)
    for x in (-19.4,18.8):
        m.box(x,-46.7,22.7,.7,5.65,3.1,NAVY)
    m.part()
    m.box(-15.3,-48.7,6.8,30.6,.9,6.8,NAVY)
    m.box(-8.7,-48.86,10.4,17.4,.28,2.9,MESH[0])
    for x in (-.68,0,.68):
        tube(m,(0,-49,10.9),(x,-49,12.8),.18,ALLOY[2],sides=6)
    for x in (-11.1,-3.7,3.7,11.1):
        m.box(x-.22,-49.1,4.2,.44,2,2.9,MESH)
    for s in (-1,1):
        for x in (11.4,14.4):
            m.cylinder((s*x,-49.25,11.6),1.46,1.46,1.3,"y",MESH,16)
            m.cylinder((s*x,-49.4,11.6),1.08,1.08,.4,"y","#be635b",16)
        m.cylinder((s*7.5,-49.4,5.85),1.3,1.3,1.6,"y",ALLOY,16)
        m.cylinder((s*7.5,-49.6,5.85),.88,.88,.3,"y",MESH[0],16)
        m.face([(s*9.1,46.2,7.3),(s*14.5,43.9,8.2),(s*17.8,39.3,9.3),
                (s*16.4,42.2,5.0),(s*10,46.2,4.1)],NAVY)
    lip=[(-10.2,6),(-8.8,5),(8.8,5),(10.2,6),(10.7,7.8),(9.3,9.2),(-9.3,9.2),(-10.7,7.8)]
    m.face([(x,46.27,z) for x,z in lip],MESH[0])
    m.box(-10.4,45.5,4.15,20.8,1.12,.85,NAVY)
    # Tiny three-tined badge centered in the dark mouth.
    for x in (-.86,0,.86):
        tube(m,(0,46.42,6.1),(x,46.42,8.15),.23,ALLOY[2],sides=6)
    return m


if __name__=="__main__":
    bake_car(HERE,"MaseratiMC12",mc12(),WHEELS,SPOKE,9,half_width=20.6,rear=-49.6,front=46.7,
             lamp=(14.4,36.9,15.2),door_y=3,speed=366,acceleration=520,brake=736,turn=129,
             lateral_settle_time=.19,inks={"#837e76":PEARL,"#343f55":NAVY,"#39414b":GLASS})
