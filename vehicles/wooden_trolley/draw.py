"""Open-sided rubber-tired trolley, arched roof, brass end rails and cross benches."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB,DARK,STEEL,TAIL,Model,panel,road_vehicle,tires
from driver_art import bake_rider,wheel_holds,write_steering_scene
from parked_vehicles import GLASS,tube

GREEN=("#42695a","#5e8170","#819e88")
WOOD=("#98673f","#ba8656","#d3a472")
DECK=("#77614d","#997957","#b18e66")
ROOF=("#bcaa8a","#d8c6a3","#efdfbe")
BRASS=("#a7814a","#c6a361","#e0bf7d")
WHEELS=(15.1,(-26,26),7.4,5)
WHEEL=(5.4,25,24.6)


def canopy(m,width,rear,front,base,curve):
    for start,end in zip(curve,curve[1:]):
        x,z=start
        u,v=end
        m.solid([(x*width,rear,base),(u*width,rear,base),(u*width,front,base),(x*width,front,base)],
                [(x*width,rear,base+z),(u*width,rear,base+v),(u*width,front,base+v),(x*width,front,base+z)],ROOF)


def trolley():
    m=Model()
    tires(m,*WHEELS)
    panel(m,(15,-40.2,39,7.2,2),(16.7,-40.8,39.7,13.6,2),GREEN)
    m.box(-16.2,-40.1,13.6,32.4,78.7,1.5,DECK)
    m.box(-15.5,28.4,14.7,31,6.8,8.1,GREEN)
    for s in (-1,1):
        for end in (-1,1):
            a,b=(-39.6,-32.2) if end<0 else (32.6,38.4)
            for y in (a,b):
                tube(m,(s*15.1,y,15),(s*15.1,y,24.8),.78,BRASS)
            tube(m,(s*15.1,a,24.8),(s*15.1,b,24.8),.78,BRASS)
        for y in (-29,-14,1,16,30):
            m.box(s*14.7-.85,y-.85,14.9,1.7,1.7,35.3,WOOD)
            m.box(s*14.7-1.15,y-1.15,47.2,2.3,2.3,3.1,WOOD)
        m.cylinder((s*10.7,35.1,18.3),2.2,2.2,.9,"y",BULB,12)
        m.box(s*11-1.2,-40.8,10.1,2.4,.9,1.9,TAIL)
    for y in (-25.5,-11,3.6):
        for x in (-9,9):
            m.box(x-1,y-3,15,2,5.5,3,STEEL)
        m.box(-12.4,y-3.3,18,24.8,6.6,1.6,WOOD)
        m.box(-12.4,y-4.3,19.4,24.8,1.6,4.2,WOOD)
    m.box(1.2,15.1,16,8.4,7.4,3.7,WOOD)
    m.box(1.2,14,19.5,8.4,2.1,6.1,WOOD)
    m.cylinder(WHEEL,2.8,2.8,1,"y",DARK,12)
    glass=[(-12.4,30.1,23),(12.4,30.1,23),(12.4,30.1,38.3),(-12.4,30.1,38.3)]
    m.face(glass,GLASS)
    for a,b in zip(glass,glass[1:]+glass[:1]):
        tube(m,a,b,.75,WOOD)
    canopy(m,17.4,-31.8,32.2,50,[(-1,.9),(-.85,2.5),(-.53,3.8),(0,4.4),(.53,3.8),(.85,2.5),(1,.9)])
    canopy(m,4.5,-24,23,54.1,[(-1,.3),(-.72,1.9),(0,2.35),(.72,1.9),(1,.3)])
    for y in range(-21,21,4):
        m.box(-2.35,y,56.35,4.7,1.2,.45,DARK)
    return m


if __name__=="__main__":
    m=trolley()
    inks={"#365448":GREEN,"#79553c":WOOD,"#675441":DECK,"#92816a":ROOF,"#8e713f":BRASS}
    road_vehicle(HERE,"WoodenTrolley",m,WHEELS,half_width=17.6,rear=-41.3,front=40.2,
                 lamp=(10.7,36,18.3),door_y=27,speed=149,acceleration=168,brake=376,
                 turn=91,height=58,inks=inks,enclosed=False,driver_scene="TrolleyDriver.tscn")
    holds=[wheel_holds(WHEEL,2.8,0,2.8,a) for a in (0,-26,26)]
    bake_rider(HERE,m,inks,seat=(5.4,18.2,19.8),poses=[(-2,0)]*3,hand_poses=holds,
               torso_height=10.8,body_scale=.84,shell_density=1,half_width=58)
    write_steering_scene(HERE,"TrolleyDriver",holds,body_scale=.84,shell_density=1)
