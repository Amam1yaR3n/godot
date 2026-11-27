"""The full-size four-door in art/front.png and art/turns.png, constructed at map scale."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, bake, cabin, panel, tires

PAINT = ("#845755","#a26961","#bd8474")
VINYL = ("#b29e82","#d5be9c","#ead3ad")
WHEELS = (17.4,(-28,29),7,4)


def sedan():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(16.5,-44,43,5,3),(18,-45,44,13.8,3), PAINT)
    panel(m,(18,-45,44,13.8,3),(17.4,-44,43,16.6,3),PAINT)
    # Separate stamped lid and long raised bonnet.
    panel(m,(15,-43,-27,16.6,2),(14,-42,-27.5,17.6,2),PAINT)
    panel(m,(15.8,15,43,16.6,2),(13.6,15.9,41.5,18.0,2),PAINT)
    cabin(m,(16.4,-28,16,16.9),(13.7,-19,8,29.0),VINYL,VINYL,(.18,.53))
    for side in (-1,1):
        x = side * 18
        m.box(x-.28,-37,7,.56,74,1.4,STEEL)
        m.box(x-.2,-4,8.4,.4,.65,7.0,"#855c57")
        for y in (-18,-1):
            m.box(x-.45,y,13.3,.9,3.3,1.1,STEEL)
        m.box(side*17-1.9,8,18.6,3.8,1.6,1.4,DARK)
        m.box(side*19-1.4,8,19.8,2.8,3.0,2.3,STEEL)
        m.box(side*12.3-4.4,43.3,9.9,8.8,1.35,5.4,DARK)
        for offset in (-2,2):
            m.box(side*12.3+offset-1.4,44.5,11.15,2.8,.6,3.1,BULB)
        m.box(side*14.4-1.8,44.1,8.8,3.6,.9,1.2,AMBER)
        m.box(side*11.8-4.1,-45.4,9.8,8.2,1.3,4.7,TAIL)
    for y in (-46,43.4):
        m.box(-16,y,6.2,32,2.8,3.0,STEEL)
        for x in (-8.8,8.8):
            m.box(x-1,y-.35,6.0,2,3.5,3.5,DARK)
    m.box(-7.6,43.6,10,15.2,.9,5.5,DARK)
    for z in (11,13.2,15.2):
        m.box(-7.3,44.55,z,14.6,.26,.55,STEEL)
    m.box(-3.6,-45.65,10.7,7.2,.75,3.8,"#e2cfaa")
    return m


if __name__ == "__main__":
    bake(HERE,"FullsizeSedan",sedan(),size=(112,100),wheels=WHEELS,lamp=(12,45,12.6),
         footprint=[(-46,-14),(-42,-18),(40,-18),(45,-14),(45,14),(40,18),(-42,18),(-46,14)],
         door=(29,4),handling=dict(drive_speed=224,acceleration=250,braking=485,turn_speed=105),
         inks={"#694942":PAINT,"#706455":VINYL})
