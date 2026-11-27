"""Short hotel golf cart and its two individual golf bags, in map pixels."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, panel, road_vehicle, tires
from parked_vehicles import GLASS, tube
from driver_art import bake_rider, wheel_holds, write_steering_scene

TURF = ("#526a52","#69815e","#8da379")
CREAM = ("#b5a082","#e0cba5","#f0dfbc")
SADDLE = ("#896749","#b58961","#d4ae82")
BURGUNDY = ("#744a52","#975d64","#b87675")
NAVY = ("#45556c","#61718c","#8193a5")
WHEELS = (10.8,(-12.5,13.4),5.4,3.5)
WHEEL_CENTER = (4.4,6.4,19.2)


def bag(m,x,material):
    for z1,z2,r in [(13.2,28.5,3.3),(28.5,30.3,3.6)]:
        tube(m,(x,-15.7-(z1-13.2)*.27,z1),(x,-15.7-(z2-13.2)*.27,z2),
             r,CREAM if z1>28 else material,sides=10)
    m.box(x-2.2,-21.9,17,4.4,2.5,8.4,material)
    for dx,dy,height in [(-1.6,-.5,37.3),(.4,.8,39),(2,-.9,35.6)]:
        start = (x+dx*.6,-20+dy,29.8)
        tip = (x+dx,-23+dy,height)
        tube(m,start,tip,.48,STEEL)
        tube(m,tip,(tip[0]+1.7,tip[1]-.35,height+.35),.85,STEEL)


def golf_cart():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(10.8,-20,20,5,2),(12.3,-20.5,20.7,7.6,2.3),STEEL)
    panel(m,(11.7,-20,-1,7.6,2),(11.8,-19.6,-1.2,13,2),TURF)
    panel(m,(11.5,8,20.7,7.6,2.5),(10.3,9,18.9,15.2,3),TURF)
    for s in (-1,1):
        m.box(s*4.8-4.75,-9,13.1,9.5,9,2.4,SADDLE)
        m.box(s*4.8-4.65,-10.6,14.6,9.3,2.4,7.5,SADDLE)
        tube(m,(s*10.3,-12,13),(s*10,-12,33),.7,STEEL)
        tube(m,(s*10.3,13.5,14.4),(s*9.7,9.7,33),.72,STEEL)
        m.cylinder((s*8,19.7,10.8),1.75,1.75,.9,"y",BULB,12)
        m.box(s*7-1.4,-20.5,9.3,2.8,.75,1.7,TAIL)
    m.face([(-10.2,13.5,15),(10.2,13.5,15),(10,12.1,21),(-10,12.1,21)],GLASS)
    tube(m,(4.4,10.2,13),(4.4,6.4,19.2),.7,DARK)
    rim=[(4.4+2.9*cos(a*tau/12),6.4+1.8*sin(a*tau/12),19.2+2*sin(a*tau/12)) for a in range(12)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        tube(m,a,b,.56,DARK)
    panel(m,(12,-14,12.2,32.8,2.4),(11.5,-13.5,11.7,35.1,2.5),CREAM)
    for x,mat in [(-4.5,BURGUNDY),(4.5,NAVY)]:
        bag(m,x,mat)
    tube(m,(-9,-21.3,18),(9,-21.3,18),.7,STEEL)
    for x in (-9,9):
        tube(m,(x,-21.3,18),(x,-17.5,12.7),.7,STEEL)
    return m


if __name__ == "__main__":
    m = golf_cart()
    inks = {"#435644":TURF,"#80705a":CREAM,"#72573e":SADDLE,
            "#623e46":BURGUNDY,"#37475f":NAVY}
    road_vehicle(HERE,"GolfCart",m,WHEELS,half_width=12.6,rear=-24,front=21.3,
                 lamp=(8,20.5,10.8),door_y=2,speed=129,acceleration=257,brake=525,
                 turn=176,height=40,density=2,inks=inks,combustion=False,enclosed=False,
                 driver_scene="GolfDriver.tscn")
    holds = [wheel_holds(WHEEL_CENTER,2.9,1.8,2,a) for a in (0,-25,25)]
    bake_rider(HERE,m,inks,seat=(4.4,-4.8,15.5),poses=[(2,0)]*3,
               hand_poses=holds,torso_height=10.4,body_scale=.8)
    write_steering_scene(HERE,"GolfDriver",holds,body_scale=.8)
