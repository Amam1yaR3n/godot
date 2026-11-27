"""Sport bike with gold fork tubes, cutaway fairings, short screen and raised tail."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, motorcycle_wheel, panel, road_vehicle
from draw_beach import tube
from driver_art import bake_rider

FOOTREST = (6.4, -8.0, 8.4)
GRIP = (6.8, 7.5, 23.9)

BLUE=("#385a6c","#547f90","#7d9eaa")
CREAM=("#b0a596","#decfb7","#f1e3c9")
GOLD=("#a07c4d","#c6a265","#e1bd83")
WHEELS=(0,(-16.5,16),7.2,4.1)
BIKE_INKS={"#354e58":BLUE,"#776e61":CREAM,"#805e39":GOLD}


def sportbike(phase=0):
    m=Model()
    for y in WHEELS[1]:
        motorcycle_wheel(m,y,7.2,4.7 if y<0 else 3.8,phase)
    for s in (-1,1):
        tube(m,(s*2,-16.5,7.2),(s*3.1,-3.2,10.5),1.05,STEEL)
        tube(m,(s*2.8,16,7.2),(s*3.2,12,22),.9,GOLD)
        m.cylinder((s*2.7-.45,-1,11.0),4.2,4.2,.9,"x",DARK,14)
        tube(m,(s*3.2,11,24.3),(s*GRIP[0],*GRIP[1:]),.8,DARK)
        tube(m,(s*2.8,*FOOTREST[1:]),(s*FOOTREST[0],*FOOTREST[1:]),.65,STEEL)
        tube(m,(s*4,13,24),(s*7.1,12.5,28.3),.45,STEEL)
        m.box(s*7.2-1.45,11.7,27.5,2.9,1.7,1.7,DARK)
        def fairing(points,color):
            m.face([(s*x,y,z) for x,y,z in points],color)
        fairing([(3.1,-4,11),(5.6,6,19.3),(5.4,14.4,19.7),(3.2,10,5.4),(1.9,1,5.0)],BLUE)
        fairing([(4.8,1.2,17.2),(5.8,6.2,19.5),(5.5,14.3,19.9),(5.4,11,17.6)],CREAM)
        fairing([(4.6,1.6,14.9),(5.7,10,17.5),(4.65,6.1,14.4),(3.9,3.6,12)],CREAM)
    panel(m,(2.3,-10.2,9.7,9,1.8),(3.7,-8.5,11.5,17.9,2),DARK)
    panel(m,(3.9,-3.5,8.5,18.1,2.5),(4.9,-1.9,8.5,22.6,2.4),BLUE)
    panel(m,(4.9,-1.9,8.5,22.6,2.4),(3.1,.1,6.6,24.3,1.7),BLUE)
    m.cylinder((0,3.5,24.4),1.2,1.2,.3,"z",STEEL,10)
    panel(m,(3.9,-13,-2,16,2),(3.8,-13.5,-2,19.1,2),DARK)
    panel(m,(2.9,-20,-12.8,18,1.4),(2.0,-22,-12,22.1,1.2),CREAM)
    m.box(-1.6,-22.4,20.2,3.2,.6,1.35,TAIL)
    panel(m,(2.9,12.8,20.4,17.9,1.2),(4.6,10,18.9,24.2,1.7),CREAM)
    m.face([(-4.0,17.5,23.9),(4,17.5,23.9),(3.4,11.7,29.2),(-3.4,11.7,29.2)],"#708389")
    for s in (-1,1):
        m.face([(s*x,y,z) for x,y,z in [(1,20.1,19.7),(4.1,18.8,21.7),(3.7,19,20.0)]],BULB)
    tube(m,(3.5,-4.6,7.3),(4.1,-13.6,11),1.5,STEEL)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"SportMotorcycle",sportbike(),WHEELS,half_width=5,rear=-24,front=24,
                 lamp=(2.4,19.5,21),door_y=-5,speed=336,acceleration=560,brake=710,turn=160,
                 driver_scene="SportRider.tscn",density=2,pose_model=sportbike,
                 enclosed=False,height=42,inks=BIKE_INKS)
    bake_rider(HERE, sportbike(), BIKE_INKS, seat=(0, -7, 19), grip=GRIP, poses=[(16, 0)])
