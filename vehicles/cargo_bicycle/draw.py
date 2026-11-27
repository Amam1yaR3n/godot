"""Long-john bicycle in two shop loads. Both use the same crank and handlebar geometry."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, Model, panel, road_vehicle
from beach_cruiser.draw import RUBBER, SADDLE, hoops
from draw_beach import chain, tube
from driver_art import bake_rider

RED = ("#805652","#a76b5e","#c98a74")
WOOD = ("#947550","#bb9262","#dab581")
PAPER = ("#ae9267","#cdb48a","#ead4a9")
CRUST = ("#b68148","#d4a35d","#ecd08a")
WHEELS = (0,(-20,25.5),7.5,1.9)
GRIP = (6,-3,24.6)
INKS = {"#67433f":RED,"#72583f":WOOD,"#856f53":PAPER,"#8d683c":CRUST}


def bicycle(phase=0, fruit=False):
    m=Model()
    hoops(m,-20,phase)
    front=Model()
    hoops(front,0,phase)
    for pts,mat in front.faces:
        m.face([(x*.9,25.5+y*.82,z*.82) for x,y,z in pts],mat)
    for s in (-1,1):
        chain(m,[(s*1.3,-20,7.5),(0,-11.5,17),(0,-7.6,7.5),(s*1.3,-20,7.5)],.7,RED)
        tube(m,(s*1.3,25.5,6.2),(0,23.1,14),.7,RED)
        tube(m,(0,-1.1,22.4),(s*GRIP[0],*GRIP[1:]),.64,STEEL)
        a=phase if s>0 else phase+pi
        pedal=(s*2.15,-7.6+2.9*cos(a),7.5+2.9*sin(a))
        tube(m,(s*1.85,-7.6,7.5),pedal,.43,STEEL)
        m.box(pedal[0]-1.05,pedal[1]-.8,pedal[2]-.35,2.1,1.6,.7,DARK)
    chain(m,[(0,-12,21),(0,-7.6,7.5),(0,-.7,9),(0,1,5.8),(0,21,5.8),(0,23.1,14)],.87,RED)
    tube(m,(0,-1.6,8.5),(0,-1.1,23),.78,RED)
    m.box(-2.5,-15,20.3,5,5.6,1.6,SADDLE)
    panel(m,(6,1.3,20.8,6.2,.8),(8.55,.2,22.5,16.1,.8),WOOD)
    m.box(-7.65,1.4,16,15.3,20,.3,"#866647")
    for z,w,back,nose in [(9,6.85,1,21.35),(14,8.2,.3,22.4)]:
        for s in (-1,1):
            m.box(s*w-.26,back,z,.52,nose-back,1.05,RED)
        m.box(-w,nose,z,w*2,.45,1.05,RED)
    if fruit:
        for x,y,col in [(-4,5,"#b87949"),(0,5,"#d29658"),(4,7,"#a8a45e"),
                        (-4,11,"#c98a51"),(0,12,"#dca45d"),(4,13,"#acaa61"),
                        (-3,18,"#d29b53"),(2,18,"#ab9f59")]:
            m.cylinder((x,y,16.1),2.35,1.9,2.6,"z",col,8)
            m.box(x-.4,y-.3,18.6,.8,.6,.7,DARK)
    else:
        for x,y in [(-3.8,7),(3.6,14)]:
            m.box(x-2.8,y-3.1,16,5.6,6.2,4,PAPER)
            for dx,dy,h in [(-1.3,0,6.5),(1.3,1,5)]:
                tube(m,(x+dx,y+dy,18.8),(x+dx+.7,y+dy-.9,18.8+h),1.3,CRUST)
    m.cylinder((0,22.7,14.1),1.35,1.35,1.2,"y",STEEL,12)
    m.cylinder((0,23.85,14.1),1,1,.4,"y",BULB,10)
    return m


def build(directory,name,fruit):
    def pose(phase):
        return bicycle(phase,fruit)
    road_vehicle(directory,name,pose(0),WHEELS,half_width=8.7,rear=-28,front=32,
                 lamp=(0,24.2,14.1),door_y=-10,speed=150,acceleration=202,brake=495,
                 turn=139,height=45,density=2,inks=INKS,pose_model=pose,rubber=RUBBER,
                 combustion=False,enclosed=False,single_lamp=True,driver_scene="CargoRider.tscn")
    poses=[(8+1.6*sin(tau*i/12)**2,.9*sin(tau*i/12)) for i in range(12)]
    bake_rider(directory,pose(0),INKS,seat=(0,-12.1,21.9),grip=GRIP,poses=poses,
               half_width=48,above_anchor=110,sheet="pedaling.png")


if __name__ == "__main__":
    build(HERE,"CargoBicycle",False)
    build(HERE.parent/"market_cargo_bicycle","MarketCargoBicycle",True)
