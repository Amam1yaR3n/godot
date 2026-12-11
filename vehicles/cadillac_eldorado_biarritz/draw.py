"""1959 Eldorado Biarritz, with a two-row open tub and paired rocket tail lamps."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, Model, panel
from collector_panels import Skin
from luxury_art import arch, bake_car, tube
from driver_art import bake_rider, wheel_holds, write_steering_scene

PINK = ("#ba7281","#e28fa0","#f5b2ba")
CHROME = ("#75747c","#b9b7b4","#e6e1d4")
CREAM = ("#b29882","#e1cdb0","#f7e7cb")
CARMINE = ("#663e4b","#9d5056","#d46766")
WHEEL = (17.35,(-28,29),7.5,4.1)
SPOKE = ((.15,-.17),(.53,-.21),(.58,-.04),(.19,.09))
INKS = {"#855562":PINK,"#665a58":CHROME,"#887565":CREAM}
STEERING = (7.3,7.8,20.2)


def seats(m, back):
    m.part("#917967")
    panel(m,(14.8,back,back+9.4,11.9,1.3),(15,back+.3,back+9.1,14.8,1.5),CREAM)
    for side in (-1,1):
        x0,x1 = sorted((.25*side,14.6*side))
        lower = [(x0,back+1.8,13),(x1,back+1.8,13),(x1,back+4.4,13),(x0,back+4.4,13)]
        upper = [(x0+.45,back-.7,21),(x1-.45,back-.7,21),(x1-.45,back+1.9,21),(x0+.45,back+1.9,21)]
        m.solid(lower,upper,CREAM)
        for x in (4.2,8.8):
            tube(m,(side*x,back+4.3,14.8),(side*x,back+1.95,20.7),.18,CREAM[0],sides=5)
    m.part()


def eldorado():
    m = Model()
    panel(m,(17.7,-47.3,46.7,4.6,3),(19,-47.1,46.8,12.2,2.3),PINK)
    # Long bonnet and trunk are separate from the floor of the open passenger compartment.
    hood = Skin((0,.69,.83,1),[
        (10.5,17.6,17.6,17.7,17.2,16.9),(16,18.35,18.8,18.5,17.9,17.5),
        (32,18.6,18.7,18.4,17.5,17.7),(42,18.4,18.1,17.7,16.8,17.6),
        (46.4,17.3,16.5,16.6,15.5,16.6)])
    hood.draw(m,(PINK,PINK,PINK),PINK,PINK)
    for side in (-1,1):
        # The bonnet is framed by two recessed seams; a short chrome spear tops each wing.
        seam = [hood.at(side*u,y,.22) for u,y in ((.84,13),(.8,16),(.76,32),(.72,42),(.66,45))]
        for a,b in zip(seam,seam[1:]):
            tube(m,a,b,.19,PINK[0],sides=6)
        a,b=hood.at(side*.92,37,.3),hood.at(side*.95,44,.72)
        tube(m,a,b,.43,CHROME,sides=8)
        tube(m,hood.at(side*.95,41,.6),b,.5,CHROME,sides=8)
    panel(m,(18.7,-47.4,-23,12,2),(17.6,-46.7,-22.8,16.7,2.5),PINK)
    m.box(-16,-23,12.1,32,34,.45,"#755453")
    seats(m,-20.4)
    seats(m,-4.5)
    m.part("#86776b")
    m.cylinder((-15.7,-24,17.2),2.8,2.8,31.4,"x",CREAM,12)
    for x in (-12,11):
        m.cylinder((x,-24,17.2),2.94,2.94,1.2,"x",CHROME,12)
    m.part()
    for s in (-1,1):
        # Side spear and fin rise from a single continuous shoulder pressing.
        stations = [(-48,17.9,26),(-44,18.4,24.9),(-33,18.7,21.8),(-21,18.5,18),
                    (-7,18.6,16.8),(11,18.7,17.6),(32,18.6,18),(45.7,17.4,18.1)]
        for (y,w,z),(v,h,k) in zip(stations,stations[1:]):
            a,b = (s*w,y,z),(s*h,v,k)
            foot,end = (s*19,y,11.2),(s*19,v,11.2)
            inside,far = (s*(w-2.6),y,14.1),(s*(h-2.6),v,14.1)
            m.face([foot,end,b,a],PINK)
            m.face([a,b,far,inside],PINK)
            tube(m,a,b,.33,CHROME[2],sides=6)
        for axle in WHEEL[1]:
            arch(m,s,19.32,axle,7.5,.51,CHROME)
            # Ivory sidewall is an annulus, leaving the spinner and tire visible.
            for i in range(32):
                points=[]
                for radius,j in ((.66,i),(.88,i),(.88,i+1),(.66,i+1)):
                    a=tau*j/32
                    points.append((s*19.84, axle+radius*7.5*cos(a),7.5+radius*7.5*sin(a)))
                m.face(points,CREAM[2])
        for a,b in ((-46,-36.5),(-19.5,20.5),(37.5,45.5)):
            tube(m,(s*19.1,a,9),(s*19.1,b,9),.58,CHROME)
        tube(m,(s*18.95,-5.6,15),(s*18.95,-2.2,15),.51,CHROME)
        # Chrome bezels project forward of the fenders, with all four round lenses visible.
        for x in (12.8,17.2):
            m.cylinder((s*x,45.6,15),2.38,2.38,1.8,"y",CHROME,16)
            m.cylinder((s*x,47.41,15),1.98,1.98,.15,"y","#5e5558",16)
            m.cylinder((s*x,47.58,15),1.52,1.52,.32,"y",BULB,16)
        for z in (16,20.6):
            m.cylinder((s*17.7,-48.5,z),2.1,2,3,"y",CHROME,16)
            m.cylinder((s*17.7,-51.4,z),.45,1.8,3.0,"y",CARMINE,16)
        m.cylinder((s*15.7,-49.4,8),2.55,2.4,3,"y",CHROME,16)
        tube(m,(s*17,12,18),(s*20.3,11.6,20),.55,CHROME)
        m.cylinder((s*20.3,11.1,20.6),1.48,1.48,1.05,"y",CHROME,12)
    # Horizontal jewellery on both ends, with a fine recessed eggcrate grille.
    for y,s,width in ((46.8,1,18.4),(-47.4,-1,16.8)):
        m.box(-width,y-.3,7.1,width*2,.6,5.5,"#524e53")
        for z in (7.7,10.3,12.4):
            tube(m,(-width,y+s*.52,z),(width,y+s*.52,z),.27,CHROME)
        for x in range(-12,13,4):
            tube(m,(x,y+s*.45,8.3),(x,y+s*.45,11.6),.28,CHROME[1])
        panel(m,(18,y-1.6,y+1.6,5.9,1),(19.2,y-1.4,y+1.4,7.7,1),CHROME)
        tube(m,(-3.3,y+s*.75,14.5),(0,y+s*.75,13.1),.42,"#c7a573")
        tube(m,(0,y+s*.75,13.1),(3.3,y+s*.75,14.5),.42,"#c7a573")
    for side in (-1,1):
        tube(m,(side*4.1,-43.2,17),(0,-45.1,17),.45,"#bb9863")
        tube(m,(side*12.7,-26,17),(side*12.2,-42.7,17),.20,PINK[0])
    # Wraparound windshield. The clear upper opening leaves the driver and far bench readable.
    m.part("#686868")
    wind=[(-16.5,9.5,17.5),(-13.6,12.7,17.5),(13.6,12.7,17.5),(16.5,9.5,17.5)]
    upper=[(-15.5,6,28),(-12.9,8.6,28.8),(12.9,8.6,28.8),(15.5,6,28)]
    for i in range(3):
        a,b=wind[i:i+2]
        u,v=upper[i:i+2]
        def midway(p,q):
            return tuple(x+.43*(y-x) for x,y in zip(p,q))
        m.face([a,b,midway(b,v),midway(a,u)],"#94a8ac")
        tube(m,a,b,.6,CHROME)
        tube(m,u,v,.66,CHROME)
    for i in (0,3):
        tube(m,wind[i],upper[i],.66,CHROME)
    m.part()
    cx,cy,cz=STEERING
    rim=[(cx+3.3*cos(tau*i/16),cy+.65*sin(tau*i/16),cz+3.3*sin(tau*i/16)) for i in range(16)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        tube(m,a,b,.43,CREAM,sides=6)
    for i in (0,8,12):
        tube(m,STEERING,rim[i],.27,CHROME)
    return m


if __name__ == "__main__":
    car = eldorado()
    bake_car(HERE,"CadillacEldoradoBiarritz",car,WHEEL,SPOKE,10,rim=.66,hub=.3,
             half_width=19.6,rear=-51,front=49,lamp=(15,47.7,15),door_y=1,
             speed=268,acceleration=361,brake=580,turn=110,lateral_settle_time=.33,
             inks=INKS,driver_scene="EldoradoDriver.tscn")
    holds=[wheel_holds(STEERING,3.3,.65,3.3,a) for a in (0,-28,28)]
    bake_rider(HERE,car,INKS,seat=(7.3,1.2,14.7),poses=[(-9,0)]*3,
               hand_poses=holds,torso_height=10,body_scale=.78,half_width=44)
    write_steering_scene(HERE,"EldoradoDriver",holds,body_scale=.78)
