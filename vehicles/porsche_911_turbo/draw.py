"""Early 930 Turbo. Sculpted lamp pods, arched fastback and low rubber-lipped whale tail."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, Model, mirrors, panel
from luxury_art import ALLOY, arch, bake_car, berlinetta_roof, body_sections, side_face, tube

SILVER = ("#767b80","#a1a4a4","#c1c2bd")
SHOULDER = ("#626972","#8e959a","#b2b7b7")
GLASS = ("#3a4d53","#5c7076","#789094")
TRIM = "#394147"
WHEELS = (17.6,(-24,24),7.5,4.4)
PETAL = ((.16,-.46),(.47,-.26),(.60,-.15),(.61,.17),(.46,.26),(.21,.38))


def turbo():
    m = Model()
    body_sections(m,[
        (-39,15.5,12.4,12.8,13.2,10,6),(-34,18,15.6,17.4,16.9,13.8,6),
        (-25,20,17.8,18.3,18.1,14.6,6),(-17,19.4,17,17.5,17.4,13.4,6),
        (-7,16.8,16.9,16.6,15.6,12.4,6),(10,16.9,16.6,16.4,16,13,6),
        (22,18.8,15.3,15,17.7,15.5,6),(30,18.4,12.8,13.2,17.3,15.4,6),
        (35,17.2,10.5,11.4,15.8,14,6),(39,14,9,9.3,10,9,6)],
        (SILVER,SILVER,SHOULDER,SHOULDER,TRIM))
    stations = [(-29,15,16,10.4,17.8),(-17,15.5,16.5,11.7,24),
                (-8,15.4,16.7,11.9,28.7),(-2,15.2,16.7,12.1,29.7),
                (5,15.2,16.6,11.8,29),(18.5,14.7,16,12,17.8)]
    berlinetta_roof(m,stations,SILVER,{2,3},GLASS,TRIM)
    for s in (-1,1):
        # Each round lens sits in a slanted ring above the low bonnet.
        center = (s*13.9,33.3,15.9)
        end = (s*13.9,35.4,17.9)
        tube(m,center,end,3.25,SHOULDER,sides=20)
        tube(m,end,(s*13.9,35.8,18.3),2.65,TRIM,sides=18)
        tube(m,(s*13.9,35.8,18.3),(s*13.9,36.2,18.65),2.12,BULB,sides=16)
        tube(m,(s*9,18.4,16.7),(s*6.7,36.5,10.7),.3,"#7d8285",sides=6)
        for y in WHEELS[1]:
            arch(m,s,19.9,y,7.5,1.12,SHOULDER)
        side_face(m,s,[(17.3,-12.5,14),(18.4,-16.6,14.4),(18,-14.8,6.2),
                       (17.1,-10.2,6.4)],TRIM)
        tube(m,(s*17.3,-9.2,7.4),(s*17.4,14,7.4),.68,TRIM)
        m.box(s*16.9-.5,-6,15.3,1,3.2,.8,TRIM)
        m.box(s*12.5-2.2,37.5,7.4,4.4,1,2,AMBER)
    mirrors(m,14.9,10.2,18.6,SILVER)
    # Raised narrow base opens a gap under both overhanging ends of the whale tail.
    panel(m,(9,-36,-25.7,14.8,2),(12.3,-37.2,-25.4,19.3,2),SILVER)
    panel(m,(15,-39,-24,19.1,2.8),(16.5,-40.4,-24.8,20.9,3),TRIM)
    panel(m,(13.8,-38,-25,20.85,2.5),(13.1,-37.2,-25.5,21.2,2.4),SILVER)
    m.box(-9,-36.4,21.3,18,9.8,.3,TRIM)
    for y in (-35.5,-33.3,-31.1,-28.9):
        m.box(-8.7,y,21.65,17.4,.65,.45,"#777e7d")
    m.box(-14,-39.4,9.3,28,1,2.7,"#a14e4a")
    m.box(-13.6,-39.7,10.9,27.2,.4,.7,"#d47d69")
    for y in (-40,37.9):
        panel(m,(15.5,y,y+2,5.1,1),(16,y-.3,y+2.2,8,1.1),TRIM)
    tube(m,(-10,-38,4.8),(-10,-41.5,4.8),1.35,ALLOY)
    return m


if __name__ == "__main__":
    bake_car(HERE,"Porsche911Turbo",turbo(),WHEELS,PETAL,5,metal=("#5b5d61","#797c7c","#a4a9a6"),
             half_width=20,rear=-41,front=39,lamp=(13.9,36.2,18.6),door_y=3,
             speed=351,acceleration=465,brake=696,turn=139,lateral_settle_time=.15,
             inks={"#51575b":SILVER+SHOULDER,"#303d42":GLASS})
