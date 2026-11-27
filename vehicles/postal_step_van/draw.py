"""Walk-through island post van. The retracted sliding door exposes two steps."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB,DARK,STEEL,Model,mirrors,panel,road_vehicle,tires
from commercial_art import IVORY,NAVY,rear_doors,rear_lights
from driver_art import bake_rider,wheel_holds,write_steering_scene
from parked_vehicles import GLASS,tube

CREAM=("#bba98d","#d9c6a5","#eddec0")
RED=("#995b53","#ba776c","#ce9482")
WHEELS=(14.2,(-21.8,21.9),6.5,4.4)
WHEEL=(-6.6,19,23.2)


def postal():
    m=Model()
    tires(m,*WHEELS)
    m.box(-10,-32.2,7.2,20,63.4,3.8,DARK)
    m.box(-15,-32.2,9.2,30,32.5,26.6,CREAM)
    m.box(11.9,-.4,9.2,3.1,25.9,26.6,CREAM)
    m.box(-15,15.4,10.3,30,15.7,9.8,CREAM)
    for s in (-1,1):
        for back,front in [(-32,.25),((15.4 if s<0 else 0),30.9)]:
            m.box(s*15-.25,back,16,.5,front-back,2.3,NAVY)
            m.box(s*15-.25,back,13.9,.5,front-back,1,RED)
        x=s*15.35
        m.face([(x,y,z) for y,z in [(-29,26.6),(-7,26.6),(-12,24.2),(-24,24.2)]],NAVY)
        m.box(x-.25,-22.2,23.2,.5,10.5,6,NAVY)
        m.face([(s*15.7,y,z) for y,z in [(-21.1,28),(-12.5,28),(-16.8,25.2)]],IVORY)
    m.box(-7,-.3,10.4,18.6,15.9,2.1,DARK)
    m.box(-15,.25,5.2,5.8,14.8,1.8,STEEL)
    m.box(-11.3,.25,7.6,4.5,14.8,1.7,STEEL)
    tube(m,(-14.5,.6,14),(-14.5,.6,25),.64,STEEL)
    # Front ring, center post and the closed passenger door glass.
    wind=[(-14,29.8,20),(14,29.8,20),(13.6,24.7,34),(-13.6,24.7,34)]
    m.face(wind,CREAM)
    for lo,hi in [(-12.8,-.7),(.7,12.8)]:
        m.face([(lo,29.67,21),(hi,29.67,21),(hi*.97,25.25,33),(lo*.97,25.25,33)],GLASS)
    for s in (-1,1):
        m.face([(s*14.8,y,z) for y,z in [(15.4,20),(29.3,20),(24.8,34.2),(15.4,34.2)]],CREAM)
        m.face([(s*15.1,y,z) for y,z in [(16.6,21.2),(27.3,21.2),(23.8,33),(16.6,33)]],GLASS)
    m.face([(15.25,y,z) for y,z in [(1,21),(13.6,21),(13.6,33),(1,33)]],GLASS)
    m.box(-10.6,8,12.4,8.3,8.8,3.4,DARK)
    m.box(-10.6,7.4,14.9,8.3,1.9,8.1,DARK)
    m.cylinder(WHEEL,2.7,2.7,1,"y",DARK,12)
    panel(m,(15.4,-32.5,25.5,34,2),(14.8,-31.4,24.4,37.1,2.2),CREAM)
    rear_doors(m,13.2,-32.8,11.1,33.2,CREAM)
    for s in (-1,1):
        m.face([(s*6.5+x,-33,z) for x,z in [(-4,23),(4,23),(4,30),(-4,30)]],GLASS)
        m.cylinder((s*10.8,30.8,15.8),2.05,2.05,1.1,"y",BULB,12)
    m.box(-5,30.9,12.4,10,1,2.5,DARK)
    mirrors(m,14.2,22,23.6,DARK)
    rear_lights(m,14.3,-33.4,10)
    return m


if __name__=="__main__":
    m=postal()
    inks={"#8e806b":CREAM,"#7e4d46":RED,"#2d3b46":NAVY}
    road_vehicle(HERE,"PostalStepVan",m,WHEELS,half_width=16.9,rear=-33.5,front=32,
                 lamp=(10.8,31.9,15.8),door_y=7,speed=178,acceleration=310,brake=525,
                 turn=145,height=38,inks=inks,enclosed=False,driver_scene="PostalDriver.tscn")
    holds=[wheel_holds(WHEEL,2.7,0,2.7,a) for a in (0,-25,25)]
    bake_rider(HERE,m,inks,seat=(-6.6,12.2,15.8),poses=[(-2,0)]*3,hand_poses=holds,
               torso_height=10.8,body_scale=.81,shell_density=1,half_width=44)
    write_steering_scene(HERE,"PostalDriver",holds,body_scale=.81,shell_density=1)
