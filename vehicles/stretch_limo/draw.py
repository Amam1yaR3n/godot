"""Extended ivory limousine with a continuous dark vinyl roof and three window bays."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

PEARL = ("#b4a18b","#d3c1aa","#ebdac1")
VINYL = ("#454449","#565359","#6a6367")
WHEELS = (16.7,(-51,50),6.8,4.4)


def limo():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16.5,-67,66,5,3),(18,-68,67,16.2,3),PEARL)
    panel(m,(15.8,38,66,16.2,2.3),(14.8,38.5,65.3,17.5,2.8),PEARL)
    cabin(m,(16.6,-53,39,16.5),(14.3,-47,30,29.1),PEARL,VINYL,(.28,.63))
    for s in (-1,1):
        m.box(s*17.9-.28,-61,7.1,.56,122,1,STEEL)
        for y in (-39,-17,14):
            m.box(s*17.9-.45,y,13.7,.9,3.1,1.0,STEEL)
        for y in (-20,12):
            m.box(s*17.9-.25,y,8.5,.5,.65,7,"#a89784")
        for x in (10,14):
            m.box(s*x-1.6,66.8,11.2,3.2,1,3.7,BULB)
        m.box(s*12-2.5,66.95,9.2,5,1,1.2,AMBER)
        m.box(s*14-2,-68.45,10.7,4,1,5,TAIL)
    mirrors(m,16.3,31.5,19,STEEL)
    for y in (-69,66.1):
        m.box(-16.4,y,6.3,32.8,2.5,2.8,STEEL)
    m.box(-8.4,66.7,10,16.8,1.15,6.2,DARK)
    for x in range(-7,8,3):
        m.box(x,67.9,10.4,.55,.3,5.5,STEEL)
    for z in (11.6,14):
        m.box(-8,67.9,z,16,.4,.65,STEEL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"StretchLimo",limo(),WHEELS,half_width=18,rear=-69,front=69,
                 lamp=(12,67.5,13),door_y=22,speed=218,acceleration=240,brake=500,turn=76,
                 inks={"#776a5a":PEARL,"#39383c":VINYL})
