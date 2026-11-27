"""Short-wheelbase open jeep; the soft sun top covers only the front seats."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, mirrors, panel, road_vehicle, tires
from parked_vehicles import GLASS, RUBBER, tube
from driver_art import bake_rider, wheel_holds, write_steering_scene

BRICK = ("#945a4e","#b97460","#d79076")
CANVAS = ("#a28a6b","#c6ab82","#dbc39c")
SEAT = ("#756450","#948066","#af987b")
WHEELS = (16.2,(-19.5,19.5),8.2,5.6)
STEERING = (6.4,5.6,21.5)


def jeep():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(13.8,-28,28,8,2),(15,-29,29,13.4,2),BRICK)
    panel(m,(12.8,9,29,13.4,1.5),(12,9,28.8,21.4,1.6),BRICK)
    for s in (-1,1):
        for axle in (-19.5,19.5):
            m.box(s*15.2-3.4,axle-8.6,16,6.8,17.2,2,BRICK)
        m.box(s*14.3-.8,-28,13,1.6,17,8,BRICK)
        m.box(s*6.5-4,-10,13.5,8,11,2.7,SEAT)
        m.box(s*6.5-4,-11.6,14.2,8,2.7,8.3,SEAT)
        tube(m,(s*13,-17,15),(s*13,-11,36.5),.95,DARK)
        tube(m,(s*13,-11,36.5),(s*13,-10,15),1.1,DARK)
        m.cylinder((s*9.1,28.7,17.9),2.5,2.5,1.0,"y",STEEL,14)
        m.cylinder((s*9.1,29.7,17.9),1.9,1.9,.55,"y",BULB,14)
        m.box(s*9.1-1.4,29.2,13.8,2.8,.9,1.2,AMBER)
        m.box(s*11.7-1.3,-30.1,15,2.6,1.2,3.4,TAIL)
    m.box(-14,-29.5,13.4,28,1.7,7.6,BRICK)
    m.box(-12,-26,13.4,24,12,.7,SEAT)
    m.cylinder((0,-35.3,20.6),8.2,8.2,5.8,"y",RUBBER,20)
    m.cylinder((0,-35.65,20.6),4.25,4.25,.7,"y",STEEL,14)
    tube(m,(-13,-11,36.5),(13,-11,36.5),1,DARK)
    wind = [(-13,9,21),(13,9,21),(12.5,7,35.3),(-12.5,7,35.3)]
    m.face(wind,GLASS)
    for a,b in zip(wind,wind[1:]+wind[:1]):
        tube(m,a,b,.86,DARK)
    panel(m,(14.3,-13.5,7.9,35.2,1.5),(13.7,-13,7.5,37.7,1.7),CANVAS)
    for x in (-5,-3,-1,1,3,5):
        m.box(x-.55,29.18,14.5,1.1,.5,5.5,DARK)
    m.box(-15,28.5,9.1,30,3.6,2.8,STEEL)
    mirrors(m,13,8.8,23.8,DARK)
    m.cylinder(STEERING,2.7,2.7,.85,"y",DARK,14)
    return m


if __name__ == "__main__":
    m = jeep()
    inks = {"#724b41":BRICK,"#796751":CANVAS,"#5c5148":SEAT}
    road_vehicle(HERE, "ShortJeep", m, WHEELS, half_width=19, rear=-35.8, front=32.2,
                 lamp=(9.1,30.25,17.9), door_y=-2, speed=232, acceleration=427, brake=627,
                 turn=171, height=39, inks=inks, enclosed=False, driver_scene="JeepDriver.tscn")
    holds = [wheel_holds(STEERING,2.7,0,2.7,a) for a in (0,-28,28)]
    bake_rider(HERE,m,inks,seat=(6.5,-5.5,16.2),poses=[(-7,0)]*3,hand_poses=holds,
               torso_height=10.8,body_scale=.82,shell_density=1,half_width=42)
    write_steering_scene(HERE,"JeepDriver",holds,body_scale=.82,shell_density=1)
