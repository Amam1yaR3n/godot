"""Open two-seat roadster. The seated driver shares the player's two-hand rig."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, mirrors, panel, road_vehicle, tires
from parked_vehicles import tube
from driver_art import bake_rider, wheel_holds, write_steering_scene

CORAL = ("#aa5e58","#cd7969","#e89780")
LEATHER = ("#976b4f","#b98c62","#dab181")
WHEELS = (14.5,(-21,22),6.1,3.5)


def roadster():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(13.5,-33,34,4,4),(15.8,-34,35,12.6,5),CORAL)
    panel(m,(12.8,7,34.1,12.7,4.3),(11.2,8.4,32.2,15.5,4.6),CORAL)
    m.box(-12.4,-19,12.7,24.8,26.5,.7,DARK)
    for s in (-1,1):
        m.box(s*6.5-4.5,-11.4,13.2,9,11,1.9,LEATHER)
        m.box(s*6.5-4.4,-12.8,14.0,8.8,3.3,7.5,LEATHER)
        m.box(s*6.5-2.9,-12.4,21,5.8,2.4,1.8,LEATHER)
        m.cylinder((s*11,32.7,12.3),2.6,2.6,1.4,"y",STEEL,12)
        m.cylinder((s*11,34.1,12.3),1.95,1.95,.6,"y",BULB,12)
        m.cylinder((s*11,-33.2,10),2.4,2.4,1.0,"y",TAIL,12)
    # Thin framed windshield keeps the open cockpit visible from behind.
    wind=[(-13,7,14),(13,7,14),(11.3,3.3,23),(-11.3,3.3,23)]
    for a,b in zip(wind,wind[1:]+wind[:1]):
        tube(m,a,b,.65,STEEL)
    m.face([(-12.1,7.05,14.4),(12.1,7.05,14.4),(10.8,5.6,18),(-10.8,5.6,18)],"#859d9c")
    m.cylinder((-12,-18.2,16.4),2.8,2.8,24,"x","#5b5558",12)
    for x in (-8,8):
        m.cylinder((x,-18.2,16.4),2.95,2.95,1.4,"x",LEATHER,12)
    m.cylinder((6.4,.8,16.7),2.7,2.7,.8,"y",DARK,12)
    mirrors(m,14,5.5,16,STEEL)
    for y in (-34.6,33):
        m.box(-12.2,y,5.6,24.4,2,1.8,STEEL)
    m.box(-6.8,34.5,8.4,13.6,.8,2.8,DARK)
    return m


if __name__ == "__main__":
    inks = {"#814e4a":CORAL, "#73543f":LEATHER}
    road_vehicle(HERE,"Roadster",roadster(),WHEELS,half_width=16,rear=-35,front=35,
                 lamp=(11,34,12),door_y=-4,speed=301,acceleration=475,brake=725,turn=168,
                 inks=inks,driver_scene="RoadsterDriver.tscn")
    # Settle back into the individual bucket, facing the near face of its wheel.
    holds = [wheel_holds((6.4,.8,16.7),2.7,0,2.7,a) for a in (0,-28,28)]
    bake_rider(HERE, roadster(), inks, seat=(6.5,-6.4,14.4), poses=[(-12,0)]*3,
               hand_poses=holds, torso_height=9.8, body_scale=.78, shell_density=1, half_width=40)
    write_steering_scene(HERE, "RoadsterDriver", holds, body_scale=.78, shell_density=1)
