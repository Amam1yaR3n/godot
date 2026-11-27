"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from math import cos, sin, tau
from driver_art import bake_rider, wheel_holds, write_steering_scene
from draw_beach import tube

MINT = ("#688e87", "#86aaa0", "#aac6b7")
CANVAS = ("#b6a28c", "#dfcbb0", "#f3e0c6")
WHEELS = (12.2, (-16,16), 5.5, 4.3)


def canopy(m):
    panel(m,(14,-19.5,20,38.8,2.8),(13.4,-19,19.6,41,2.5),CANVAS)


def cart():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(12.6,-24,24,5,2),(13.7,-24,24,8.5,2),MINT)
    panel(m,(13,-24,-6,8.3,2),(13,-23,-6,14.3,2),MINT)
    panel(m,(13,12,24,8.4,2),(12.7,12,22.9,16,2),MINT)
    m.box(-12,-9,12.6,24,9,2.7,CANVAS)
    panel(m,(11.8,-10,-7.2,14,1),(11.4,-11,-8.7,23,1),CANVAS)
    for s in (-1,1):
        for y in (-15,16):
            tube(m,(s*12,y,13.3),(s*11.7,y-1.5,39),.82,DARK)
        for y in (-22,-14):
            m.box(s*11.5-.55,y,14,.95,1,6.3,STEEL)
        tube(m,(s*11.5,-22,20),(s*11.5,-13,20),.55,STEEL)
        m.box(s*8.6-1.8,23,10.6,3.6,1.15,3.3,BULB)
        m.box(s*9.2-1.4,-24.3,10,2.8,.9,2.2,TAIL)
    for z in (17.2,20):
        tube(m,(-11.5,-22,z),(11.5,-22,z),.6,STEEL)
    tube(m,(-5,13,13),(-5,8,19.6),.85,DARK)
    rim=[(-5+3.7*cos(t*tau/12),8+2*sin(t*tau/12),20+2*sin(t*tau/12)) for t in range(12)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        tube(m,a,b,.65,DARK)
    canopy(m)
    return m


if __name__ == "__main__":
    inks = {"#465f59":MINT, "#756954":CANVAS}
    road_vehicle(HERE,"MarinaCart",cart(),WHEELS,half_width=14,rear=-24,front=24,
                 lamp=(8.6,24,12),door_y=3,speed=140,acceleration=275,brake=540,turn=155,
                 height=44,density=2,driver_scene="CartDriver.tscn",combustion=False,
                 enclosed=False,inks=inks)
    # Sit on the steering-column side of the bench, below the canopy.
    holds = [wheel_holds((-5,8,20),3.7,2,2,a) for a in (0,-25,25)]
    bake_rider(HERE, cart(), inks, seat=(-5,-4.4,15.15), poses=[(2,0)]*3,
               hand_poses=holds, torso_height=10.4, body_scale=.82)
    write_steering_scene(HERE, "CartDriver", holds, body_scale=.82)
