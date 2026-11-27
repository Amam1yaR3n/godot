"""Beach buggy with open tubular cage and rear-mounted air-cooled engine."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, panel, road_vehicle, tires
from parked_vehicles import tube, GLASS
from driver_art import bake_rider, wheel_holds, write_steering_scene

MANGO = ("#b88240", "#dbac55", "#f1c26c")
VINYL = ("#a15f3f", "#c58051", "#df9a62")
WHEELS = (15.5, (-17.5, 18.5), 7.6, 5)
STEERING = (5, 5.8, 18.8)


def buggy():
    m = Model()
    tires(m,15.5,(-17.5,),8.6,6.8)
    tires(m,15.2,(18.5,),6.7,4.4)
    panel(m,(8.8,-22,23,5.9,2),(10.8,-22,23.4,9.7,2),DARK)
    panel(m,(9.8,8,24.5,9.2,3.5),(10.7,8,22.3,17.5,4),MANGO)
    for s in (-1,1):
        m.box(s*10.1-1.35,-17.8,9,2.7,26.8,4.6,MANGO)
        m.box(s*5.3-4.3,-9.4,9.8,8.6,10,3,VINYL)
        m.box(s*5.3-4.15,-10.8,12.1,8.3,2.5,9,VINYL)
        path=[(s*11,8.5,11),(s*11,1.2,27),(s*9.1,-2,29.7),
              (s*9.1,-14,29.7),(s*11,-17.2,26.7),(s*11,-23.8,11)]
        for a,b in zip(path,path[1:]):
            tube(m,a,b,1.08,DARK)
        tube(m,(s*11,-15.8,28),(s*11,-9.1,10.2),1,DARK)
        for y in (-17.5,18.5):
            tube(m,(s*7,y,8.8),(s*15,y,7.5),1.2,STEEL)
        m.cylinder((s*7.5,22.1,16.2),2.45,2.45,1.6,"y",DARK,12)
        m.cylinder((s*7.5,23.7,16.2),1.7,1.7,.6,"y",BULB,12)
        m.box(s*10-1.2,-23.8,13,2.4,1.2,1.8,TAIL)
    for y in (-14,-2):
        tube(m,(-9.1,y,29.7),(9.1,y,29.7),1.08,DARK)
    wind=[(-10,8.7,16.2),(10,8.7,16.2),(9.3,6.1,22.1),(-9.3,6.1,22.1)]
    m.face(wind,GLASS)
    for a,b in zip(wind,wind[1:]+wind[:1]):
        tube(m,a,b,.65,DARK)
    m.box(-6,-24.8,9.5,12,9.4,7.8,DARK)
    for z in (12,14.2,16.4):
        m.box(-6.7,-25.3,z,13.4,8.5,1.1,STEEL)
    m.cylinder((0,-19.6,17.4),3.3,3.3,2,"z",STEEL,12)
    tube(m,(5,-20,13),(8,-24.7,18.3),1.35,STEEL)
    tube(m,(-8.7,25,7.6),(8.7,25,7.6),1.1,STEEL)
    m.cylinder(STEERING,2.5,2.5,.75,"y",DARK,12)
    return m


if __name__ == "__main__":
    m=buggy()
    inks={"#936c3c":MANGO,"#7e533d":VINYL}
    road_vehicle(HERE,"DuneBuggy",m,WHEELS,half_width=19,rear=-26.2,front=26.2,
                 lamp=(7.5,24.3,16.2),door_y=-2,speed=249,acceleration=445,brake=555,
                 turn=169,lateral_settle_time=.16,height=32,inks=inks,enclosed=False,
                 density=2,driver_scene="BuggyDriver.tscn")
    hands=[wheel_holds(STEERING,2.6,0,2.4,a) for a in (0,-28,28)]
    bake_rider(HERE,m,inks,seat=(5.3,-5.3,12.8),poses=[(-2,0)]*3,hand_poses=hands,
               torso_height=9.8,body_scale=.78)
    write_steering_scene(HERE,"BuggyDriver",hands,body_scale=.78)
