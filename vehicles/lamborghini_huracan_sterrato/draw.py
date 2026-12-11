"""Huracán Sterrato with raised sills, bolt-on arch extensions and a roof snorkel."""
from math import cos, pi, sin
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import bake_car, side_face, tube
from vehicle_art import BULB, Model, panel

OLIVE=("#79794e","#999960","#b9b584")
FLARE=("#333337","#47464a","#635f61")
GLASS=("#36414c","#4d5964","#63707c")
STEEL=("#74767a","#acaca7","#d4cfc1")
ORANGE="#d88242"
WHEELS=(18.8,(-25.6,24.7),8.1,4.5)
SPOKE=((.13,-.32),(.60,-.22),(.64,-.08),(.58,.04),(.26,-.01),(.18,.23))


def fender(m,side,axle):
    # A separate flange folds over the tire and returns to the painted shoulder.
    m.part("#373438")
    def pt(i,r,w):
        a=(i/8)*pi
        return side*w,axle+r*cos(a),8.1+r*sin(a)
    for i in range(8):
        m.face([pt(i,8.6,21.55),pt(i+1,8.6,21.55),
                pt(i+1,10.7,21.45),pt(i,10.7,21.45)],FLARE)
        m.face([pt(i,10.7,21.45),pt(i+1,10.7,21.45),
                pt(i+1,9.8,18.55),pt(i,9.8,18.55)],FLARE)
    m.part()
    for i in (1,3,6):
        x,y,z=pt(i,9.85,21.55)
        m.cylinder((min(x,x+.24*side),y,z),.4,.4,.24,"x",STEEL[1],8)


