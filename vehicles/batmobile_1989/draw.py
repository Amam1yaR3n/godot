"""1989 Batmobile, with separate turbine, split nose, canopy and scalloped tail fins."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from luxury_art import arch, bake_car, body_sections, side_face
from parked_vehicles import chain, tube
from vehicle_art import BULB, Model

BLACK=("#272b34","#373d49","#4c5360")
FENDER=("#303440","#444a57","#555d6b")
GLASS=("#293440","#405565","#526876")
SEAL="#272e37"
GUNMETAL=("#50515a","#74757a","#a3a39e")
RIM=("#43454e","#606574","#878991")
SPOKE=((.21,-.57),(.48,-.43),(.63,-.26),(.66,.12),(.53,.28),(.23,.49))
SPEC=(18.9,(-30,32),8.2,4.8)


def canopy(m):
    stations=[(-30,6,17.8,20.8),(-26,9.4,17.8,24.1),(-20,11.1,17.4,26.1),
              (-13.5,11.7,16.4,26.3),(-7,11.1,15.7,25.2),(-2.5,10,15.1,22.3),
              (1.1,8.25,14.6,18.1),(3.5,6.2,14.45,15.25)]
    bands=[(0,1),(.55,.96),(.76,.86),(.87,.68),(.96,.35),(1,0)]
    for s in (-1,1):
        def pt(row,uv):
            y,w,z,top=row
            return s*uv[0]*w,y,z+uv[1]*(top-z)
        for i,(a,b) in enumerate(zip(stations,stations[1:])):
            for j,(near,far) in enumerate(zip(bands,bands[1:])):
                glass = (i>=4 or (2<=i<=3 and j>=3))
                m.face([pt(a,near),pt(a,far),pt(b,far),pt(b,near)],GLASS if glass else BLACK)
        chain(m,[pt(st,bands[-1]) for st in stations],.46,SEAL)
        chain(m,[pt(st,bands[3]) for st in stations[2:5]],.46,BLACK)
        chain(m,[pt(stations[4],uv) for uv in bands[:4]],.42,BLACK)
        chain(m,[pt(stations[2],uv) for uv in bands[3:]],.45,BLACK)
        chain(m,[pt(st, (.0,1)) for st in stations[4:]],.42,BLACK)
    m.face([(-5.85,-4,23.0),(-5.0,-4,23.15),(-2.6,.15,19.02),(-3.3,.16,18.95)],"#6b7b83")


def fin(m,s):
    # The trailing edge steps back out at the end of each recessed batwing rib.
    profile=[(-11,17),(-18,20.5),(-25,25.6),(-33,29.8),(-42,32.1),(-50,32.9),
             (-48.5,31.4),(-47.5,29.3),(-47.6,28),(-49.2,27.5),
             (-46.8,26.2),(-45.8,24.5),(-45.9,23),(-47.1,22.5),
             (-44.8,21.5),(-43.7,20),(-44.8,18.6),(-42.5,17.4),
             (-41,14.9),(-31,15),(-21,14.8)]
    def x(y,z):
        return 13.5 + (z-15)*.235 - (y+20)*.065
    outer=[(s*x(y,z),y,z) for y,z in profile]
    inner=[(s*(x(y,z)-1.2),y,z) for y,z in profile]
    m.face(outer,FENDER)
    m.face(inner,BLACK)
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        m.face([inner[i],outer[i],outer[j],inner[j]],FENDER)
    for y,z in [(-48.2,28),(-46,23.2),(-44.2,19.05)]:
        vertices=[(-24,19.5),(-31,20+(z-20)*.55),(-39,20+(z-20)*.90),(y,z)]
        chain(m,[(s*(x(yy,zz)+.43),yy,zz) for yy,zz in vertices],.58,BLACK)
        chain(m,[(s*(x(yy,zz)+.48),yy,zz+.61) for yy,zz in vertices],.40,FENDER[2])


def batmobile():
    m=Model()
    body_sections(m,[(-46,12,12.8,13.2,13.2,10.8,5),(-43,18,16.4,16.5,17.4,12,5),
        (-34,21.1,18.5,18.1,19.3,14.2,5),(-26,21.2,18.7,18.9,19.1,15,5),
        (-18,19.8,17.9,18.1,17.1,12.8,5),(-9,16.8,16,15.6,14.9,11,5),
        (1,16.3,15.1,14.2,13.8,10.3,5),(18,17.7,15.5,14.2,14.5,10.7,5),
        (29,19.8,15.8,14.7,16.3,13.1,5),(36,19.6,15.4,13.5,15.4,12.1,5),
        (41,16.5,13.9,11.2,12.5,9.1,5),(43.1,9,12.4,10.9,7.8,6.8,5)],
        (BLACK, BLACK, FENDER, BLACK, BLACK))
    canopy(m)
    for s in (-1,1):
        # Independent left and right noses taper past the circular inlet.
        for a,b in zip(NOSE,NOSE[1:]):
            def stations(r):
                y,inside,out,edge,peak,toe=r
                return [(s*inside,y,edge-1.7),(s*(inside+.6),y,edge),
                        (s*(inside*.48+out*.52),y,peak),(s*out,y,toe+.95),
                        (s*(out-.22),y,toe-1.6),(s*(inside+.15),y,4)]
            aa,bb=stations(a),stations(b)
            for i,material in enumerate((BLACK,FENDER,FENDER,BLACK,BLACK)):
                m.face([aa[i],bb[i],bb[i+1],aa[i+1]],material)
        s1=stations(NOSE[-1]);m.face(s1,BLACK)
        m.face([(s*9.7,50.8,5.75),(s*15.75,50.8,5.95),(s*15.65,50.72,7.03),
                (s*9.65,50.72,6.87)],BULB)
        for i in range(3):
            side_face(m,s,[(18.7,42+i*1.65,7.2),(18.45,42.5+i*1.65,7.25),
                          (18.5,41.2+i*1.65,10.15),(18.76,40.8+i*1.65,10.25)],SEAL)
        for axle in SPEC[1]:
            arch(m,s,21.05,axle,8.2,1.04,FENDER)
        # Ribbing runs aft of a flared side duct with a recessed throat.
        for i in range(4):
            chain(m,[(s*16.7,-5,7.6+i*1.93),(s*18.6,-12.7,8.6+i*1.84),
                     (s*19.85,-18.9,8.9+i*1.65)],.49,FENDER)
        for x,size,mat in [(16.8,4.9,BLACK),(17.7,4.6,GUNMETAL),(18.05,3.65,SEAL)]:
            m.cylinder((min(s*x,s*(x+.42)),-4.3,10),size,size,.42,"x",mat,20)
        chain(m,[(s*16.7,17,6.15),(s*17,13.5,6),(s*17.3,7,7),
                 (s*17.1,2,8.45)],.84,GUNMETAL)
        for y in (6.7,9.0,12):
            m.box(s*17-.64,y,6.8,1.28,.82,1.8,RIM)
        fin(m,s)
        for x,z in [(14.4,11.35),(14.0,8.4)]:
            m.cylinder((s*x,-44.25,z),1.05,1.05,1.6,"y","#bf645b",14)
        for y in (15,16.65,18.3,19.95):
            tube(m,(s*12.1,y,14.95),(s*15.45,y,15.25),.32,SEAL)
    # Recessed turbine and spinner. The concentric lips remain distinct in the front view.
    for y,r,r2,length,mat in [(34,7,6.75,8,BLACK),(42,6.75,6.25,3.8,RIM),
                              (45.79,5.75,5.35,.46,SEAL)]:
        m.cylinder((0,y,10.2),r,r2,length,"y",mat,32)
    for i in range(12):
        a=i*tau/12
        m.face([(rr*cos(a+b),46.36,10.2+rr*sin(a+b)) for rr,b in
                [(2.1,-.6),(4.88,-.02),(4.7,.17),(2.18,-.18)]],RIM)
    m.cylinder((0,46.48,10.2),2.7,2.3,2.3,"y",GUNMETAL,24)
    m.cylinder((0,48.78,10.2),2.3,.64,2.5,"y",GUNMETAL,24)
    for y,r,to_r,length,mat in [(-48.35,5.7,6.3,6, RIM),(-48.7,4.75,4.75,.45,SEAL)]:
        m.cylinder((0,y,10.4),r,to_r,length,"y",mat,32)
    for x in (-8,8):
        m.cylinder((x,-46.4,7.6),1.45,1.6,2.9,"y",GUNMETAL,14)
        m.cylinder((x,-46.6,7.6),.9,.9,.3,"y",SEAL,12)
    for y in (-37,-35,-33,-31):
        tube(m,(-6,y,18.15),(6,y,18.15),.52,SEAL)
    return m


NOSE=[(8,7.6,16.6,14.5,15,10),(24,7.3,19.7,14,17.6,12),
      (32,7.1,21,14,18,13.3),(38,7.2,20.6,13.55,16.15,12.2),
      (44,7.7,19.8,10.65,12.8,9.6),(48.5,8.15,18.25,8.25,10,7.7),
      (50.7,9.4,16.2,6.7,7.35,6.6)]


if __name__=="__main__":
    bake_car(HERE,"Batmobile1989",batmobile(),SPEC,SPOKE,5,metal=RIM,hub=.33,rim=.70,
             half_width=21.25,rear=-49,front=51.3,lamp=(13,50.75,6.55),door_y=-9.5,
             speed=379,acceleration=482,brake=710,turn=120,lateral_settle_time=.13,
             inks={"#242934":BLACK+FENDER,"#26333c":GLASS})
