"""Starboard sidecar with an independently rotating third wheel and an open passenger tub."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, bake, motorcycle_wheel, panel
from parked_vehicles import GLASS, tube
from driver_art import bake_rider

PINE = ("#40584c","#58715c","#78917a")
IVORY = ("#b9a788","#d9c7a5","#eddfbf")
HIDE = ("#805d48","#aa7e5e","#cb9f76")
GRIP = (7.3,6.4,24.3)
WHEELS = (0,(-14,17),7.2,3.4)
INKS = {"#35493e":PINE,"#7d705b":IVORY,"#694f3d":HIDE}


def rig(phase=0):
    m=Model()
    for axle in WHEELS[1]:
        motorcycle_wheel(m,axle,7.2,3.4,phase)
    wheel=Model()
    motorcycle_wheel(wheel,-3,6.7,3.1,phase)
    for vertices,mat in wheel.faces:
        m.face([(x-25,y,z) for x,y,z in vertices],mat)
    for s in (-1,1):
        tube(m,(s*1.9,-14,7.2),(s*2.1,1,11.5),.9,STEEL)
        tube(m,(s*2,17,7.2),(s*2.3,12,23.8),.95,STEEL)
        tube(m,(s*1.8,10,23.5),(s*GRIP[0],*GRIP[1:]),.8,DARK)
        tube(m,(s*5.6,7.5,24),(s*7.8,8,28.8),.45,STEEL)
        m.cylinder((s*7.8,7.4,28.8),1.45,1.45,1,"y",STEEL,10)
        m.cylinder((s*2.6-.6,-1.2,11.2),4.4,4.4,1.2,"x",DARK,14)
        for z in (10,12,14):
            m.box(s*3.7-.3,-3.5,z,.6,4.8,.65,STEEL)
    tube(m,(3.2,1,10),(3.7,-14,7.6),1.2,STEEL)
    panel(m,(3.1,-1,11,15.8,1.8),(4.1,.5,10,20.5,2),PINE)
    panel(m,(4,-12,-.3,15.4,1.5),(4.1,-11.8,-.7,17.8,1.6),HIDE)
    m.cylinder((0,14.1,21.6),2.7,2.7,2,"y",STEEL,14)
    m.cylinder((0,16.1,21.6),2.25,2.25,.6,"y",BULB,14)
    m.box(-1.4,-18,13.6,2.8,1.3,1.7,TAIL)
    # Two low struts leave daylight between the motorcycle and the tub.
    for y in (-10,7):
        tube(m,(-1.5,y,8),(-18,y,7.5),.85,STEEL)
    profile=[(-22,-15),(-10,-15),(-8,-10),(-8.5,6),(-12,13),
             (-15.5,16),(-19,13),(-23,6),(-24,-8)]
    m.solid([(x*.84-2.5,y*.86,6.3) for x,y in profile],[(x,y,10) for x,y in profile],PINE)
    m.solid([(x,y,10) for x,y in profile],[(x,y,14.3) for x,y in profile],IVORY)
    m.box(-21.8,-12.8,14.4,11,11,.65,DARK)
    m.box(-21,-12.5,15,9.7,2.2,4.8,HIDE)
    m.box(-20.8,-9.9,15,9.4,5.8,.85,HIDE)
    m.face([(-22,4.3,14.6),(-9.7,4.3,14.6),(-10.8,2.9,20.2),(-20.8,2.9,20.2)],GLASS)
    panel(m,(2.5,-10,5,13.3,1),(2,-8,3,14.8,1),PINE)
    # A raised curved mudguard directly above the outer wheel.
    m.box(-27.2,-9.4,13.3,4.4,12.4,1.5,PINE)
    m.box(-26,-.3,14.7,1.8,1.4,.8,AMBER)
    return m


if __name__ == "__main__":
    footprint=[(-21,-3),(-14,-5),(18,-4),(24,-2),(24,2),(15,21),(6,27),(-11,27),(-18,21),(-21,4)]
    bake(HERE,"SidecarMotorcycle",rig(),size=(92,102),wheels=WHEELS,lamp=(0,16.7,21.6),
         footprint=footprint,door=(32,-3),handling=dict(drive_speed=228,acceleration=378,
         braking=598,turn_speed=145,right_turn_factor=.84,enclosed_doors="false",single_headlamp="true"),
         inks=INKS,density=2,pose_model=rig,driver_scene="SidecarRider.tscn")
    bake_rider(HERE,rig(),INKS,seat=(0,-6.2,17.8),poses=[(3,0)],grip=GRIP)
