"""Compact crew cab with a strapped rescue board and an asymmetrical torpedo buoy."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB,DARK,STEEL,Model,cabin,mirrors,panel,road_vehicle,tires
from commercial_art import IVORY,rear_lights
from parked_vehicles import tube

SAND=("#ba9658","#dbb66e","#ebcd91")
RED=("#9f5149","#c46a59","#df8971")
WHEELS=(15.2,(-21.6,21.8),7.6,4.9)


def rescue():
    m=Model()
    tires(m,*WHEELS)
    panel(m,(14.1,-35.2,34.8,7,2.4),(16,-35.4,35.2,14.4,2),SAND)
    panel(m,(15.5,-9.3,34.8,14,2),(15.2,-9,33.8,19.3,2.4),SAND)
    cabin(m,(15,-9.1,20.2,19.1),(13.3,-7.6,13.6,32.1),IVORY,IVORY,(.47,))
    m.box(-13.4,-33.8,14.5,26.8,24,1,DARK)
    for s in (-1,1):
        m.box(s*14.8-.9,-35,14.3,1.8,25.6,6.2,SAND)
        for y in (-30.7,-13):
            tube(m,(s*12.2,y,16),(s*12.2,y,30.2),.85,STEEL)
        for y in (-5,8.6):
            m.box(s*15.3-.42,y,17.6,.84,2.8,.9,DARK)
        m.box(s*15.4-.3,10.8,14.3,.6,5.2,1.55,RED)
        m.box(s*15.4-.3,12.6,12.5,.6,1.6,5.1,RED)
        m.box(s*11.2-2,34.5,14.8,4,.95,2.6,BULB)
    m.box(-14.8,-35.5,14.2,29.6,1.4,6.4,SAND)
    for y in (-30.7,-13):
        tube(m,(-12.2,y,30.2),(12.2,y,30.2),.85,STEEL)
    outline=[(0,-42.5),(2.4,-41),(4.2,-36.5),(5,-27),(4.7,-16),(3.8,-9),(2,-5),(-2,-5),(-3.8,-9),(-4.7,-16),(-5,-27),(-4.2,-36.5),(-2.4,-41)]
    m.solid([(x,y,31) for x,y in outline],[(x,y,32.3) for x,y in outline],IVORY)
    m.face([(x,y,32.37) for x,y in [(0,-42.2),(1.3,-40.7),(1.3,-5.1),(-1.3,-5.1),(-1.3,-40.7)]],RED)
    for y in (-30.7,-13):
        m.box(-5,y-.65,32.4,10,1.3,.6,DARK)
    # Short loop clear of the buoy, rather than a painted mark on its side.
    for a,b,r,material in [((-16.6,-29,21),(-16.6,-25.8,21),2.1,RED),
                           ((-16.6,-25.8,21),(-16.6,-17.5,21),2.65,RED),
                           ((-16.6,-17.5,21),(-16.6,-15.2,21),1.7,RED),
                           ((-16.6,-23.8,21),(-16.6,-22.5,21),2.76,IVORY)]:
        tube(m,a,b,r,material)
    for a,b in zip([(-16.6,-15.4,21),(-17.4,-12.5,17.4),(-17.2,-13.2,15.8)],
                   [(-17.4,-12.5,17.4),(-17.2,-13.2,15.8),(-16.6,-15.4,20.6)]):
        tube(m,a,b,.45,IVORY)
    mirrors(m,15.2,13.4,22.3,DARK)
    m.box(-14.4,34.7,9.1,28.8,2,2.5,DARK)
    m.box(-5,35.15,13,10,.7,3,DARK)
    m.box(-1.2,23.7,19.4,2.4,6,.24,RED)
    m.box(-3,25.5,19.42,6,2.4,.24,RED)
    rear_lights(m,15,-35.8,13)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"LifeguardPickup",rescue(),WHEELS,half_width=18,rear=-42.8,front=36.8,
                 lamp=(11.2,35.5,16.1),door_y=7,speed=223,acceleration=392,brake=567,
                 turn=150,height=34,inks={"#927746":SAND,"#85473f":RED,"#898477":IVORY})
