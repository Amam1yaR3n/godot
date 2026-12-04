"""1950s 300 SL Gullwing: domed greenhouse, twin power bulges and chrome fender eyebrows."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, STEEL, Model
from luxury_art import ALLOY, bake_car, body_sections, side_face, tube
from parked_vehicles import chain

SILVER = ("#89898a","#bab7ae","#d9d3c5")
FENDER = ("#95938f","#c5c0b4","#e5dfd2")
GLASS = ("#354c50","#607879","#829695")
SEAL = "#465452"
WHEELS = (16.2,(-26.2,25.6),7.45,4.3)
DISC = ((.15,-.6),(.56,-.34),(.61,-.35),(.68,-.48),(.68,.48),(.59,.35),(.52,.35),(.15,.62))


def roof(m):
    # Arched transverse slices. The windscreen wraps into the A-pillars.
    stations=[(-27,13.3,16.6,17.9),(-23,14.3,17.7,22.7),(-17,14.6,18,28.3),
              (-11,14.6,18.2,30.2),(-5,14.5,18.4,30.3),(.8,14.5,18.5,28.9),
              (6.5,14.3,18.4,23.3),(9.4,13.4,18.4,19.3)]
    bands=[(0,1),(.61,.98),(.79,.88),(.91,.6),(1,0)]
    for s in (-1,1):
        def vertex(row,band):
            y,w,z,h=row
            u,v=band
            return (s*w*u,y,z+(h-z)*v)
        for i,(a,b) in enumerate(zip(stations,stations[1:])):
            for j,(l,r) in enumerate(zip(bands,bands[1:])):
                screen = i in (0,1,5,6) and j < 3
                side_window = 2 <= i <= 4 and j >= 3
                mat = GLASS if screen or side_window else SILVER
                m.face([vertex(a,l),vertex(a,r),vertex(b,r),vertex(b,l)],mat)
            if 2 <= i <= 4:
                tube(m,vertex(a,bands[3]),vertex(b,bands[3]),.52,STEEL,sides=6)
                tube(m,vertex(a,bands[-1]),vertex(b,bands[-1]),.5,STEEL,sides=6)
        for i in (0,7):
            chain(m,[vertex(stations[i],p) for p in bands[:4]],.40,SEAL)
        for indices in ((0,1,2),(5,6,7)):
            chain(m,[vertex(stations[i],bands[3]) for i in indices],.42,SEAL)
        for i in (2,5):
            chain(m,[vertex(stations[i],p) for p in bands[:4]],.4,STEEL)
        tube(m,(s*14.5,-10.9,18.45),(s*13.3,-10.9,25.4),.34,STEEL)
        # Hinges beside the roof spine and the returning seam into each high door sill.
        chain(m,[(s*3.9,-16.1,28.95),(s*4.2,-11,30.27),(s*4.2,-5,30.52),
                 (s*4.7,-1.3,29.6),(s*9.9,.6,28.7),(s*12.4,.8,26.8)],.29,"#8e8b83")
        chain(m,[(s*14.9,-16.2,18.3),(s*17,-14,14.8),(s*17.3,-12,11.2),
                 (s*17.4,-10.2,10.5),(s*17.5,5.6,10.5),(s*17.3,7.2,12.2),
                 (s*16.8,7.7,17)],.33,"#8c8881")
        tube(m,(s*1.8,7.3,22.2),(s*9.8,7.5,21.45),.34,SEAL,sides=6)
    m.face([(-9,5.85,24.1),(-7.5,5.9,24.15),(-3,1.7,28.4),(-4.55,1.7,28.35)],"#a0aaa1")


def gullwing():
    m=Model()
    body_sections(m,[
        (-42,10.8,9.8,10.2,11.2,9.8,6),(-39,15.5,13.7,14.4,15.5,12.5,6),
        (-30,18.2,16,16.8,17.8,14.8,6),(-22,18.1,17.2,17.6,17.8,14.8,6),
        (-8,16.9,17.7,17.9,16.9,13.9,6),(8,17.3,18.4,18,16.9,14.4,6),
        (22,18.4,17.6,17.4,18.4,16,6),(31,18.3,15.3,16,18,15.2,6),
        (38,16.3,12.5,13,16,13.9,6),(42,11.7,10.5,10.5,11.8,9.5,6)],
        (SILVER,SILVER,FENDER,SILVER,SILVER))
    roof(m)
    for s in (-1,1):
        def face(vertices,mat):
            side_face(m,s,vertices,mat)
        # A raised lens-shaped pressing with a narrow, brighter crown.
        face([(3.1,9,18.7),(5.2,12,19.4),(5.1,21,18.9),(4,32,15.8),
              (3.2,36,13.9),(3.2,24,17.9)],FENDER)
        tube(m,(s*4.8,13,19.4),(s*4.1,30,16.7),.43,FENDER[2])
        for y in WHEELS[1]:
            chain(m,[(s*18.45,y-9.3,14.4),(s*18.6,y-4.8,16.3),
                     (s*18.7,y+1,17.1),(s*18.45,y+6.6,16),(s*17.9,y+9.8,14.6)],.77,FENDER)
        face([(17.9,7.6,15.7),(18.4,15.7,16),(18.6,14.9,9.4),(17.9,8.1,9.4)],SEAL)
        for z in (11.3,14.1):
            tube(m,(s*18.1,7.25,z),(s*18.65,15.5,z+.2),.48,STEEL)
        a,b=(s*13.8,36.6,15),(s*13.8,38.6,16.3)
        tube(m,a,b,3.05,STEEL,sides=20)
        tube(m,b,(s*13.8,39,16.6),2.47,BULB,sides=18)
        m.cylinder((s*14,39,10.8),.97,.97,.6,"y",AMBER)
        tube(m,(s*15,5.7,18.5),(s*17,6,21.5),.46,STEEL)
        m.cylinder((s*17,6,21.5),1.6,1.6,.9,"y",ALLOY,16)
        face([(10.3,-42.1,9.8),(14.2,-40.2,10.3),(14.1,-40.1,12.1),
              (10.3,-42.0,11.5)],"#ad615a")
        face([(10.6,-42.2,10.5),(12.6,-41.25,10.8),(12.6,-41.15,11.6),
              (10.6,-42.15,11.35)],"#d9876d")
        for y in (-41.4,41.9):
            tube(m,(s*15.6,y*.94,6.8),(s*10,y,6.2),.92,STEEL)
            tube(m,(s*10,y,6.2),(0,y,6.2),.92,STEEL)
            m.box(s*8.4-.5,y-.7,5.7,1.0,1.4,3.1,ALLOY)
    def oval(w,h,y,z,mat):
        m.face([(w*cos(i*tau/28),y,z+h*sin(i*tau/28)) for i in range(28)],mat)
    oval(10.8,3.95,41.95,10.6,ALLOY)
    oval(9.85,3.3,42.2,10.6,SEAL)
    tube(m,(-9.6,42.4,10.6),(9.6,42.4,10.6),.4,ALLOY,sides=6)
    oval(2.7,2.7,42.68,10.6,ALLOY)
    oval(2.1,2.1,42.82,10.6,SEAL)
    for i in range(3):
        angle=pi/2+i*tau/3
        tube(m,(0,43,10.6),(2.36*cos(angle),43,10.6+2.36*sin(angle)),.29,ALLOY,sides=6)
    return m


if __name__ == "__main__":
    bake_car(HERE,"Mercedes300SL",gullwing(),WHEELS,DISC,7,metal=FENDER,hub=.47,rim=.80,
             half_width=18.5,rear=-42,front=43,lamp=(13.8,39,16.6),door_y=-4,
             speed=322,acceleration=378,brake=625,turn=126,lateral_settle_time=.08,
             inks={"#666566":SILVER+FENDER,"#36484b":GLASS})