def sterrato():
    m=Model()
    shell=Skin((0,.50,.78,1),[
        (-40.5,15.8,15.6,15.3,15.4,14.3),(-36.7,18.8,17.3,17.3,17.7,15.7),
        (-26,20,19.3,19,19.8,16.6),(-15,18.8,19.7,19.5,18.7,15.8),
        (-3,17.7,17.7,17.7,17.3,14.8),(10,17.8,17.5,17.5,17.8,15.3),
        (23,19.2,15.5,15.9,17.7,16.5),(33,19.2,13.5,14.4,15.4,13.2),
        (39.5,16.2,11.2,11.8,12.4,10.6),(41,11.8,10.9,11.1,11,9.7)])
    shell.draw(m,(OLIVE,OLIVE,OLIVE))
    # Raised rockers terminate at each real wheel aperture.
    for s in (-1,1):
        for a,b in zip(shell.stations,shell.stations[1:]):
            v,w=shell.at(s,a[0]),shell.at(s,b[0])
            m.face([v,w,(w[0]-.95*s,w[1],8.2),(v[0]-.95*s,v[1],8.2)],OLIVE)
        for axle in WHEELS[1]:
            fender(m,s,axle)
        m.part("#3b383a")
        side_face(m,s,[(17.8,-16,9.6),(18.7,-11.3,6.6),(18.7,13.6,6.6),
                       (18.8,17.8,9.7)],FLARE)
        m.part()
        side_face(m,s,[(18.9,-10.5,7.1),(18.9,-8.4,8.8),(18.9,8.5,9.2),(18.9,11.3,7.1)],STEEL)
        for y in (-6.5,-1,4.5):
            tube(m,(s*19.04,y,8.1),(s*19.04,y+2,8.1),.27,FLARE[0],sides=6)
        side_face(m,s,[(18.9,-14.4,17.6),(18.5,-7.2,16.2),(18,-9.7,10.3),(18.4,-12.2,11.6)],FLARE[0])
        for u,y in ((.84,-20),(.87,-23),(.9,-26)):
            shell.inlay(m,[(s*(u-.12),y+1),(s*u,y),(s*u,y-1.1),(s*(u-.13),y-.1)],FLARE[1],.4)
        # Sharp swept road lamps sit on the sloping wing; the rally pods stand apart.
        lamp=[(.52,34.9),(.91,30.5),(.86,34.8),(.63,37.3)]
        shell.inlay(m,[(s*u,y) for u,y in lamp],FLARE[0],.65)
        pts=[shell.at(s*u,y,.96) for u,y in ((.59,35),(.65,35.7),(.77,33.7),(.81,33.9),(.87,32))]
        for a,b in zip(pts,pts[1:]):
            tube(m,a,b,.33,BULB,sides=6)
        m.box(s*6.2-1,36.4,11.5,2,1.7,3,FLARE)
        m.part("#343136")
        m.box(s*6.2-2.05,35.6,14.2,4.1,2.3,4.1,FLARE)
        m.part()
        for dx in (-.83,.83):
            for z in (15.4,17.1):
                x = s*6.2+dx
                m.face([(x-.5,37.94,z-.5),(x+.5,37.94,z-.5),
                        (x+.5,37.94,z+.5),(x-.5,37.94,z+.5)],BULB)
        tube(m,shell.at(s*.25,15,.25),shell.at(s*.51,34.4,.37),.24,OLIVE[0],sides=6)
        m.cylinder((s*4.3,-42.2,11.3),1.75,1.75,2.3,"y",STEEL,14)
        m.cylinder((s*4.3,-42.32,11.3),1.22,1.22,.3,"y",FLARE[0],14)
    for y,s,w in ((40.1,1,16.5),(-40.7,-1,16.6)):
        m.box(-w,y-.45,7.4,w*2,.9,4.2,FLARE)
        panel(m,(9.3,y-1,y+1,5.9,1),(10.3,y-1.2,y+1.2,8.4,1),STEEL)
        for sign in (-1,1):
            tube(m,(sign*12,y+s*.6,8),(sign*14,y+s*.6,11),.46,ORANGE)
        for x in (-5.5,0,5.5):
            m.box(x-.75,y+s*1.19-.15,6.7,1.5,.3,.65,FLARE[0])
    m.box(-15.8,-40.9,12.3,31.6,1.2,3.8,FLARE)
    for s in (-1,1):
        for u,v in [((6,14),(13,14)),((13,14),(15.4,15.8)),((13,14),(15.2,12.6))]:
            tube(m,(s*u[0],-40.99,u[1]),(s*v[0],-40.99,v[1]),.45,"#d87862")
    cabin=Skin((0,.69,.88,1),[
        (-32.7,5.8,18.7,18.7,18.4,18),(-23.5,11.1,23,22.6,21.3,19),
        (-13,14.3,26.9,26.7,24.3,18.9),(-6,14.8,27.5,27.2,24,17.9),
        (3.2,15.1,27.1,26.9,23.4,17.7),(13.4,14.9,21.5,21.4,19.4,17.6),
        (17.2,13.4,17.7,17.7,17.3,17.2)])
    for s in (-1,1):
        for a,b in zip(cabin.stations,cabin.stations[1:]):
            rear,roof=a[0]<-13,-13 <= a[0]<3
            for j,(u,v) in enumerate(zip(cabin.lateral,cabin.lateral[1:])):
                col=FLARE if j<2 and (roof or rear) else GLASS
                if j==2 and rear: col=OLIVE
                m.face([cabin.at(s*u,a[0]),cabin.at(s*v,a[0]),cabin.at(s*v,b[0]),cabin.at(s*u,b[0])],col)
            tube(m,cabin.at(s*.88,a[0]),cabin.at(s*.88,b[0]),.38,OLIVE[0])
        tube(m,cabin.at(0,3.2,.2),cabin.at(s*.84,3.2,.2),.32,FLARE[0])
        tube(m,(s*14.2,11.8,18.8),(s*19.6,10.4,20.1),.53,FLARE)
        m.box(s*19.5-1.9,9,19.9,3.8,2.4,1.65,OLIVE)
        for y in (-30.5,-27.5,-24.5,-21.3,-18.1):
            cabin.inlay(m,[(0,y),(s*.70,y), (s*.65,y+1.4),(0,y+1.4)],"#37353b",.7)
            tube(m,cabin.at(0,y+1.45,.7),cabin.at(s*.66,y+1.45,.7),.31,"#817a7b")
        cabin.inlay(m,[(s*.15,13.3),(s*.19,9.1),(s*.29,8.2),(s*.45,8.6),
                       (s*.51,13)],"#54606b",.58)
        tube(m,cabin.at(s*.47,9.3,.73),cabin.at(s*.51,13,.75),.23,"#ab826c")
        tube(m,cabin.at(s*.12,15.9,.5),cabin.at(s*.68,15,.5),.24,FLARE[0])
    cabin.inlay(m,[(-.76,4.6),(-.62,4.6),(-.32,12.7),(-.44,12.7)],"#98a7af",.7)
    # Roof snorkel is open toward the nose, tapered into the engine cover.
    m.part("#363437")
    panel(m,(4.7,-18,-6.5,26.1,1),(3.75,-14.8,-6.4,30.1,.75),FLARE)
    m.part()
    m.box(-3.1,-6.38,27.2,6.2,.25,1.95,FLARE[0])
    for s in (-1,1):
        tube(m,(s*4,-15.2,27.8),(s*4.1,-7.2,29),.34,ORANGE)
    return m


if __name__=="__main__":
    bake_car(HERE,"LamborghiniHuracanSterrato",sterrato(),WHEELS,SPOKE,7,
             metal=FLARE[2],rim=.65,hub=.22,lugs=True,half_width=20.9,rear=-42,front=42,
             lamp=(15.5,34.4,15),door_y=3,speed=349,acceleration=506,brake=709,turn=143,
             lateral_settle_time=.28,inks={"#55563a":OLIVE,"#39373b":FLARE,"#38434e":GLASS})
