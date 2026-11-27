"""Long-wheelbase executive sedan with narrow twin lamps and a vertical-bar grille."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

PLUM = ("#524e5b","#706673","#8c818e")
WINDOW_TRIM = ("#817b75","#b3aaa0","#cec6b5")
WHEELS = (17.5,(-30.5,30),7.3,4.6)


def executive():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16.4,-45,43.9,4.6,4),(18.6,-46.5,45.5,11,4.6),PLUM)
    panel(m,(18.6,-46.5,45.5,11,4.6),(17.5,-45.7,44,17.2,4.8),PLUM)
    panel(m,(16,17,44,16.9,4),(13.3,18.3,42.8,18,3),PLUM)
    cabin(m,(16.7,-34,19,17.3),(14.1,-24.5,8,29.2),WINDOW_TRIM,PLUM,(.16,.53))
    for s in (-1,1):
        for y in (-24,-3):
            m.box(s*18-.4,y,14,.8,3.8,1.1,STEEL)
        m.box(s*18.15-.3,-26,7.2,.6,49,1,STEEL)
        m.box(s*16.9-1.5,40.3,13.8,3,3.9,.9,BULB)
        for z in (12.0,14.2):
            m.box(s*12.5-3.5,44.2,z,7,.9,1.1,BULB)
            m.box(s*13-3.2,-46.4,z,6.4,1.1,.9,TAIL)
    mirrors(m,16.2,12,19,PLUM)
    m.box(-8.2,44.4,9.2,16.4,1.2,6.5,STEEL)
    m.box(-7.6,45.5,9.9,15.2,.4,5.2,DARK)
    for x in range(-7,8,2):
        m.box(x,45.92,10,.7,.25,4.8,"#c1b9a9")
    m.box(-3.6,-46.75,10,7.2,1,3.8,"#dbcbb2")
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"ExecutiveSedan",executive(),WHEELS,half_width=19,rear=-47,front=46,
                 lamp=(13,44.6,14.5),door_y=5,speed=282,acceleration=310,brake=636,turn=111,
                 inks={"#453f4c":PLUM,"#655e5c":WINDOW_TRIM})
