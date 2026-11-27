"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from commercial_art import CREAM, IVORY, rear_lights
from parked_vehicles import GLASS

GREEN = ("#3c5c52","#547468","#709078")
WHEELS = (18,(-32,34),8,4.7)


def bus():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(18.3,-56,56,8,2.7),(19.3,-56.5,56.5,17,2.7),GREEN)
    panel(m,(19.2,-56.5,56.5,17,2.7),(19.2,-56.5,56.5,41,2.7),CREAM)
    panel(m,(19.2,-56.5,56.5,41,2.7),(17.8,-55,55,45.5,3),IVORY)
    m.box(-15.8,56.4,22.5,31.6,.7,14,GLASS)
    for x in (-10,.5,11):
        m.box(x,57.12,24,.6,.22,11.8,"#b1ab82")
    m.box(-10.3,56.6,37,20.6,.8,4.8,DARK)
    for iz,row in enumerate(("1110111","1010001","1010010","1010010","1110010")):
        for ix,bit in enumerate(row):
            if bit=="1":
                m.box(-3+ix*.85,57.45,41.2-(iz+1)*.73,.85,.2,.73,"#edbb65")
    for s in (-1,1):
        side=s*19.35
        m.box(side-.23,-53,18,.46,105,1.1,AMBER)
        windows = [(-50,-35),(-33,-17),(-15,0),(2,17),(19,34),(36,51)]
        if s==-1:
            windows=[(-51,-36),(-34,-19),(-17,-4),(13,26),(28,36)]
            for y in (-2,39):
                m.box(side-.35,y,9,.7,11,30,DARK)
                for k in (0,5.3):
                    m.box(side-.57,y+.85+k,12.2,1.15,4.1,24.7,GLASS)
                m.box(side-.8,y+1,10.1,1.6,9.3,1.3,AMBER)
        for a,b in windows:
            m.box(side-.34,a,22,.68,b-a,16.4,GLASS)
            m.box(side-.4,a+1.3,23.1,.8,(b-a)*.49,2.6,"#728a7e")
        m.box(s*14-2.1,56,14.8,4.2,1.15,3.3,BULB)
    mirrors(m,19.3,52,34,DARK)
    panel(m,(10,-33,20,45.6,1.8),(9.3,-32,19,49,2.2),CREAM)
    for y in (-28,-26,-24,12,14,16):
        m.box(-5.8,y,49,11.6,.85,.28,DARK)
    m.box(-11.5,-57.1,23,23,.8,11.4,IVORY)
    for z in (24.5,27,29.5,32):
        m.box(-10,-57.4,z,20,.4,.75,DARK)
    rear_lights(m,18,-57.1,15.5)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"IslandBus",bus(),WHEELS,half_width=20,rear=-57,front=58,
                 lamp=(14,57.2,16.4),door_y=44,speed=172,acceleration=217,brake=425,turn=89,
                 height=51,density=2,inks={"#70604f":CREAM,"#334c45":GREEN})
