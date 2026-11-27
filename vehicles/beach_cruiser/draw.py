"""A step-through beach bicycle. The rotating wheels keep real gaps between their spokes."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, Model, road_vehicle
from draw_beach import chain, tube
from driver_art import bake_rider

MINT = ("#56877e","#84aea0","#b1cabe")
WICKER = ("#967149","#be986a","#dfbf89")
SADDLE = ("#805441","#af7955","#c99268")
RUBBER = ("#363a3c","#4f504d","#68665c")
WHEELS = (0,(-12,12.5),7.5,1.9)


INKS = {"#42665c":MINT,"#74583e":WICKER}
GRIP = (6.45, 3.8, 25.85)


def hoops(m,axle,phase):
    r = 7.5
    def point(x,rad,a):
        return x,axle+rad*cos(a),r+rad*sin(a)
    for i in range(24):
        a,b = tau*i/24,tau*(i+1)/24
        m.face([point(-.9,r,a),point(.9,r,a),point(.9,r,b),point(-.9,r,b)],RUBBER)
        for s in (-1,1):
            m.face([point(s*.9,r,a),point(s*.9,6.5,a),point(s*.9,6.5,b),point(s*.9,r,b)],"#514e49")
            m.face([point(s*.93,6.5,a),point(s*.93,5.85,a),point(s*.93,5.85,b),point(s*.93,6.5,b)],"#ded4b6")
    for i in range(8):
        a=phase+i*tau/8
        tube(m,(0,axle,r),point(0,6,a),.22,"#7c817b",sides=4)
    m.cylinder((-1.4,axle,r),1,1,2.8,"x",STEEL,8)


def bicycle(phase=0):
    m=Model()
    for y in WHEELS[1]:
        hoops(m,y,phase)
    for s in (-1,1):
        chain(m,[(s*1.4,-12,7.5),(s*1.7,-4.2,15.4),(0,-3,8.2)],.6,MINT)
        tube(m,(s*1.4,-12,7.5),(s*1.7,-2,7.7),.52,MINT)
        tube(m,(s*1.4,12.5,7.5),(s*.9,9.5,18.6),.68,MINT)
        chain(m,[(0,8.5,23),(s*3.7,8.4,23.5),(s*6.0,6.8,25.6),(s*6.4,4.7,25.8)],.58,STEEL)
        tube(m,(s*6.4,4.7,25.8),(s*6.5,3.1,25.9),.8,SADDLE)
    chain(m,[(0,-3.8,17.2),(0,-1.9,8.6),(0,1.7,8.7),(0,4.8,11.0),(0,9.7,19)],1.0,MINT)
    tube(m,(0,-4.8,20.3),(0,-3.4,14.7),.7,STEEL)
    m.box(-2.4,-7,19.7,4.8,5.6,1.8,SADDLE)
    tube(m,(0,9.7,17.3),(0,8.3,23.2),.8,STEEL)
    # Raised wicker rim, inset basket floor and three woven front bands.
    m.box(-4.3,10.8,20.8,8.6,5,4.5,WICKER)
    m.box(-4.65,10.4,24.8,9.3,5.8,.9,"#d0af7e")
    m.box(-3.7,11.2,25.7,7.4,4.0,.1,"#977b56")
    for z in (22.1,23.8):
        m.box(-3.9,15.72,z,7.8,.35,.35,"#a98353")
    m.cylinder((0,14,18.6),1.4,1.4,1.8,"y",STEEL,12)
    m.cylinder((0,15.75,18.6),1.05,1.05,.4,"y",BULB,10)
    for side in (-1,1):
        a = phase if side == 1 else phase+pi
        pedal = (side*2.2,-1.7+2.9*cos(a),8.0+2.9*sin(a))
        tube(m,(side*1.9,-1.7,8),pedal,.4,STEEL)
        m.box(pedal[0]-1.1,pedal[1]-.75,pedal[2]-.35,2.2,1.5,.7,SADDLE)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"BeachCruiser",bicycle(),WHEELS,half_width=4,rear=-20,front=20,
                 lamp=(0,16,18.6),door_y=-2,height=44,speed=162,acceleration=240,brake=520,turn=198,
                 driver_scene="CruiserRider.tscn",density=2,pose_model=bicycle,
                 combustion=False,enclosed=False,single_lamp=True,inks=INKS)
    # Keep the hem on the saddle. The shoulders transfer weight toward the
    # descending pedal, passing through the centered pose twice per rotation.
    poses = [(10 + 2 * sin(tau * i / 12)**2, 1.25 * sin(tau * i / 12)) for i in range(12)]
    bake_rider(HERE, bicycle(), INKS, seat=(0, -4.6, 21.35), grip=GRIP,
               poses=poses, sheet="pedaling.png")
