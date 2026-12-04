"""G 63 AMG 6x6. Three portal axles, stepped tandem fenders and an open timber-lined bed."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, Model, cabin, mirrors, panel
from luxury_art import ALLOY, bake_car, side_face, tube
from parked_vehicles import chain, GLASS, WINDOW_OUTLINES

SAND = ("#916c4e","#bd9668","#dfbc88")
LIP = ("#595859","#767472","#97958b")
TRIM = "#414546"
WOOD = ("#8a6c53","#ab8966","#c3a07a")
TINT = ("#485762","#687c83","#879a9b")
WHEELS = (18.2,(-40,-17,35),9.35,5.8)
SPOKE = ((.14,-.47),(.48,-.21),(.53,-.12),(.53,.10),(.37,.26),(.15,.35))


def fender(m,s,axle):
    path=[(-11.6,12.5),(-10.4,17.3),(-7.1,21.2),(6.8,21.2),(10.5,17.6),(11.6,12.7)]
    for (y,z),(v,h) in zip(path,path[1:]):
        side_face(m,s,[(18,axle+y,z+.7),(21.7,axle+y,z),(21.7,axle+v,h),(18,axle+v,h+.7)],LIP)
        side_face(m,s,[(21.7,axle+y,z),(21.7,axle+v,h),(21.7,axle+v*.93,h-2),
                       (21.7,axle+y*.93,z-2)],LIP[0])


def six_by_six():
    m=Model()
    # The dark ladder frame and differential housings remain visible beneath the sill.
    for x in (-9,9):
        m.box(x-1.3,-49,9.6,2.6,96,3.7,TRIM)
    for axle in WHEELS[1]:
        tube(m,(-17.5,axle,9.8),(17.5,axle,9.8),1.1,TRIM)
        m.box(-3,axle-1.9,8.2,6,3.8,3.6,TRIM)
    panel(m,(17.4,-51,48,12.2,1.8),(18.5,-51,48,19.7,2),SAND)
    panel(m,(18,-14.2,48,19.7,1.4),(18,-14.2,47.6,24.9,1.8),SAND)
    cabin(m,(17.7,-13.7,25.2,25),(16.2,-12.6,19.6,39),SAND,SAND,(.48,))
    for index,(vertices,material) in enumerate(m.faces):
        if material==GLASS:
            m.faces[index]=(vertices,TINT)
        elif material=="#bed0cf":
            m.faces[index]=(vertices,"#a1b1ad")
    WINDOW_OUTLINES[TINT]=(70,84,89,255)
    for x in (-10,-4,4,10):
        m.box(x-.4,-9.6,40.65,.8,26,.55,"#c6a574")
    panel(m,(14,24.8,46.5,24.9,1.9),(12,25.3,44.7,26.4,2.2),SAND)
    panel(m,(8,25,42,26.35,1.2),(6.4,26.6,39.9,27.45,1.1),SAND)
    # Lowered bed floor is surrounded by four real walls, so the far rail hides behind cargo sides.
    m.box(-16.4,-49.6,19.75,32.8,34,1,WOOD)
    for x in (-12,-8,-4,0,4,8,12):
        m.box(x-.16,-49,20.76,.32,33,.16,"#957658")
    for s in (-1,1):
        m.box(s*17.6-.9,-50.8,19.6,1.8,37.2,5.9,SAND)
        m.box(s*16.5-.3,-49.6,20.8,.6,35.2,3.7,WOOD)
        m.box(s*17.65-1.1,-50.2,25.5,2.2,36,1,ALLOY)
        for axle in WHEELS[1]:
            fender(m,s,axle)
        for y in (-11.7,6):
            m.box(s*18.24-.44,y,15.6,.88,.55,9,"#856e58")
            m.box(s*18.35-.55,y+1.3,22.2,1.1,3.2,1.05,TRIM)
            for hinge in (16.8,22.2):
                m.box(s*18.41-.35,y+15,hinge,.7,.88,1.55,LIP)
        m.box(s*19.45-1.35,-6.5,11,2.7,30.2,1.65,ALLOY)
        m.box(s*19.5-.3,-6.3,12.7,.6,29.7,.25,TRIM)
        m.box(s*16-1.1,42.5,25,2.2,2.7,1.65,AMBER)
        m.box(s*13.7-3.2,47.6,18.3,6.4,.9,6.2,TRIM)
        m.cylinder((s*13.7,48.62,21.45),2.27,2.27,.36,"y",BULB,20)
        m.box(s*13-2.7,-52,16.1,5.4,.9,2.2,"#b55d4d")
    m.box(-17.5,-51.5,19.7,35,1.8,5.6,SAND)
    m.box(-15,-50,20.7,30,.7,3.7,WOOD)
    for y,height in ((-17.9,37.1),(-43.8,33.4)):
        chain(m,[(-16.1,y,25.6),(-15.5,y+1,height-1.7),(-13.8,y+1.3,height),
                 (13.8,y+1.3,height),(15.5,y+1,height-1.7),(16.1,y,25.6)],1.12,ALLOY)
    m.box(-9.65,47.75,16.5,19.3,1.1,8,TRIM)
    for z in (19.0,22.05):
        m.box(-8.8,48.92,z,17.6,.32,.8,ALLOY)
    m.cylinder((0,49.2,20.8),2.85,2.85,.35,"y",ALLOY,20)
    m.cylinder((0,49.58,20.8),2.18,2.18,.22,"y",TRIM,20)
    for i in range(3):
        a=pi/2+i*tau/3
        tube(m,(0,49.93,20.8),(2.2*cos(a),49.93,20.8+2.2*sin(a)),.32,ALLOY,sides=6)
    for y in (-52.5,47.5):
        panel(m,(17.5,y,y+2.9,12,1.1),(19,y,y+2.9,15.9,1),LIP)
    m.box(-6.6,49.8,11,13.2,1.15,3.45,ALLOY)
    for x in (-4,0,4):
        m.box(x-.65,51.02,12,1.3,.2,1,TRIM)
    mirrors(m,18.3,18.5,27.4,LIP)
    return m


if __name__ == "__main__":
    bake_car(HERE,"MercedesG636x6",six_by_six(),WHEELS,SPOKE,5,rim=.57,hub=.19,lugs=True,
             half_width=21.8,rear=-53,front=51,lamp=(13.7,48.8,21.45),door_y=12,
             speed=256,acceleration=315,brake=548,turn=97,
             inks={"#6d5747":SAND,"#43494b":LIP,"#3d4a50":TINT,"#725d4f":WOOD})
