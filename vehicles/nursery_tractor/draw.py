"""Compact nursery tractor with moving chevron lugs and an open roll bar."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, Model, bake, panel
from parked_vehicles import RUBBER, tube
from driver_art import bake_rider, wheel_holds, write_steering_scene

SAGE=("#78876a","#96a37e","#b3be97")
HUB=("#b39765","#d4b882","#e8cf9c")
SEAT=("#996c4c","#b88258","#d8a475")
WHEEL=(0,1.3,23.0)


def agricultural_wheel(m,x,y,r,width,phase):
    m.cylinder((x-width/2,y,r),r,r,width,"x",RUBBER,24)
    outer=x+(width/2+.15)*(1 if x>0 else -1)
    m.cylinder((outer-.22,y,r),r*.56,r*.56,.44,"x",HUB,16)
    for i in range(12):
        a=tau*i/12+phase
        for s in (-1,1):
            lug=[(x+s*u*width/2,y+(r+.12)*cos(a+v),r+(r+.12)*sin(a+v))
                 for u,v in [(0,0),(.92,.15),(.92,.30),(0,.14)]]
            m.face(lug,"#6c6962")
    for i in range(3):
        a=tau*i/3+phase
        m.cylinder((outer-.41,y+r*.29*cos(a),r+r*.29*sin(a)),.72,.72,.82,"x",DARK,8)
    # The fender is concentric with the wheel, with an open gap below its edge.
    for i in range(9):
        a=pi*.17+i*pi*.66/9
        b=a+pi*.66/9
        m.face([(x+s*(width/2+.55),y+(r+1.1)*cos(t),r+(r+1.1)*sin(t))
                for s,t in [(-1,a),(1,a),(1,b),(-1,b)]],SAGE)


def tractor(phase):
    m=Model()
    for side in (-1,1):
        agricultural_wheel(m,side*12.1,-12.9,10.7,6.7,phase)
        agricultural_wheel(m,side*10.9,17,6.1,3.8,phase)
    m.box(-5.8,-19.7,6,11.6,40,5.8,DARK)
    panel(m,(5.4,3,21.4,10,1.3),(6.8,3,21.9,19.7,1.6),SAGE)
    panel(m,(6.8,3,21.9,19.6,1.6),(5.8,3.7,20.9,22.2,1.9),SAGE)
    m.box(-3.5,21.85,12.5,7,.5,6.35,DARK)
    for x in (-2.2,0,2.2):
        m.box(x-.43,22.35,13,.86,.4,5.55,STEEL)
    for side in (-1,1):
        m.cylinder((side*5.35,21.4,17.7),1.4,1.4,1.3,"y",BULB,12)
        m.box(side*7.6-1.8,-7.5,8,3.6,8.4,1.4,STEEL)
        tube(m,(side*7.5,-15.9,14),(side*7.5,-15.9,35.5),1.05,DARK)
        tube(m,(side*7.5,-15.9,35.5),(side*5.9,-15.9,37),1.05,DARK)
    tube(m,(-5.9,-15.9,37),(5.9,-15.9,37),1.05,DARK)
    m.box(-3,-14,11.5,6,7,5,DARK)
    m.box(-4.8,-15,16,9.6,9.4,2.5,SEAT)
    m.box(-4.8,-16,18.3,9.6,1.8,6.4,SEAT)
    tube(m,(0,3.8,16.2),WHEEL,.8,DARK)
    m.cylinder(WHEEL,2.8,2.8,.8,"y",DARK,12)
    m.cylinder((4.2,13,22),1.1,1.1,9,"z",STEEL,10)
    tube(m,(0,-18,8.9),(0,-25.4,6.8),1.2,STEEL)
    return m


if __name__=="__main__":
    m=tractor(0)
    inks={"#5d6a51":SAGE,"#937b52":HUB,"#78553d":SEAT}
    bake(HERE,"NurseryTractor",m,size=(88,110),wheels=(12.1,(-12.9,),10.7,6.7),
         lamp=(5.35,22.7,17.7),density=2,pose_model=tractor,driver_scene="TractorDriver.tscn",
         footprint=[(-25.8,-2),(-23.4,-15.5),(-3.2,-15.5),(22.3,-12.8),
                    (23,12.8),(-3.2,15.5),(-23.4,15.5),(-25.8,2)],
         door=(25,-3),inks=inks,handling=dict(drive_speed=131,acceleration=263,deceleration=440,
         braking=494,turn_speed=151,enclosed_doors="false"))
    holds=[wheel_holds(WHEEL,2.8,0,2.8,a) for a in (0,-30,30)]
    bake_rider(HERE,m,inks,seat=(0,-10.4,18.5),poses=[(-4,0)]*3,hand_poses=holds,
               torso_height=10.9,body_scale=.84,half_width=39)
    write_steering_scene(HERE,"TractorDriver",holds,body_scale=.84)
