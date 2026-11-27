"""Narrow trail bike with raised mudguards, a tall saddle and a tucked high exhaust."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, bake, motorcycle_wheel, panel
from parked_vehicles import tube
from driver_art import bake_rider

TEAL = ("#416c73","#5d8790","#83a5a4")
WHITE = ("#b7ad99","#d7cdb5","#efe4cc")
ORANGE = ("#aa6647","#cb8456","#e4a16f")
GOLD = ("#957649","#c2a267","#dac187")
WHEELS = (0,(-16,17),7.8,3.3)
GRIP = (7.5,6.8,27)
INKS = {"#38545c":TEAL,"#776d60":WHITE,"#865139":ORANGE,"#795f43":GOLD}


def trail(phase=0):
    m=Model()
    for y,r,width in [(-16,7.4,4),(17,8.35,2.9)]:
        motorcycle_wheel(m,y,r,width,phase)
        for n in range(12):
            a=phase+n*tau/12
            m.cylinder((-width*.45,y+r*.985*cos(a),r+r*.985*sin(a)),
                       .53,.53,width*.9,"x",DARK,7)
    for s in (-1,1):
        tube(m,(s*2.15,-16,7.4),(s*2.6,-2,10.4),.85,STEEL)
        tube(m,(s*2,17,8.35),(s*2.25,11.6,24.6),.86,GOLD)
        tube(m,(s*2,17,8.35),(s*2.15,15,14.5),.95,WHITE)
        tube(m,(s*2.6,-2,10),(s*2.8,6.5,22),.9,DARK)
        tube(m,(s*2.6,-2,10),(s*2.4,-10.5,21),.8,DARK)
        tube(m,(0,10.2,25.7),(s*4.4,9,27.4),.64,STEEL)
        tube(m,(s*4.4,9,27.4),(s*GRIP[0],*GRIP[1:]),.75,DARK)
        m.cylinder((s*2.8-.5,-.8,12.1),3,3,1,"x",STEEL,14)
        m.face([(s*x,y,z) for x,y,z in [(3.1,-8,20.2),(3.8,6.8,24.5),(3.4,8,19),(3.5,-5,16.7)]],WHITE)
    panel(m,(2,-16,8.5,19.8,1),(2.8,-14.5,9.2,22.2,1.2),TEAL)
    panel(m,(2.5,-15.7,8.2,22.1,1.2),(2.8,-15.3,7.8,24,1.2),ORANGE)
    for y in (-12,-7,-2):
        m.box(-2.5,y,24,5,.65,.2,"#b26d47")
    m.face([(-2.6,14.5,20.5),(2.6,14.5,20.5),(2,23.6,19.8),(0,26,19),(-2,23.6,19.8)],TEAL)
    m.face([(-2.5,-13,22),(2.5,-13,22),(2.2,-21.5,22.7),(0,-23.5,23),(-2.2,-21.5,22.7)],WHITE)
    m.face([(-3.3,13.9,21.4),(3.3,13.9,21.4),(4,12.1,26.7),(-4,12.1,26.7)],WHITE)
    m.box(-1.85,13.75,22.7,3.7,.85,2.2,BULB)
    for x in (-4,4):
        m.box(x-.65,13,22,1.3,1.2,1.15,AMBER)
    m.box(-1.5,-22.9,21.4,3,1,1.1,TAIL)
    tube(m,(-3.1,4.2,12.7),(-3.8,-7,17.8),.85,STEEL)
    tube(m,(-3.8,-7,17.8),(-4.9,-19.6,20.5),1.45,STEEL)
    return m


if __name__ == "__main__":
    bake(HERE,"DirtBike",trail(),size=(76,94),wheels=WHEELS,lamp=(0,14.6,23.8),
         footprint=[(-23,-2),(-16,-4),(8,-4),(25,-2),(25,2),(8,4),(-16,4),(-23,2)],
         door=(16,-4),handling=dict(drive_speed=271,acceleration=495,deceleration=371,
         braking=646,turn_speed=186,enclosed_doors="false",single_headlamp="true"),
         inks=INKS,density=2,pose_model=trail,driver_scene="TrailRider.tscn")
    bake_rider(HERE,trail(),INKS,seat=(0,-5,24.1),grip=GRIP,poses=[(8,0)])
