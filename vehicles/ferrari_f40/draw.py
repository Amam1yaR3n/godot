"""F40. Bridge wing endplates, engine under the rear screen and three central exhausts."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import AMBER, BULB, Model, mirrors, panel
from luxury_art import ALLOY, arch, bake_car, berlinetta_roof, body_sections, side_face, tube

RED = ("#9b4240","#cb5450","#eb7063")
RIDGE = ("#a74743","#d75c54","#f1816e")
GLASS = ("#37494f","#52676a","#71888a")
TRIM = "#343a3e"
WHEELS = (18.4,(-25,25.2),7.5,4.7)
STAR = ((.14,-.45),(.43,-.19),(.67,-.08),(.67,.09),(.37,.20),(.15,.38))


def ferrari():
    m = Model()
    body_sections(m,[
        (-42,18,16.1,16.4,16.8,15.4,6),(-37,20.3,17.4,18.2,18.5,16.4,6),
        (-26,20.6,18.4,19,19.1,16.8,6),(-15,19,18.6,18.5,17.5,15.4,6),
        (-3,17.7,16.4,16.4,16.1,13.9,6),(13,17.9,16.4,16.6,16.8,14.1,6),
        (25,19.8,13.6,13.9,16.5,14.2,6),(34,18.6,11.3,11.5,13.4,11.9,6),
        (41.7,15.6,9.3,9.4,10,8.8,5.4)],(RED,RED,RIDGE,RED,RED))
    berlinetta_roof(m,[(-17,15.3,18.5,10.7,23.4),(-8,15.1,17.5,11.4,26.3),
                        (1.7,15.4,16.5,11.8,26.5),(15.9,15,16.2,12.6,18.1)],
                    RED,{0,1},GLASS,TRIM)
    def deck(x,y,lift=0):
        return (x,y,18.8+(y+37)*.219+lift)
    m.face([deck(x,y) for x,y in [(-12,-36),(12,-36),(11.1,-16),(-11.1,-16)]],TRIM)
    m.face([deck(x,y,.35) for x,y in [(-11.1,-35.1),(11.1,-35.1),(10.2,-16.9),(-10.2,-16.9)]],"#526367")
    for s in (-1,1):
        def face(points,mat):
            side_face(m,s,points,mat)
        # The end plate grows out of the rear wing rather than sitting on two central struts.
        outline=[(18.4,-41.5,15.2),(18.6,-41.5,26.5),(17.9,-36.3,26.5),
                 (17.8,-29.3,18.2),(18.4,-32.5,16.1)]
        face(outline,RED)
        face([(x-1.45,y,z) for x,y,z in outline],RIDGE)
        for a,b in zip(outline,outline[1:]+outline[:1]):
            face([a,b,(b[0]-1.45,b[1],b[2]),(a[0]-1.45,a[1],a[2])],RIDGE)
        face([deck(x,y,.6) for x,y in [(1,-29),(5.3,-29),(5.7,-20),(1,-20)]],"#b65f54")
        for y in (-27.5,-25.3,-23.1,-21.2):
            face([deck(x,v,.77) for x,v in [(1.7,y),(4.8,y),(4.8,y+.58),(1.7,y+.58)]],"#cca398")
        tube(m,deck(s*5.7,-24,.7),deck(s*8,-26.2,.7),.72,ALLOY)
        tube(m,deck(s*8,-26.2,.7),deck(s*8,-32,.7),.72,ALLOY)
        for y in (-33.9,-31.2,-18.1):
            tube(m,deck(s*.1,y,.7),deck(s*9.7,y,.7),.36,"#9aa3a0",sides=6)
        face([(19.7,-15,15.8),(18.7,-4.5,14.1),(19.1,-12.6,9.9)],"#713c3c")
        face([(19.9,-15.1,16),(19.1,-12.7,10),(19.7,-14.8,11.1)],TRIM)
        for axle in WHEELS[1]:
            arch(m,s,20.55,axle,7.5,.95,RIDGE)
        for y in (-38,-36,-34):
            m.box(s*19.5-.45,y,10.1,.9,.78,4.25,TRIM)
        tube(m,(s*19.1,-13.8,8.3),(s*18.2,13.8,8.3),.46,TRIM,sides=6)
        def hood(x,y,lift):
            return (x,y,9.6+(41.7-y)*.271+lift)
        face([hood(x,y,z) for x,y,z in [(9.8,36.9,.8),(16.1,36.1,1.5),
              (16.5,29.9,2),(10,30.5,.8)]],"#a04c48")
        face([hood(x,y,z) for x,y,z in [(10.2,36.2,1),(15.6,35.6,1.7),
              (16,30.5,2.2),(10.4,31.1,1)]],RED[2])
        face([hood(3.7,29.4,.4),hood(6.7,29.4,.4),hood(5.9,25.5,.4)],"#943f3c")
        m.box(s*11.8-3.25,41.4,6.2,6.5,.95,2.3,TRIM)
        m.box(s*11.3-2.0,42.4,6.65,4,.3,1.35,BULB)
        m.box(s*14-.6,42.4,6.65,1.2,.3,1.35,AMBER)
    panel(m,(17.8,-41.7,-36.7,25.1,1),(18.3,-41.6,-36.6,26.6,1),RED)
    m.box(-16.8,-42.65,9.4,33.6,1.1,6.7,TRIM)
    for x in (-14,-9,9,14):
        m.cylinder((x,-42.95,12.7),1.95,1.95,.6,"y","#c96555" if abs(x)==9 else AMBER,16)
    for x in (-2.65,0,2.65):
        tube(m,(x,-41.4,6.7),(x,-44,6.7),1.18,ALLOY,sides=12)
        tube(m,(x,-43.95,6.7),(x,-44.2,6.7),.78,TRIM,sides=12)
    m.box(-6.6,41.7,4.8,13.2,.8,2.8,TRIM)
    mirrors(m,15.8,9.5,18.3,RED)
    return m


if __name__ == "__main__":
    bake_car(HERE,"FerrariF40",ferrari(),WHEELS,STAR,5,half_width=21,rear=-44,front=43,
             lamp=(11.3,42.6,7.3),door_y=3,speed=385,acceleration=545,brake=736,turn=129,
             lateral_settle_time=.19,inks={"#783c3b":RED+RIDGE,"#324046":GLASS})
