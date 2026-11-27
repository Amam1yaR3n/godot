"""Long, low hardtop coupe with inset whitewalls and a level chrome belt."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

CHERRY = ("#744449","#994f54","#b7686b")
PEARL = ("#b5a491","#d8c6b2","#ecddc8")
WHEELS = (16.6,(-33,32),6.2,3.8)


def coupe():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(15.8,-50,47,4.2,3),(18.5,-51,48,9.6,2.4),CHERRY)
    panel(m,(18.5,-51,48,9.6,2.4),(17.4,-50.6,47.4,14.1,2.2),CHERRY)
    cabin(m,(16.2,-22.5,20,14.1),(13.7,-15.4,10.6,23.9),PEARL,PEARL,(.44,))
    panel(m,(16.9,-50,-22.4,14.1,2),(16.1,-48.6,-22.1,15,2.3),CHERRY)
    panel(m,(16.8,20,47,14.1,2.4),(15.9,20.3,45.7,15.4,2.3),CHERRY)
    for s in (-1,1):
        for axle in WHEELS[1]:
            for offset,radius,mat in [(1.1,4.95,PEARL),(1.4,3.55,DARK),(1.6,2.9,STEEL)]:
                m.cylinder((s*(18.5+offset)-.18,axle,6.2),radius,radius,.36,"x",mat,20)
        m.box(s*18.47-.28,-47.7,9.35,.56,92.5,.95,STEEL)
        m.box(s*17.87-.27,-3.5,12.25,.54,3.9,.9,PEARL)
        for x in (11.6,15.6):
            m.cylinder((s*x,47.6,11.1),2.05,2.05,.85,"y",STEEL,14)
            m.cylinder((s*x,48.4,11.1),1.5,1.5,.35,"y",BULB,14)
        m.box(s*12.9-3.4,-51.45,9.8,6.8,1,2.2,TAIL)
        m.box(s*14-1.5,47.8,6.15,3,.8,1,AMBER)
        m.box(s*15.1-.43,22,15.15,.86,21.5,.5,PEARL)
    mirrors(m,15.9,15,17.9,STEEL)
    m.box(-9.5,47.6,8.8,19,1,4.5,DARK)
    for z in (9.5,11.5):
        m.box(-9.1,48.6,z,18.2,.35,.6,STEEL)
    for y in (-52,46.9):
        m.box(-17,y,5,34,2.6,2.6,STEEL)
    m.box(-3.4,-52.3,6.6,6.8,.55,2.6,PEARL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"Lowrider",coupe(),WHEELS,half_width=20,rear=-52.3,front=49.5,
                 lamp=(13.6,48.7,11.1),door_y=7,speed=247,acceleration=258,brake=517,
                 turn=109,height=28,inks={"#603d40":CHERRY,"#837667":PEARL})
