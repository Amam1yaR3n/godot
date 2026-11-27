"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from commercial_art import ALLOY, CREAM, cab, rear_lights
from draw_beach import tube

OLIVE = ("#616c50","#83906a","#a4ad83")
HOPPER = ("#534e47","#675e54","#7b7264")
WHEELS = (17.4,(-32,-15,34),7.9,4.7)


def compactor():
    m = Model()
    tires(m,*WHEELS)
    m.box(-14,-46,8.5,28,91,6,DARK)
    cab(m,17.4,18,47,CREAM,24.8,39.8)
    m.cylinder((0,26,41.4),2.7,2.7,1.25,"z",DARK)
    m.cylinder((0,26,42.65),2,1.65,2.55,"z","#eda94f")
    panel(m,(18,-29,14.8,15,2),(19.6,-27,15,41.5,2.5),OLIVE)
    panel(m,(19.6,-27,15,41.5,2.5),(15.4,-23,12,49.3,2.3),OLIVE)
    for y in (-18,-7,4):
        m.box(-13.8,y,49.25,27.6,1.8,1.1,OLIVE)
    for s in (-1,1):
        for z in (23,29.8,36.6):
            m.box(s*(18.9+(z-23)*.055)-.75,-19,z,1.5,29,1.7,OLIVE)
        # Each side wall slopes down to an open receiving sill.
        profile=[(-52,13),(-45,29),(-32,45),(-25,44),(-25,17),(-43,11)]
        outer=[(s*19,y,z) for y,z in profile]
        inner=[(s*15.7,y,z) for y,z in profile]
        m.solid(outer,inner,OLIVE)
        m.face(inner,HOPPER)
        x=s*19.7
        tube(m,(x,-38,16),(x,-28,37),1.85,DARK)
        tube(m,(x,-33,26.5),(x,-27.1,39),1.05,ALLOY)
        tube(m,(x,-42,17),(x,-36.5,28),1.35,OLIVE)
        for k in range(4):
            y=-44.8+2.8*k
            z=29.35+3.45*k
            m.face([(s*a,y+dy,z+dz) for a,dy,dz in [(16,0,.1),(19,0,.1),(19,2.7,3.4),(16,2.7,3.4)]],
                   CREAM if k%2 else "#b16e5e")
        m.box(s*17-.9,-39,16.3,1.8,28,2.8,OLIVE)
    m.face([(-16,-50,13),(16,-50,13),(16,-34,19),(-16,-34,19)],HOPPER)
    m.face([(-16,-34,19),(16,-34,19),(16,-27.2,40),(-16,-27.2,40)],"#564e44")
    m.box(-15.6,-52.2,12,31.2,4.2,1.6,ALLOY)
    for x in range(-12,14,4):
        m.box(x,-51.5,13.65,1.7,1.2,.25,DARK)
    rear_lights(m,18.4,-48,12)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"RefuseTruck",compactor(),WHEELS,half_width=20,rear=-53,front=49,
                 lamp=(13.8,47.9,16.5),door_y=28,speed=155,acceleration=204,brake=410,turn=90,
                 height=53,density=2,inks={"#49523d":OLIVE,"#756553":CREAM})
