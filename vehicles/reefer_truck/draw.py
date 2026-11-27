"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from math import cos, sin, tau
from commercial_art import ALLOY, IVORY, cab, rear_doors, rear_lights

AQUA = ("#658f92","#8bb1ac","#b0cdc3")
WHEELS = (17.6,(-34,-18,34),7.5,4.5)


def reefer():
    m = Model()
    tires(m,*WHEELS)
    m.box(-13.8,-47,8,27.6,92,6.3,DARK)
    cab(m,18,18,48,AQUA,26,40.5)
    m.box(-12,0,8,24,14,6.4,ALLOY)
    panel(m,(20,-48,15.8,15,1),(20,-48,15.8,54.5,1),IVORY)
    for s in (-1,1):
        x=s*20-.45
        for z in (23.5,26.6):
            m.box(x,-47,z,.9,62,1.55,AQUA)
        for y in (-48,14.2):
            m.box(s*19.5-.8,y,15.4,1.6,1.6,39.4,ALLOY)
            m.box(s*18.8-1.35,y-0.2,52.4,2.7,2.25,2.7,ALLOY)
        m.box(s*19.4-.6,-46,54.4,1.2,60,.6,ALLOY)
        m.box(s*19.8-.6,-42,16.7,1.2,2,1.35,AMBER)
    panel(m,(13.5,15,21.5,43,1.3),(13.4,15,21.5,52.2,1.3),IVORY)
    for s in (-1,1):
        for z in (45,47.3,49.6):
            m.box(s*8.5-3.3,21.4,z,6.6,.55,.85,DARK)
    m.cylinder((0,21.5,47.6),3.45,3.45,.5,"y",DARK,12)
    for i in range(3):
        a=i*tau/3
        m.face([(r*cos(a+b),22.1,47.6+r*sin(a+b)) for r,b in [(0,0),(2.75,0),(2.55,.85),(1,.8)]],ALLOY)
    rear_doors(m,18,-48.9,17,52,IVORY)
    for x in (-5,5):
        m.box(x-.6,-49.65,18,1.2,.8,32.5,ALLOY)
        m.box(x-1.5,-49.8,21.5,3,.8,1.35,DARK)
    rear_lights(m,18.5,-48.5,9.5)
    m.box(-9,-50.5,6.9,18,3.3,1.5,ALLOY)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"ReeferTruck",reefer(),WHEELS,half_width=20,rear=-51,front=50,
                 lamp=(14.4,48.8,16.5),door_y=28,speed=182,acceleration=235,brake=450,turn=91,
                 height=57,density=2,inks={"#52665f":AQUA,"#77766a":IVORY})
