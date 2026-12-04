"""G1 silver box trailer, drawn around its tandem axle pivot for the towing chassis."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from vehicle_art import Model, rolling_sheets
from luxury_art import RUBBER, wheels, side_face
from rolling_tiles import pack
from optimus_prime.elevation import elevation_sheet

SILVER=("#939a9b","#b4baba","#d3d4c9")
BLUE=("#395978","#4f78a1","#7299b1")
SPEC=(15.7,(-8.6,8.6),7.5,4)
SPOKE=((.17,-.32),(.57,-.24),(.67,-.1),(.68,.14),(.32,.28),(.17,.34))


def trailer(phase=0):
    m=Model()
    wheels(m,SPEC,phase,SPOKE,7)
    # Deep rails end ahead of the trailer axles. The raised nose clears the
    # tractor tandems, with only the rubbing plate resting on the fifth wheel.
    m.box(-12,-23.5,9.5,24,57,8.2,"#464e57")
    m.box(-8,33.5,16.85,16,32,1.0,"#60666a")
    m.box(-17.7,-26,17.65,35.4,96,26.65,SILVER)
    for s in (-1,1):
        for y in range(-24,69,3):
            m.box(s*17.8-.22,y,18.55,.44,.48,24.15,"#a0aaad")
        for z in (17.55,43.45):
            m.box(s*17.9-.42,-26.4,z,.84,96.7,1.1,SILVER)
        side_face(m,s,[(18.18,-25,38.5),(18.18,-17,38.5),(18.18,-12,32),
                       (18.18,69,32),(18.18,69,27),(18.18,-16,27)],BLUE)
        side_face(m,s,[(18.43,-25,37.1),(18.43,-19.4,37.1),(18.43,-14.5,30.5),
                       (18.43,69,30.5),(18.43,69,29.4),(18.43,-15.2,29.4)],"#adc2cc")
        m.box(s*8.9-8.4,-26.45,17.8,16.8,.7,24.6,"#a6acad")
        m.box(s*7.9-.4,-27.05,18.8,.8,.6,23,"#747e82")
        m.box(s*15.5-1.4,-26.95,16.3,2.8,.7,1.85,"#ba655b")
    for x in (-14,-6,6,14):
        m.box(x-.3,-23,44.4,.6,90,.36,"#bdc3bd")
    return m


if __name__=="__main__":
    shell = trailer()
    body,shade,_,_,_=rolling_sheets(shell,(168,172),SPEC,{"#666e73":SILVER},2,pose_model=trailer,rubber=RUBBER)
    pack(HERE,body)
    body.save(HERE/"art/rolling.png")
    shade.save(HERE/"shadow.png")
    elevation_sheet(shell, (336,344), HERE/"trailer_elevation.png")
