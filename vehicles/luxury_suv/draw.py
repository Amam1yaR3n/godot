"""High-clearance square SUV with flared arches and a recessed panoramic roof."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

FOREST = ("#3e594e","#58745d","#799474")
WHEELS = (18.4,(-27,27),8.6,5)


def suv():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(17.8,-42,40,8.8,3),(19.0,-43,41,21,3),FOREST)
    cabin(m,(18.1,-42,19,21),(15.9,-39,11,39.2),FOREST,FOREST,(.24,.58))
    panel(m,(17.3,18,40,21,2),(15,19.4,38.7,23.5,2.4),FOREST)
    m.box(-12.8,-34.5,40.9,25.6,39.2,.5,"#3e484c")
    m.face([(-11,-30,41.45),(-8,-30,41.45),(1,-16,41.45),(-2,-16,41.45)],"#607073")
    for s in (-1,1):
        m.box(s*13-.65,-34.8,41.3,1.3,38.7,1.4,DARK)
        m.box(s*19-1.4,-17.2,7.2,2.8,34.4,1.7,STEEL)
        for y in (-27,27):
            # Short raised fender brows leave clearance around the rough-road tires.
            m.box(s*19-1.4,y-6.4,16.4,2.8,12.8,2.6,FOREST)
        m.box(s*13.3-2.7,40.8,13.2,5.4,1.1,5.4,BULB)
        m.box(s*13.3-1.3,41.9,14.4,2.6,.3,2.8,DARK)
        m.box(s*15.4-1.3,-43.5,12.2,2.6,1.2,8.8,TAIL)
    mirrors(m,18.1,15.5,24.2,FOREST)
    m.box(-9.1,40.8,12.8,18.2,1.0,6.3,DARK)
    for z in (13.3,15.6,17.9):
        m.box(-8.6,41.8,z,17.2,.5,.65,STEEL)
    for y in (-44,40.2):
        m.box(-17.7,y,8.5,35.4,2.5,3.8,DARK)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"LuxurySUV",suv(),WHEELS,half_width=20,rear=-44,front=43,
                 lamp=(13.3,42,16),door_y=7,speed=264,acceleration=360,brake=565,turn=111,
                 height=44,inks={"#32483e":FOREST})
