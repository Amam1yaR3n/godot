"""Countach LP 5000 QV. Closed pop-ups, angular arch extensions and twin shoulder intakes."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, Model, mirrors, panel
from luxury_art import ALLOY, bake_car, berlinetta_roof, body_sections, side_face, tube

WHITE = ("#a4a09c","#d4cfc4","#efe9d9")
FLANK = ("#8d8c8c","#bcb9b3","#d9d5cb")
GLASS = ("#37434c","#566972","#71848b")
SEAL = "#32383e"
WHEELS = (18.8,(-24.5,24),7.6,4.4)
DISC = ((.20,-.55),(.46,-.24),(.60,-.33),(.67,-.49),(.67,.49),(.58,.33),(.46,.24),(.20,.55))


def countach():
    m = Model()
    body_sections(m,[
        (-41,16.4,15.8,16.5,16.6,13.8,6),(-35,19.8,17.4,18.4,18.8,15.5,6),
        (-25,21.2,18.5,19,19.6,15.9,6),(-13,19.4,19,19.3,18,14.8,6),
        (-3,18.3,18,17.5,16.6,14,6),(13,18.4,16,16.6,16.4,13.5,6),
        (24,20.1,13.5,14.3,16.8,13.7,6),(34,18.4,10.3,11.3,12.4,10.2,6),
        (41,16.3,8,8.8,9.1,8.1,5.4)],(WHITE,WHITE,FLANK,WHITE,FLANK))
    berlinetta_roof(m,[(-15.5,15.1,18.2,11.6,24.4),(-7.6,15.1,17.6,12.1,25.4),
                        (1.5,15.7,16.8,12.3,25.2),(20.8,15.4,14.5,13.5,16.2)],
                    WHITE,{0,1},GLASS,SEAL)
    for s in (-1,1):
        def face(points,mat):
            side_face(m,s,points,mat)
        # Square shoulder snorkel: dark open mouth below the forward lip.
        m.box(s*14.4-2.65,-22.5,18.6,5.3,12.6,4.2,WHITE)
        m.box(s*14.4-2.05,-9.85,19.05,4.1,.32,3.1,SEAL)
        face([(19.95,-13.8,16.4),(19.0,1.4,13.1),(19.15,-5.3,12.1),
              (19.89,-12.2,8.4)],"#343a40")
        face([(19.65,-14.2,16.6),(18.66,.9,13.3),(19.15,-5.4,14.5)],
             "#86898a")
        tube(m,(s*18.53,1,13.2),(s*18.58,5.5,6.9),.32,"#888885",sides=5)
        m.box(s*19.0-.6,-11.2,5.4,1.2,25.2,1.35,FLANK)
        for axle in WHEELS[1]:
            fender = [(9.2,8.1),(7.9,13.4),(4.7,16),(-4.2,16.3),(-8.6,13.1),(-9,8.1)]
            for (y,z),(v,h) in zip(fender,fender[1:]):
                face([(17.7,axle+y*1.12,z+1.35),(17.7,axle+v*1.12,h+1.35),
                      (20.45,axle+v*1.12,h+1.3),(20.45,axle+y*1.12,z+1.3)],WHITE)
                face([(20.95,axle+y,z),(20.95,axle+v,h),
                      (20.45,axle+v*1.12,h+1.3),(20.45,axle+y*1.12,z+1.3)],WHITE)
        def lid(x,y,rise):
            return x,y,9.2+(41-y)*.38+rise
        face([lid(8.8,37.9,.55),lid(15.9,37.9,.9),lid(16.4,31.4,1.05),lid(9.2,31.4,.67)],"#8d9091")
        face([lid(9.25,37.45,.78),lid(15.45,37.45,1.13),lid(15.95,32.0,1.26),lid(9.5,32.0,.9)],WHITE[2])
        m.box(s*11.8-3.9,40.95,5.9,7.8,.75,2,SEAL)
        m.box(s*11.05-2.35,41.8,6.2,4.7,.25,1.24,BULB)
        m.box(s*14.4-.9,41.8,6.2,1.8,.25,1.24,AMBER)
        m.box(s*12-3.7,-41.5,10,7.4,.85,3.8,SEAL)
        m.box(s*11.4-2.55,-41.8,10.5,5.1,.45,2.8,"#c36d60")
        m.box(s*15-1,-41.85,10.5,2,.5,2.8,AMBER)
        face([(9,-32.5,17),(10,-35,17),(11.9,-36.7,23.4),(10,-33.6,23.4)],FLANK)
        for x in (7.8,10.8):
            tube(m,(s*x,-40,6),(s*x,-43,6),1.25,ALLOY,sides=12)
            tube(m,(s*x,-42.9,6),(s*x,-43.2,6),.8,SEAL,sides=10)
    m.box(-9.7,-36.7,18.6,19.4,21,.6,SEAL)
    for y in (-35,-31.8,-28.6,-25.4,-22.2,-19):
        m.box(-9.4,y,19.24,18.8,1.0,.65,"#72777b")
    panel(m,(17.3,-39.3,-33,23.2,2.4),(17.7,-39.2,-33.2,24.8,2),WHITE)
    m.box(-6.4,41.1,4.8,12.8,.7,1.45,SEAL)
    mirrors(m,16.3,11,17.2,WHITE)
    return m


if __name__ == "__main__":
    bake_car(HERE,"LamborghiniCountach",countach(),WHEELS,DISC,5,metal=WHITE,rim=.77,
             half_width=21,rear=-43,front=42,lamp=(11,41.9,6.8),door_y=4,
             speed=369,acceleration=492,brake=704,turn=119,lateral_settle_time=.12,
             inks={"#696a6b":WHITE+FLANK,"#303b40":GLASS})
