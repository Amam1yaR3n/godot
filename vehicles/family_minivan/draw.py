"""Three rows of passenger windows above a sliding door and deep bumper cladding."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

SEA = ("#5d8581","#83a59b","#a9c2ac")
CLADDING = ("#465d62","#617577","#83918c")
WHEELS = (16.5,(-27,26),6.5,4)


def van():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(15.7,-41,40,5,3.5),(18,-42,41,11.5,4),CLADDING)
    panel(m,(18,-42,41,11.5,4),(17.2,-41,39,19.5,3.5),SEA)
    cabin(m,(17.1,-40.5,33,19.6),(14.4,-37.3,14,37),SEA,SEA,(.32,.64))
    panel(m,(16,31,39,18,4),(14.3,30.7,38,20.2,4),SEA)
    for y in (-25,-10,5):
        m.box(-11.2,y,38.55,22.4,1.0,.6,"#bfd0b9")
    for s in (-1,1):
        m.box(s*16.1-.38,-37,30,.76,24,1.1,DARK)
        m.box(s*17.7-.3,-15,11.4,.6,.7,7.2,"#566e71")
        m.box(s*17.6-.45,3,15.5,.9,1.8,2.7,DARK)
        # Muted upholstery silhouettes seen through three smoked windows.
        for y in (-31,-11,9):
            m.face([(s*x,y+d,z) for x,d,z in [(16.8,0,23),(16.8,4,23),(16.1,4,26.4),(16.1,1,27)]],"#92a297")
        m.box(s*12.2-2.9,39,13.3,5.8,1.55,3.8,BULB)
        m.box(s*15-1,37.6,13.2,2,2,3.5,AMBER)
        m.box(s*14-1.6,-41.6,12,3.2,1.4,7.7,TAIL)
        m.box(s*14-1.6,-41.8,15.1,3.2,1.3,1.8,"#e3cdb6")
    mirrors(m,16.4,22,22,SEA)
    m.box(-6.8,39.8,13,13.6,1.25,3.9,DARK)
    m.box(-3.6,40.55,8.4,7.2,.8,2.6,"#dfcdb2")
    m.box(-4,-42.1,12,8,.8,3.1,"#dfcdb2")
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"FamilyMinivan",van(),WHEELS,half_width=18,rear=-42,front=41,
                 lamp=(12,40,15),door_y=12,speed=206,acceleration=265,brake=540,turn=115,
                 height=40,inks={"#4b6460":SEA,"#414f50":CLADDING})
