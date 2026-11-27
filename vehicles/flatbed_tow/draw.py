"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from commercial_art import ALLOY, cab
from draw_beach import chain

OCHRE = ("#ae7841","#d69b4f","#eabb6a")
DECK = ("#4c5053","#606367","#777972")
WHEELS = (17.8,(-32,37),8,4.5)


def flatbed():
    m = Model()
    tires(m,*WHEELS)
    m.box(-13.5,-51,8,27,100,6,DARK)
    cab(m,17.5,23,52,OCHRE,24,38)
    for s in (-1,1):
        m.cylinder((s*9,31,39.6),2.6,2.6,1,"z",DARK)
        m.cylinder((s*9,31,40.6),1.9,1.6,2.5,"z","#f4ae4c")
        m.box(s*16-1.5,0,8,3,13,6.2,ALLOY)
    panel(m,(19.4,-54,20,13,1.5),(20.2,-51,20,17.3,1.5),DECK)
    for s in (-1,1):
        m.box(s*17.8-.65,-49,17.3,1.3,67,.45,OCHRE)
        m.box(s*9.2-2.6,-47.5,17.3,5.2,61,.4,ALLOY)
        for y in range(-45,13,5):
            m.box(s*9.2-.8,y,17.75,1.6,1.3,.2,DECK)
        m.box(s*12.7-2.8,-53.8,13.1,5.6,.9,1.7,TAIL)
    for x in (-17,-10,-3,4,11,17):
        m.box(x-.7,17.5,17.2,1.4,1.6,16.6,DECK)
    for z in (20,26,32.6):
        m.box(-17.6,17.2,z,35.2,1.9,1.3,DECK)
    m.cylinder((-5.5,13.5,21.5),2.7,2.7,11,"x",ALLOY,12)
    for x in (-6,-3,0,3,6):
        m.cylinder((x,13.5,21.5),3,3,.75,"x",DARK,12)
    m.box(-11,11,18,4.8,5,6.5,"#a2644b")
    chain(m,[(0,12,22),(0,8,18.3),(1.8,6,18),(3.3,6.6,18.2)],.55,STEEL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"FlatbedTow",flatbed(),WHEELS,half_width=20,rear=-54,front=54,
                 lamp=(13.9,52.8,16.5),door_y=32,speed=196,acceleration=254,brake=468,turn=97,
                 height=45,density=2,inks={"#775434":OCHRE,"#383f43":DECK})
