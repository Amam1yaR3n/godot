"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from commercial_art import ALLOY, CREAM, IVORY, rear_lights
from emergency_art import GOLD, add_beacons, lightbar

BRICK = ("#92564c","#b66856","#cf8068")
HOSE = ("#654e44","#836858","#9b7e67")
WHEELS = (17.8,(-28,33),8,4.5)

BAR = (34.5, 41.5, 21, GOLD)


def pumper():
    m=Model()
    tires(m,*WHEELS)
    m.box(-14,-46,8.6,28,93,6.3,DARK)
    panel(m,(17.8,6,48,10,2.4),(18.5,6,47.7,24.4,2.5),BRICK)
    cabin(m,(18.2,6.5,47.4,24.3),(16.7,7,42.6,39.7),CREAM,CREAM,(.46,))
    lightbar(m, *BAR)
    mirrors(m,18.6,42,28,DARK)
    panel(m,(19,-47,4,12,2),(19.3,-47,4,39,2),BRICK)
    for s in (-1,1):
        m.box(s*19.35-.4,-45.5,22,.8,47.5,2,CREAM)
        m.box(s*18.55-.35,7.3,21.8,.7,38.5,2,CREAM)
        for y in (-44,-10):
            m.box(s*19.55-.45,y,16,.9,12,18.2,ALLOY)
            for z in range(18,34,3):
                m.box(s*19.98-.25,y+.6,z,.5,10.8,.57,"#77837c")
            m.box(s*20-.32,y+4,17.3,.64,4,.8,DARK)
        m.box(s*19.6-.55,-30,17,1.1,17.3,17.5,DARK)
        for y in (-26,-18):
            m.cylinder((s*20.2-(.5 if s<0 else 0),y,29.8),2.25,2.25,.55,"x",IVORY,12)
            m.box(s*20.6-.45,y-.36,29,.9,.72,1.6,BRICK)
        m.cylinder((s*20.1-(1.1 if s<0 else 0),-22,22),3.1,3.1,1.1,"x",ALLOY,12)
        m.cylinder((s*21.2-(.50 if s<0 else 0),-22,22),1.8,1.8,.5,"x",DARK,12)
        m.box(s*19-1,-45.5,39,2,47,1.3,ALLOY)
        m.box(s*14-2,47.3,15.2,4,.85,3.4,BULB)
        m.box(s*15.8-1.8,19,8,3.6,11,1.7,ALLOY)
    for h,lo,hi,spread in [(40.4,-44,4,5),(42.7,-41,2,4.3)]:
        for s in (-1,1):
            m.box(5+s*spread-.7,lo,h,1.4,hi-lo,1.45,ALLOY)
        for y in range(lo+2,hi-1,6):
            m.box(5-spread,y,h,2*spread,1.05,1.0,IVORY)
    for x in (-13,-10,-7):
        m.box(x-1.35,-41.8,39.5,2.7,43,3.3,HOSE)
    for y in (-34,-7):
        m.box(-14.8,y,42.7,9.6,2,.75,CREAM)
    m.box(-13,-47.6,16,17,.8,16.8,ALLOY)
    for z in range(18,32,3):
        m.box(-12.5,-47.9,z,16,.45,.6,"#718078")
    for x in (8.5,15):
        m.box(x,-48.7,12,1.2,1.9,28.6,ALLOY)
    for z in range(14,40,5):
        m.box(9,-49,z,6.5,1.5,1,IVORY)
    rear_lights(m,19,-47.9,13)
    m.box(-17,-49.3,8.5,34,3.4,2.5,ALLOY)
    m.box(-7,47.6,14.8,14,.8,5.9,DARK)
    for z in (16,18.6):
        m.box(-6.2,48.45,z,12.4,.3,.65,ALLOY)
    m.box(-17.8,47,9,35.6,2.5,3,ALLOY)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"IslandFireEngine",pumper(),WHEELS,half_width=20.5,rear=-50,front=50,
                 lamp=(14,48.2,16.8),door_y=30,speed=202,acceleration=266,brake=475,turn=101,
                 height=49,density=2,inks={"#663f39":BRICK,"#706553":CREAM})
    add_beacons(HERE,"IslandFireEngine",BAR)
