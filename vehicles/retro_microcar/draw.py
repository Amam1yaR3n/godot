"""Restored two-door microcar, with a domed roof and independent round headlamps."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

APRICOT = ("#bd8953","#e0ad68","#f1c681")
CREAM = ("#c5af90","#e2d0b3","#f6e4c9")
WHEELS = (11.8,(-15,14),5.2,3.0)


def microcar():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(10,-22,21,4,4),(13,-24,23.5,11,4),APRICOT)
    panel(m,(13,-24,23.5,11,4),(12.2,-22,22,16,4.8),APRICOT)
    cabin(m,(12.1,-20,15.5,15.8),(10.2,-13,8.5,26.8),CREAM,CREAM,(.37,))
    panel(m,(10,-13,8.5,28.1,2.5),(7.8,-11.5,7.2,29.6,3.0),CREAM)
    mirrors(m,11.3,10.5,18.6,STEEL)
    for s in (-1,1):
        m.cylinder((s*8.1,21.75,13),2.7,2.8,1.45,"y",STEEL,12)
        m.cylinder((s*8.1,23.16,13),1.85,1.85,.6,"y",BULB,12)
        m.box(s*9.8-1,22.7,8.9,2,1,1.3,AMBER)
        m.box(s*9.4-1.1,-23.55,9.7,2.2,1.15,3,TAIL)
        m.box(s*12.8-.25,-4,13,.5,2.6,1.0,STEEL)
    for z in (11.4,13.2,15):
        m.box(-4.6,-24.05+(z-11)*.32,z,9.2,.8,.55,"#936f49")
    for y in (-24.5,22.3):
        m.box(-10,y,5.8,20,2.1,2.0,STEEL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"RetroMicrocar",microcar(),WHEELS,half_width=13,rear=-25,front=24,
                 lamp=(8,23,13),door_y=2,speed=186,acceleration=326,brake=645,turn=197,
                 inks={"#835f40":APRICOT,"#776b58":CREAM})
