"""Eight driving views of the lifeguard quad in street_props/parking/art/atv_{front,turns}.png."""
from math import cos,sin,tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, TAIL, road_vehicle
from parked_vehicles import patrol_atv, RUBBER
from driver_art import bake_rider, write_steering_scene

WHEELS = (10.8,(-12,12),6.7,7)


def quad(phase=0):
    m = patrol_atv()
    m.box(-3.15,19.45,12.1,6.3,.28,2.1,BULB)
    for s in (-1,1):
        m.box(s*9-1.2,-18.9,12.8,2.4,.85,1.4,TAIL)
        for y in WHEELS[1]:
            # Paired angled tread blocks sweep around each balloon tire.
            for i in range(10):
                a = phase+tau*i/10
                for hand in (-1,1):
                    m.face([(s*10.8+hand*u,y+6.73*cos(a+da),6.7+6.73*sin(a+da))
                            for u,da in [(0,0),(3.12,.18),(3.12,.31),(0,.13)]],"#72716a")
            for i in range(3):
                a=phase+tau*i/3
                cy=y+2.1*cos(a)
                cz=6.7+2.1*sin(a)
                m.face([(s*15.1,cy+dy,cz+dz) for dy,dz in [(-.6,-.5),(.6,-.5),(.5,.55),(-.55,.55)]],DARK)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"BeachATV",quad(),WHEELS,half_width=14,rear=-20,front=20,
                 lamp=(0,19.6,13),door_y=-1,speed=184,acceleration=355,brake=600,turn=170,
                 density=2,pose_model=quad,driver_scene="PatrolRider.tscn",
                 enclosed=False,single_lamp=True,height=42,inks={"#3a3e3d":RUBBER})

    # The broad saddle is between the raised rear rack and the central cowling.
    # Transfer upper-body weight into a turn while both palms hold the wide bar.
    holds = [((7.5, 7.3, 22), (-7.5, 7.3, 22))] * 3
    bake_rider(HERE, quad(), {"#3a3e3d":RUBBER}, seat=(0,-2.2,17.9),
               poses=[(13,0), (17,1.7), (17,-1.7)], hand_poses=holds, torso_height=16.5)
    write_steering_scene(HERE, "PatrolRider", holds)
