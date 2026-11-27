"""Coast TV outside-broadcast van with roof dish, feed horn and tied-down ladder."""
from math import cos,sin,tau
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import DARK, STEEL, Model, panel, road_vehicle, tires
from commercial_art import ALLOY, IVORY, NAVY, cab, rear_doors, rear_lights
from parked_vehicles import GLASS, tube

BLUE=("#4b7488","#60869a","#859fa7")
DISH=("#a5a69b","#c6c8b8","#e3dfcb")
WHEELS=(14.8,(-23,21),6.8,4.6)


def broadcast():
    m=Model()
    tires(m,*WHEELS)
    panel(m,(14.4,-35.1,33.5,7,2),(16.1,-35.5,33.8,13,2),NAVY)
    cab(m,15.6,7,33.1,IVORY,sill=22.2,top=35.1)
    panel(m,(15.8,-35,7.6,12.7,2),(15.4,-34.5,7.4,35.2,2),IVORY)
    panel(m,(15.6,-34.8,25.2,35,2),(14.8,-34.2,24.8,37,2.3),IVORY)
    for s in (-1,1):
        m.box(s*15.8-.26,-31,18,.52,25.6,12,BLUE)
        pts=[(-28,21),(-21,25),(-17,27),(-13,26),(-15.7,24.8),(-19,25),(-21,23.3),(-16,23.5),(-12.2,25),(-17.1,21.4),(-23,22)]
        m.face([(s*16.18,y,z) for y,z in pts],IVORY)
        m.box(s*15.8-.35,3,19,.7,1.3,3.5,DARK)
    rear_doors(m,13,-35.5,14.2,32.7,IVORY)
    for x in (-6.4,5.8):
        m.face([(x+u,-35.65,z) for u,z in [(-4.2,22.5),(4.2,22.5),(4.2,30),(-4.2,30)]],GLASS)
    rear_lights(m,15.6,-36.5,12.5)
    for x in (6.3,11.9):
        tube(m,(x,-27,39.4),(x,13.5,39.4),.7,ALLOY)
    for y in range(-25,14,5):
        tube(m,(6.3,y,39.4),(11.9,y,39.4),.55,ALLOY)
    for y in (-22,9):
        m.box(5.6,y,39.7,7.1,1.45,.7,NAVY)
    for x in (7.4,12.1):
        tube(m,(x,-35.9,13),(x,-35.9,36.6),.65,ALLOY)
    for z in (15,20,25,30,35):
        tube(m,(7.4,-36.1,z),(12.1,-36.1,z),.54,ALLOY)
    m.box(-8,-15,37.1,7,8,2.1,ALLOY)
    tube(m,(-4.5,-11,39),(-4.5,-10,41.8),1.4,DARK)
    center=(-4.5,-10,41)
    rim=[(center[0]+9.3*cos(i*tau/24),center[1]+9.3*sin(i*tau/24),
          center[2]+2.6+1.8*sin(i*tau/24)) for i in range(24)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        m.face([center,a,b],DISH)
        tube(m,a,b,.42,ALLOY)
    tube(m,(-4.5,-5.8,42.5),(-4.5,-10.3,46.3),.58,DARK)
    m.cylinder((-4.5,-10.3,46.05),1.25,1.25,.9,"z",ALLOY,10)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"BroadcastVan",broadcast(),WHEELS,half_width=17.1,rear=-36.7,front=34.5,
                 lamp=(12,33.9,16.5),door_y=16,speed=213,acceleration=298,brake=546,
                 turn=125,height=48,inks={"#405f6d":BLUE,"#7d8076":DISH+IVORY,"#303c4c":NAVY})
