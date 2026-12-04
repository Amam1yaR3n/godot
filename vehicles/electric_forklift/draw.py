"""The front axle is the steering pivot. The counterweight swings out behind it."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, bake, panel, tires
from driver_art import bake_rider, wheel_holds, write_steering_scene
from parked_vehicles import tube

OCHRE = ("#af7445","#d49450","#e6ad65")
FRAME = ("#505254","#626263","#83817b")
SEAT = ("#605850","#7e7469","#968a7a")
WHEELS = (11,(-22,0),5.8,4)
WHEEL = (0,-4.6,22.3)


def forklift():
    m=Model()
    tires(m,11,(0,),6.4,4.4)
    tires(m,10,(-22,),4.7,3.6)
    panel(m,(10,-29,5.4,4.5,3),(12,-29.4,5.5,9.5,3),FRAME)
    panel(m,(12,-29.4,5.5,9.5,3),(12.1,-29,5.5,14.2,3.5),OCHRE)
    panel(m,(12,-29,-16,14,3),(10.9,-28,-16.4,18.4,3.4),OCHRE)
    m.box(-4.8,-16.4,14.3,9.6,9.2,2.5,SEAT)
    m.box(-4.7,-18,16,9.4,2.4,8,SEAT)
    for s in (-1,1):
        for y in (-21.4,.3):
            m.box(s*10-.85,y-.85,14,1.7,1.7,21.8,FRAME)
        m.box(s*9.9-1.1,-23,35,2.2,25,2,FRAME)
        m.box(s*6.3-1.3,6.1,2.4,2.6,2.6,36,FRAME)
        m.box(s*6.3-1.25,8.9,1.4,2.5,17,1.5,STEEL)
        m.box(s*6.3-1.25,8.9,2.8,2.5,1.9,8.6,STEEL)
        m.box(s*9.5-1.6,5.5,10.2,3.2,.8,2.3,BULB)
        m.box(s*7.8-1.2,-29.2,12,2.4,1,2,TAIL)
    for y in (-22,-14.5,-7,1):
        m.box(-10.6,y-.8,35.7,21.2,1.6,1.5,FRAME)
    for z in (5,10,36.7):
        m.box(-7.5,6.2,z,15,2.1,1.9,FRAME)
    tube(m,(0,-1.4,14),(0,-4.6,22.3),.95,FRAME)
    m.cylinder(WHEEL,2.8,2.8,.8,"y",DARK,12)
    return m


if __name__ == "__main__":
    m=forklift()
    inks={"#8b5e39":OCHRE,"#414344":FRAME,"#514c48":SEAT}
    # A concave outline follows the two individual tines and the space between them.
    footprint=[(-29,-8.8),(-26,-12.9),(4,-12.9),(7,-9),(8,-7.7),
               (25.9,-7.7),(25.9,-5),(9,-5),(9,5),(25.9,5),(25.9,7.7),
               (8,7.7),(7,9),(4,12.9),(-26,12.9),(-29,8.8)]
    bake(HERE,"ElectricForklift",m,size=(88,122),wheels=WHEELS,lamp=(9.5,6.3,11.4),
         footprint=footprint,door=(24,-10.5),density=2,inks=inks,driver_scene="ForkliftDriver.tscn",
         handling=dict(impact_mass=2.0,drive_speed=106,acceleration=215,braking=390,turn_speed=210,
                       combustion_engine="false",enclosed_doors="false"))
    hands=[wheel_holds(WHEEL,2.8,0,2.8,a) for a in (0,-32,32)]
    bake_rider(HERE,m,inks,seat=(0,-12.1,16.8),poses=[(-2,0)]*3,hand_poses=hands,
               torso_height=10.8,body_scale=.8,half_width=38)
    write_steering_scene(HERE,"ForkliftDriver",hands,body_scale=.8)
