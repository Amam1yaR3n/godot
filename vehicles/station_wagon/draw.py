"""The wood-sided station wagon with a long rear quarter and crossbar luggage rack."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires
from parked_vehicles import tube

OLIVE = ("#83866a","#a3a88b","#c2c5a3")
WOOD = ("#927051","#b28d66","#c7a17c")
WHEELS = (16.5,(-27,25),6.8,4)


def wagon():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16,-42,39,5,3),(17.6,-43,40,16.4,2.5),OLIVE)
    panel(m,(15,16,39,16.4,3),(13,16,38,18.0,3),OLIVE)
    cabin(m,(16,-41,17,16.5),(13.7,-37,8,30.2),OLIVE,OLIVE,(.31,.61))
    for s in (-1,1):
        m.box(s*17.55-.3,-39,9.2,.65,74.5,5.3,WOOD)
        m.box(s*17.6-.3,-39,14.6,.65,74,.8,"#d4bf9b")
        for y in (-20,-4):
            m.box(s*17.6-.35,y,14.9,.7,3.3,1.2,STEEL)
        for y in (-31,3):
            m.box(s*10.2-.9,y-1.25,31.4,1.8,2.5,3.0,DARK)
        m.box(s*10.2-.65,-32,34.1,1.3,36,1.1,DARK)
        m.box(s*13.8-1.6,-43.6,9.5,3.2,1.3,7.7,TAIL)
        m.box(s*13.8-1.5,-43.75,9.6,3,1.1,1.5,"#e7d0a7")
        m.box(s*12.4-2.7,39.5,11.8,5.4,1.1,4.2,BULB)
        m.box(s*12.4-2,39.5,9.9,4,.95,1.6,AMBER)
    for y in (-27,-1):
        m.box(-10.3,y-.6,34.7,20.6,1.2,.9,STEEL)
    mirrors(m,16,10,19,STEEL)
    m.box(-11,-43.3,10,22,.8,4.9,WOOD)
    m.box(-2,-43.8,13,4,.7,.9,DARK)
    tube(m,(-6,-41.05,19.1),(6,-40.7,20.4),.5,DARK)
    m.box(-7.8,39.8,10.2,15.6,1.0,5.2,DARK)
    m.box(-7,40.65,12.3,14,.35,.8,STEEL)
    for y in (-44,39):
        m.box(-15.8,y,6.2,31.6,2.3,2.8,STEEL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"StationWagon",wagon(),WHEELS,half_width=18,rear=-44,front=41,
                 lamp=(12,40,14),door_y=4,speed=230,acceleration=295,brake=575,turn=124,
                 inks={"#5b624e":OLIVE,"#715744":WOOD})
