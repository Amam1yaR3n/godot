"""Rounded compact four-door and its short deck, based on art/front.png and art/turns.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, bake, cabin, panel, tires

BLUE = ("#677e89","#8b9ea7","#acbabe")
WHEELS = (15.2,(-24,23),6,3.8)


def compact(paint=BLUE, upper=None):
    if upper is None:
        upper = paint
    m = Model()
    tires(m,*WHEELS)
    panel(m,(14,-35,34,4.8,4),(16,-37,36,11,4),paint)
    panel(m,(16,-37,36,11,4),(15.6,-35.8,35.8,15.1,5.2),paint)
    panel(m,(14,-34,-22,15.0,3),(12.8,-33,-21.5,16.3,3.5),upper)
    panel(m,(14.8,13,35,15,4),(13.1,13.8,32.3,16.6,4.3),upper)
    cabin(m,(15,-25,17,15.3),(12.0,-16,7,27.2),upper,upper,(.17,.51))
    for s in (-1,1):
        for y in (-16,0):
            m.box(s*15.85-.3,y,12.0,.6,3.2,1.1,DARK)
        m.box(s*15.8-.25,-3,6.3,.5,.55,7.1,"#657c84")
        m.box(s*15.7-1.5,10,17.9,3,2.2,1.5,DARK)
        m.box(s*17.4-1.5,10.4,18.8,3,3.4,2.2,upper)
        m.face([(s*x,y,z) for x,y,z in [(8.2,36.1,11.2),(12.4,35.8,11.6),
                (15.4,32.8,14.4),(14.7,32.8,15),(10.5,35.5,13.4)]],BULB)
        m.face([(s*x,y,z) for x,y,z in [(14,34.8,11.7),(15.9,32.1,12.4),
                (15.5,31.9,14.2),(14,34.8,13.5)]],AMBER)
        m.box(s*12.0-2.6,-36.65,10.8,5.2,1.1,3.8,TAIL)
        m.box(s*12.0-2.4,-36.7,10,4.8,1.2,1.4,"#e2c6a4")
    m.face([(-6.7,36.2,13.4),(6.7,36.2,13.4),(5,36.4,10),(-5,36.4,10)],DARK)
    m.box(-4.4,36.25,7.4,8.8,.5,2.1,"#d8c9b2")
    m.box(-3.6,-37.2,9.7,7.2,.6,3.0,"#d8c9b2")
    return m


if __name__ == "__main__":
    bake(HERE,"CompactSedan",compact(),size=(92,88),wheels=WHEELS,lamp=(12,35.5,12.7),
         footprint=[(-37,-11),(-33,-16),(31,-16),(36,-11),(36,11),(31,16),(-33,16),(-37,11)],
         door=(26,4),handling=dict(drive_speed=246,acceleration=332,braking=642,turn_speed=141),
         inks={"#52636d":BLUE})
