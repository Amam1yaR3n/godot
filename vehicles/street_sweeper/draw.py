"""Compact municipal sweeper. Both rotary brushes sweep in toward the intake."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires
from parked_vehicles import tube

CAB = ("#b8ab91","#d6c7ab","#ede0c3")
BIN = ("#6b8a7e","#87a598","#afc3a9")
BRISTLES = ("#686274","#807989","#a49aaa")
WHEELS = (10.3,(-13,12),5.7,4)


def brush(model, side, phase):
    x,y=side*12.7,24
    tube(model,(side*7,15.8,7.4),(x,y,5.2),1.35,STEEL)
    bottom=[]
    top=[]
    for i in range(16):
        a=tau*i/16+side*phase
        bottom.append((x+6.1*cos(a),y+6.1*sin(a),.7))
        top.append((x+4.4*cos(a+.10),y+4.4*sin(a+.10),3.8))
    for i in range(16):
        j=(i+1)%16
        model.face([bottom[i],bottom[j],top[j],top[i]],BRISTLES[(i%5)%3])
    model.cylinder((x,y,3.65),4.5,4.5,.85,"z",BRISTLES,16)
    model.cylinder((x,y,4.45),1.75,1.75,1.2,"z",STEEL,12)


def sweeper(phase):
    m=Model()
    tires(m,*WHEELS)
    panel(m,(10.4,-20,18,5,2),(11.6,-20.5,18.3,10.4,2),DARK)
    panel(m,(10.8,-1.8,18.4,10,1.5),(11.2,-2,18,16.3,1.8),CAB)
    cabin(m,(11.1,-2,18,16.1),(9.9,-2,15.2,31.3),CAB,CAB)
    panel(m,(9.6,-20.8,-2.5,10.4,2),(11.5,-21.3,-2.5,16.1,1.8),BIN)
    panel(m,(11.5,-21.3,-2.5,16,1.8),(10.8,-20,-2.5,32.4,2.5),BIN)
    mirrors(m,11,13,20,CAB)
    for side in (-1,1):
        x=side*5.0
        m.box(x-3.2,-16.7,32.4,6.4,9,.65,DARK)
        for y in (-15,-12.7,-10.4):
            m.box(x-2.6,y,33.05,5.2,.85,.3,STEEL)
        m.box(side*7.7-1.7,18,12,3.4,.8,2.8,BULB)
        m.box(side*8.5-1.3,-21.5,11,2.6,.7,2,TAIL)
        # Moving wheel studs on the exposed outer faces of both solid hubs.
        for y in WHEELS[1]:
            for i in range(3):
                a=phase+tau*i/3
                m.box(side*13.1-.2,y+1.65*cos(a)-.45,5.7+1.65*sin(a)-.45,.4,.9,.9,DARK)
        brush(m,side,phase)
    m.box(-4,18.2,11.1,8,.5,2.4,DARK)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"StreetSweeper",sweeper(0),WHEELS,half_width=18.8,rear=-21.7,front=30.2,
                 lamp=(7.7,18.8,13.4),door_y=7,speed=115,acceleration=187,brake=423,turn=182,
                 height=35,inks={"#897d68":CAB,"#587369":BIN,"#544f5c":BRISTLES},
                 density=2,pose_model=sweeper)
