"""2018 Bumblebee in Beetle form. Each wing straddles its own wheel arch."""
from math import cos, pi, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from luxury_art import ALLOY, bake_car, body_sections, tube
from parked_vehicles import chain
from vehicle_art import BULB, STEEL, Model

HONEY = ("#ad742f","#df9d39","#f4be59")
WING = ("#b47a31","#eaaa43","#f7c666")
GLASS = ("#38484c","#5b7072","#879894")
SEAL = "#4b514d"
WHEELS = (13.85,(-23,23),6.6,4.45)
DISC = ((.18,-.6),(.52,-.42),(.68,-.35),(.69,.32),(.51,.4),(.18,.6))


def beetle():
    m = Model()
    body_sections(m,[
        (-34,5.5,9.4,9.3,9,8.5,6),(-31,9,14.8,14,12.3,10.2,6),
        (-25,11.7,18.9,18.3,16.3,11.5,6),(-16,13,19.3,19,17.9,14,5.8),
        (7,13.2,19.1,18.8,17.8,14.5,5.8),(14,12.7,18.9,18.3,16.8,13,6),
        (22,10.2,16.8,16,13.8,10.3,6),(29,7.7,12.5,12.1,11,9.2,6),
        (34,4.8,9,8.9,8.6,8.2,6)],(HONEY, HONEY, HONEY, HONEY, HONEY))
    # The roof rolls into the rear deck. Separate glazed areas follow its curvature.
    stations=[(-26,10.2,18,19.2),(-23,12.1,18.3,23),(-17.5,13.2,18.5,28.8),
              (-12,13.35,18.6,31.7),(-5,13.45,18.65,33),(1,13.3,18.7,32.6),
              (6,13.1,18.7,31.15),(10.3,12.8,18.6,26.2),(13.8,12.3,18.1,20.0)]
    bands=[(0,1),(.56,.97),(.77,.89),(.88,.73),(.97,.41),(1,0)]
    for s in (-1,1):
        def point(row,b):
            y,w,z,h=row
            return (s*w*b[0],y,z+(h-z)*b[1])
        for i,(a,b) in enumerate(zip(stations,stations[1:])):
            for j,(lo,hi) in enumerate(zip(bands,bands[1:])):
                pane=(i in (1,6,7) and j<3) or (2<=i<=5 and j>=3)
                m.face([point(a,lo),point(a,hi),point(b,hi),point(b,lo)],GLASS if pane else HONEY)
            if 2<=i<=5:
                for band in (bands[-1],bands[3]):
                    tube(m,point(a,band),point(b,band),.39,SEAL)
        for i in (1,2,6,8):
            chain(m,[point(stations[i],b) for b in bands[:4]],.48,SEAL)
        for i in (2,4,6):
            chain(m,[point(stations[i],b) for b in bands[3:]],.52,HONEY)
        for pair in ((1,2),(6,7,8)):
            chain(m,[point(stations[i],bands[3]) for i in pair],.47,HONEY)
        for axle in (-21,21):
            # A longitudinal arch follows the tire. The domed crown projects out from the tub.
            for i in range(16):
                def wing(angle):
                    dy,dz=cos(angle),sin(angle)
                    return [(s*x,axle+(r-1.3)*dy,8.35+(h-1.8)*dz) for x,r,h in
                        [(9,13.6,9),(12,13.85,11.95),(14.45,13.35,12.35),
                         (16.25,12.7,10.9),(16.8,11.9,9.7),(16.32,8.0,7.5)]]
                a,b=wing(i*pi/16),wing((i+1)*pi/16)
                for j in range(len(a)-1):
                    m.face([a[j],b[j],b[j+1],a[j+1]],WING if j<4 else HONEY)
        chain(m,[(s*13.1,-12.5,17.5),(s*13.45,-3,17.5),(s*13.4,8,17.4)],.37,STEEL)
        chain(m,[(s*13.35,-4.8,18.3),(s*13.45,-4.7,10),(s*13.5,-3.8,7.4),
                 (s*13.5,7,7.4),(s*13.2,9.6,12.5)],.32,"#ac7535")
        m.box(s*14.3-1.8,-12,5.5,3.6,24,1.4,SEAL)
        tube(m,(s*16.2,-11,6.3),(s*16.2,11,6.3),.4,ALLOY)
        tube(m,(s*13.5,-3.9,15.9),(s*13.5,-1.2,15.9),.59,ALLOY)
        tube(m,(s*12.9,8.3,20.0),(s*15,8.3,21.9),.42,STEEL)
        m.cylinder((s*15,7.8,21.9),1.3,1.25,.95,"y",ALLOY,14)
        for y,z,r,d,mat in [(29,13.2,3.37,1.8,WING),(30.8,14.9,2.99,.4,STEEL),
                              (31.2,15.28,2.52,.28,BULB)]:
            tube(m,(s*13.1,y,z),(s*13.1,y+d,z+d*.9),r,mat,sides=20)
        tube(m,(s*13.2,-30.8,12),(s*13.2,-31.8,12.4),1.75,"#9d5042",sides=16)
        for sign in (-1,1):
            chain(m,[(0,sign*34.6,9.1),(s*8.5,sign*34.4,9.3),
                     (s*12.9,sign*33.5,9.6),(s*15,sign*32,9.8)],1.05,ALLOY)
            m.box(s*7.8-.6,sign*34.4-.75,8.3,1.2,1.5,3.1,STEEL)
        for i in range(4):
            y=-25.8-i*1.15
            z=18.7-(abs(y)-25)*.72
            tube(m,(s*1,y,z+.12),(s*6.4,y+.23,z-.52),.32,"#986d39")
        chain(m,[(s*9.8,14,18.2),(s*8.2,22,16),(s*6.1,29,12.15),
                 (s*3.7,33,9.8)],.33,"#a47836")
    m.face([(-8.8,12.7,21.9),(-7.65,12.7,21.95),(-3.8,7.2,29.8),
            (-5.1,7.2,29.78)],"#91a19e")
    for x in (-5.5,5.5):
        tube(m,(x-2.9,13.55,19.85),(x+3.2,12.96,21.2),.35,SEAL)
    chain(m,[(0,14.5,19),(0,22,17),(0,29,12.8),(0,33.5,9.8)],.44,ALLOY)
    return m


if __name__ == "__main__":
    bake_car(HERE,"Bumblebee",beetle(),WHEELS,DISC,5,hub=.53,rim=.74,
             half_width=16.8,rear=-35.4,front=35.4,lamp=(13.1,31.5,15.5),door_y=1,
             speed=238,acceleration=322,brake=530,turn=147,
             inks={"#805a32":HONEY+WING,"#354449":GLASS})
