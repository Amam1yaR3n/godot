"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from math import cos, sin, tau
from commercial_art import ALLOY, IVORY, rear_doors, rear_lights
from emergency_art import WHITE, add_beacons, lightbar
from parked_vehicles import GLASS

CORAL = ("#a5614d","#c77960","#dc9071")
WHEELS = (18.2,(-27,30),7.4,4.7)

BAR = (12, 36.3, 21, WHITE)


def ambulance():
    m=Model()
    tires(m,*WHEELS)
    m.box(-14,-43,8,28,84,5.5,DARK)
    panel(m,(16.1,7,43,9,2.5),(17.1,7,43,19.2,2.6),IVORY)
    panel(m,(16.6,23,42.9,19,2),(14.6,24.5,40.8,22,2.3),IVORY)
    cabin(m,(16.8,7.3,27.2,19.3),(14.5,7.5,20.3,34.5),IVORY,IVORY)
    mirrors(m,17.3,24.8,24,DARK)
    panel(m,(19,-43.6,6.6,10,1.7),(19,-43.6,6.6,43,1.7),IVORY)
    panel(m,(19,-43.6,6.6,42.8,1.7),(18,-42.6,5.7,45.5,1.7),IVORY)
    panel(m,(5.9,-23,-14,45.5,1),(5.2,-22.5,-14.5,47.5,1),IVORY)
    lightbar(m, *BAR)
    rear_doors(m,12.8,-44.5,12,40.5,IVORY)
    for s in (-1,1):
        x=s*19.1
        m.box(x-.26,-41.6,21,.52,46,3.1,CORAL)
        m.box(s*17-.25,7.8,16.7,.5,29.5,2.4,CORAL)
        m.box(s*6.4-3.55,-44.8,30,7.1,.5,7,GLASS)
        m.box(s*6.4-6,-44.8,21,12,.5,3.1,CORAL)
        for y in (-40,1.5):
            m.box(x-.5,y,39.9,1,3.1,2.15,AMBER)
        for i in range(3):
            a=i*tau/6
            m.face([(s*19.5,-28+u*cos(a)-v*sin(a),32+u*sin(a)+v*cos(a))
                    for u,v in [(-4.6,-1.2),(4.6,-1.2),(4.6,1.2),(-4.6,1.2)]],"#456b7e")
        m.box(x-.6,-29,29.6,1.2,.65,4.6,IVORY)
        m.box(s*12-2.6,42.6,14.4,5.2,.8,3.6,BULB)
    m.box(-19.6,-14,12,.75,13,27,ALLOY)
    m.box(-19.9,-13.3,12.8,.5,11.6,25.4,IVORY)
    m.box(-20.1,-11.8,28,.4,8.4,7,GLASS)
    m.box(-20.1,-13.3,21,.4,11.6,3.1,CORAL)
    m.box(-21,-14,9.3,3.4,13,1.8,ALLOY)
    m.box(-7,42.7,13,14,.8,5.8,DARK)
    for z in (14.4,16.6):
        m.box(-6.2,43.55,z,12.4,.35,.65,ALLOY)
    m.box(-16.2,42.1,8.7,32.4,2.3,3,ALLOY)
    m.box(-11,-46.7,8,22,4.3,2.2,ALLOY)
    rear_lights(m,18,-44.4,13)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"BoxAmbulance",ambulance(),WHEELS,half_width=19.6,rear=-47,front=45,
                 lamp=(12,43.4,16),door_y=16,speed=241,acceleration=314,brake=540,turn=111,
                 height=50,density=2,inks={"#777466":IVORY})
    add_beacons(HERE,"BoxAmbulance",BAR)
