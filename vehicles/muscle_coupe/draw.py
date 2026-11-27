"""Twin ivory stripes, rear-set cabin and a low scoop over four recessed headlamps."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

INDIGO = ("#404e67","#586b86","#788aa0")
STRIPE = "#dfcfad"
WHEELS = (17.6,(-27,28),7,4.8)


def coupe():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16,-42,43,5,3),(18,-43,44,14,3),INDIGO)
    panel(m,(18,-43,44,14,3),(16.8,-41,43,17,3),INDIGO)
    cabin(m,(15.8,-30,11,17.1),(12.7,-19,3,27.1),INDIGO,INDIGO,(.34,))
    for x in (-5,1.2):
        for y,length,z in [(-40.8,10.7,17.08),(-18.1,20.4,28.8),(11.3,31.0,17.1)]:
            m.box(x,y,z,3.8,length,.2,STRIPE)
    panel(m,(4.7,17,25,17.4,1),(3.6,19,25.7,20.2,1),STEEL)
    m.box(-3.1,25.5,18,6.2,.55,1.5,DARK)
    m.box(-15.3,43.3,9,30.6,1.1,5.2,DARK)
    for s in (-1,1):
        for x in (9.7,13.4):
            m.cylinder((s*x,44.25,11.8),1.6,1.6,.6,"y",BULB,12)
        m.box(s*11-3.8,-43.5,10,7.6,1.15,3.4,TAIL)
        for x in (-1.5,1.5):
            m.box(s*11+x,-43.65,10,.5,.7,3.4,DARK)
        m.box(s*18-.35,-10,14,.7,3.3,1.15,STEEL)
    for y in (-44,43.4):
        m.box(-15,y,6.7,30,1.9,2.5,STEEL)
    mirrors(m,15.4,6,18.5,STEEL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"MuscleCoupe",coupe(),WHEELS,half_width=18,rear=-44,front=45,
                 lamp=(11.5,44.5,12),door_y=-3,speed=317,acceleration=555,brake=575,turn=133,
                 lateral_settle_time=.26,inks={"#354555":INDIGO})
