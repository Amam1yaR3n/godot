"""Long-fork boulevard cruiser with a stepped saddle, strapped bags and twin exhausts."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, motorcycle_wheel, panel, road_vehicle
from parked_vehicles import tube
from driver_art import bake_rider

PETROL = ("#36575c","#4d7376","#72928c")
HIDE = ("#8a604b","#aa7857","#c7976b")
BUCKLE = "#d5b48a"
WHEELS = (0,(-19,20.8),7.6,4)
GRIP = (8.8,5.6,23.9)
INKS = {"#30484e":PETROL,"#6b4e40":HIDE}


def motorcycle(phase=0):
    m=Model()
    motorcycle_wheel(m,-19,7.6,5.2,phase)
    motorcycle_wheel(m,20.8,7.6,3.6,phase)
    for s in (-1,1):
        tube(m,(s*2,-19,7.6),(s*2.8,1,10),1,STEEL)
        tube(m,(s*2.5,20.8,7.6),(s*2.7,11,23),.95,STEEL)
        tube(m,(0,10.8,22),(s*4.1,8.2,24.4),.8,STEEL)
        tube(m,(s*4.1,8.2,24.4),(s*GRIP[0],*GRIP[1:]),.78,DARK)
        tube(m,(s*6,7.6,24.3),(s*8.2,8.2,28),.45,STEEL)
        m.cylinder((s*8.2,7.7,28),1.55,1.55,1,"y",STEEL,12)
        # Polished cooling fins lie across the two cylinder heads.
        for y,tilt in ((-.5,-1),(3.9,1)):
            tube(m,(s*2.8,y,9.6),(s*3.4,y+2.2*tilt,15.6),1.8,STEEL)
            for step in (0,1,2):
                m.box(s*3.4-.55,y+(step*.65+.6)*tilt-1.55,12+step*1.2,1.1,3.2,.55,DARK)
        tube(m,(s*4.2,3,10.3),(s*4.7,-.6,6.7),.85,STEEL)
        tube(m,(s*4.7,-.6,6.7),(s*4.9,-22.8,6.5),1.35,STEEL)
        m.box(s*5.5-1.4,2.4,6.6,2.8,4.6,1,DARK)
        # A pair of separate leather panniers straddles the rear fender.
        m.box(s*6.05-1.8,-23,9.4,3.6,12,6.3,HIDE)
        m.box(s*6.05-2,-23.25,14.6,4,12.5,2,HIDE)
        m.box(s*6.05-2.12,-18.6,15.95,4.24,1.65,.9,BUCKLE)
        m.box(s*8.1-.22,-18.6,11.2,.44,1.65,5.5,BUCKLE)
        m.box(s*8.1-.38,-18.8,12.4,.76,2.1,1,STEEL)
    panel(m,(2.1,-2,10.4,15.4,1.4),(4.7,-1,8.3,20.2,2.4),PETROL)
    panel(m,(4.7,-1,8.3,20.2,2.4),(2.4,.5,6.5,21.5,1.6),PETROL)
    m.cylinder((0,5.4,21.5),1,1,.5,"z",STEEL,12)
    panel(m,(3.4,-14,-2.3,13.5,1.6),(4.3,-13,-2,16.3,2.2),HIDE)
    panel(m,(3,-21,-13,16,1.3),(3.4,-20.4,-13,18.1,1.8),HIDE)
    panel(m,(2.2,16.5,25.4,14.4,1.3),(1.8,17.7,24.4,15.5,1.3),PETROL)
    m.cylinder((0,11.8,22),2.9,2.9,3,"y",STEEL,16)
    m.cylinder((0,14.7,22),2.35,2.35,.7,"y",BULB,16)
    for s in (-1,1):
        m.box(s*3.6-.7,13.8,20.1,1.4,1.3,1.4,AMBER)
    m.box(-1.7,-23,14.8,3.4,1,1.8,TAIL)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"CruiserMotorcycle",motorcycle(),WHEELS,half_width=8.5,rear=-27,front=29,
                 lamp=(0,15.4,22),door_y=-6,speed=286,acceleration=420,brake=580,turn=116,
                 height=42,density=2,inks=INKS,pose_model=motorcycle,single_lamp=True,
                 enclosed=False,driver_scene="CruiserMotorcyclist.tscn")
    bake_rider(HERE,motorcycle(),INKS,seat=(0,-7.6,16.3),grip=GRIP,poses=[(1,0)])
