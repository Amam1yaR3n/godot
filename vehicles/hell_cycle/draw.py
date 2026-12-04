"""Long-fork Hell Cycle with skull headstock, vertebral spine and burning wheels."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageColor
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from driver_art import bake_rider
from draw_rider_covers import bake as bake_resident
from luxury_art import ALLOY, FRAME, RUBBER, wheels
from parked_vehicles import chain, tube
from vehicle_art import BULB, Model, panel, render_at_density, road_vehicle

IRON = ("#464951","#66656a","#918b87")
BONE = ("#847769","#b8aa91","#e1d2b4")
HIDE = ("#422d2e","#6b4239","#94604b")
DARK = "#39373a"
INKS = {"#574c47": BONE,"#36373e": IRON,"#392c2c": HIDE}
SEAT = (0,-7.5,15.8)
GRIP = (9,4.5,27)
AXLES = ((-22,10.5,8.5),(24.5,8.7,4.6))
SPOKE = ((.19,-.3),(.6,-.28),(.72,-.03),(.68,.17),(.45,.05),(.21,.25))
FIRE = ("#a63321","#e05a26","#ff9d35","#ffe393")


def chassis():
    m = Model()
    for s in (-1,1):
        chain(m,[(s*3.9,-22,10.5),(s*4.2,-13,9.5),(s*4.6,-2.5,4.6),
                 (s*4.2,7,4.6),(s*3.1,12.8,22.6)],1.16,IRON)
        tube(m,(s*3.2,24.5,8.7),(s*3.0,10.9,24),1.13,ALLOY)
        tube(m,(s*3.1,17.8,16.3),(s*3.1,10.9,24),1.47,BONE)
        chain(m,[(s*1.5,9.3,24),(s*4.2,8.8,25),(s*5.2,6.7,28.3),
                 (s*7,5.6,28.6),(s*9,4.5,27)],.88,ALLOY)
        tube(m,(s*7,5.7,28.3),(s*9.6,4.2,26.8),1.01,DARK)
        # Three separate rib pipes leave slender slits above the rear downpipe.
        for i in range(3):
            chain(m,[(s*3.7,3.8-i*1.4,15.8+i*.5),(s*(5.5+i*.46),2-i*1.4,11+i*1.65),
                     (s*(6.5+i*.38),-2.6-i*1.8,7.0+i*1.72),
                     (s*(6.55+i*.38),-11-i*1.6,8.7+i*1.8),
                     (s*(6.8+i*.38),-17.8-i*1.35,11.3+i*1.9)],1.03,ALLOY)
        m.cylinder((s*3.3-.4,.4,9.4),3.1,3.1,.8,"x",IRON,20)
        for y,tilt in ((-2.7,-1),(2.1,1)):
            tube(m,(s*1.5,y,10),(s*2.8,y+tilt*2.7,16.7),2.13,IRON)
            for i in range(4):
                start=(s*(1.7+i*.26),y+tilt*(.3+i*.62),11+i*1.38)
                end=(start[0]+s*.13,start[1]+tilt*.25,start[2]+.53)
                tube(m,start,end,2.4,BONE,sides=12)
        tube(m,(s*1.8,-3.2,6.5),(s*7,-3.3,6.1),.85,IRON)
        # A bridge between the seat and rear tire allows road color under the frame.
        chain(m,[(s*3.4,-8,13.3),(s*4.4,-14,17.8),(s*4.45,-19.5,21),
                 (s*4.2,-24,21.5)],1.04,BONE)
    panel(m,(2.3,-4.4,9.7,15,1.5),(3.9,-2.6,8.9,20.7,2),IRON)
    for i in range(7):
        y=-3+i*1.95
        z=20.4+i*.43
        panel(m,(2.8,y-1.1,y+1.2,z-1.7,.8),(1.45,y-.85,y+.85,z+1,.58),BONE)
    panel(m,(3.6,-13.9,-3.0,13.6,1.8),(4.3,-13.3,-3.6,15.9,2.1),HIDE)
    panel(m,(3.55,-15,-11.8,15,1),(3.05,-15.5,-13.7,18.1,.8),HIDE)
    # Brow, cheekbones and tapering jaw project ahead of both fork legs.
    panel(m,(1.35,11.8,14.7,19.5,.65),(3.3,10.7,15.0,22.7,1),BONE)
    panel(m,(3.3,10.7,15.0,22.7,1),(4.05,9.4,14.7,26.4,1.5),BONE)
    panel(m,(4.05,9.4,14.7,26.4,1.5),(2.05,10.1,13.7,28.4,1.1),BONE)
    for s in (-1,1):
        m.face([(s*.55,15.1,24.4),(s*2.75,15.08,25.35),(s*2.7,15.12,23.63),
                (s*1.42,15.25,23.3)],DARK)
        tube(m,(s*1.98,15.19,24.1),(s*1.98,15.42,24.1),.52,BULB,sides=10)
        for i in (0,1):
            tube(m,(s*(.6+i*.98),14.92,20.0),(s*(.6+i*.98),15.1,21.5),.27,IRON)
    m.face([(-.62,15.24,22.3),(0,15.28,23.5),(.62,15.24,22.3)],DARK)
    return m


def rolling(shell,phase):
    m=Model()
    m.append(shell,(1,0))
    for axle,r,width in AXLES:
        wheels(m,(0,(axle,),r,width),phase,SPOKE,7,metal=IRON,rim_fraction=.76)
    return m


def fire_sheet(vehicle):
    # Render only the visible fire pixels after the fork, tire and engine occlude them.
    size=(164,164)
    atlas=Image.new("RGBA",(size[0]*4,size[1]*8))
    colors={ImageColor.getrgb(c) for c in FIRE}
    for phase in range(4):
        m=Model()
        m.faces=list(vehicle.faces)
        for axle,r,width in AXLES:
            # Wrap narrow bands over the tread so both end-on views retain live fire.
            for i in range(32):
                a,b=tau*i/32,tau*(i+1)/32
                for side in (-1,1):
                    edge=width/2+.96
                    for outer,inner,color in ((edge,edge-1.18,FIRE[1]),(edge-1.18,edge-1.75,FIRE[2])):
                        m.face([(side*x,axle+r*1.065*cos(t),r+r*1.065*sin(t))
                                for x,t in [(outer,a),(inner,a),(inner,b),(outer,b)]],color)
            for i in range(3):
                a=.65+i*.91
                y,z= axle+r*cos(a),r+r*sin(a)
                x=(i-1)*width*.22
                rise=4+1.4*sin(i*2+phase*pi/2)
                for span,color,offset in ((1.0,FIRE[1],0),(.60,FIRE[2],.12)):
                    m.face([(x+u*span,y-v*.32+offset,z+v*span)
                            for u,v in [(-1.8,-.35),(1.7,-.35),(1.2,rise*.42),
                                        (.1+.55*sin(i+phase),rise),(-.63,rise*.6)]],color)
            for s in (-1,1):
                x=s*(width/2+1.06)
                def arc(a,rr):
                    return (x,axle+rr*cos(a),r+rr*sin(a))
                for i in range(40):
                    a,b=tau*i/40,tau*(i+1)/40
                    for lo,hi,color in ((.76,.83,FIRE[2]),(.83,.99,FIRE[1]),(.99,1.035,FIRE[0])):
                        m.face([arc(a,r*lo),arc(a,r*hi),arc(b,r*hi),arc(b,r*lo)],color)
                for i in range(6):
                    a=.22+i*.61
                    _,y,z=arc(a,r*.96)
                    sway=sin(phase*pi/2+i*1.57)
                    height=(3.6+3.0*sin(a)+.8*(i%2))*(1+.19*sway)
                    for shrink,col,offset in ((1,FIRE[0],0),(.78,FIRE[1],.11),(.48,FIRE[2],.23),(.23,FIRE[3],.33)):
                        xx=x+s*offset
                        m.face([(xx,y+dy*shrink,z+dz*shrink) for dy,dz in
                                [(2.75,-.4),(2.1,height*.38),(.35,height*.52),
                                 (-1.9+sway*.75,height*.8),(-4+sway*1.25,height),
                                 (-2.9,height*.48),(-3.9,height*.29),(-2.4,-.5)]],col)
        for h in range(8):
            frame=render_at_density(m,(h-2)*pi/4,size,INKS,2)[0]
            frame.putdata([p if p[:3] in colors else (0,0,0,0) for p in frame.getdata()])
            atlas.paste(frame,(phase*size[0],h*size[1]))
    atlas.save(HERE/"flames.png")


if __name__=="__main__":
    shell=chassis()
    model=rolling(shell,0)
    road_vehicle(HERE,"HellCycleBody",model,(0,(-22,24.5),9.6,5.4),half_width=7.1,
                 rear=-32.5,front=33.2,lamp=(0,15.3,24.1),door_y=-7.5,speed=319,acceleration=485,
                 brake=598,turn=125,frame_size=FRAME,density=2,inks=INKS,rubber=RUBBER,
                 pose_model=lambda phase:rolling(shell,phase),compact_rolling=True,authored_contacts=True,
                 enclosed=False,single_lamp=True,driver_scene="HellRider.tscn")
    bake_rider(HERE,model,INKS,seat=SEAT,grip=GRIP,poses=[(1,0)])
    bake_resident(HERE,model,SEAT,GRIP,"rider.png","art/rolling.png")
    fire_sheet(model)
