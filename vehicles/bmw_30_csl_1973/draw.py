"""E9 CSL road homologation coupe, with separate roof lip and raised luggage-deck wing."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import AMBER, BULB, Model

IVORY = ("#b1a69a", "#d5c9b9", "#eee5d5")
FLANK = ("#aa9e94", "#c6b9ab", "#e2d8cb")
GLASS = ("#344247", "#506166", "#738383")
STRIPES = ("#6598ba", "#565181", "#be5654")
SEAL = "#454449"
WHEELS = (16.7, (-25.4, 25.7), 7.3, 3.7)
WIRE = ((.16,-.38),(.48,-.28),(.69,-.40),(.71,-.30),(.52,-.15),(.68,.21),
        (.71,.31),(.61,.28),(.43,-.01),(.18,.32))


def e9():
    m = Model()
    shell = Skin((0,.45,.78,.91,1), [
        (-43.3,14.5,16.6,16.5,16.5,16.4,15.9),(-41.2,17.15,16.9,17,16.9,16.8,16.1),
        (-31,17.5,17.4,17.3,17.4,17.6,16.6),(-25.4,18.4,17.9,18,18.1,18.3,17.0),
        (-18,17.5,18.3,18.3,18.0,17.9,16.9),(-11,16.9,18.1,18.3,18.0,17.9,16.8),
        (11,16.9,18.2,18.2,18,17.8,16.7),(19,17.7,18.4,17.9,18.1,18.3,16.9),
        (25.7,18.4,18.2,17.7,18,18.3,16.9),(32.5,17.7,17.7,17.2,17.4,17.5,16.4),
        (39.9,16.9,16.9,16.6,16.7,16.6,15.9),(42.8,15.7,16.5,16.3,16.3,16.2,15.4)])
    shell.draw(m,(IVORY,IVORY,IVORY,IVORY),FLANK,IVORY)
    # The glasshouse has fine metal posts, deeply glazed sides and a distinct rear screen.
    roof = Skin((0,.71,.86,1),[(-24,13.75,18.5,18.4,18.3,18.0),
        (-14,14.2,29.5,29.1,28.65,18.0),(-11.3,14.45,30.5,30.25,29.7,18.05),
        (-3.1,14.65,30.7,30.45,29.7,18.1),(5.3,14.65,30.3,30.1,29.45,18.1),
        (7.5,14.55,29.4,29.2,28.8,18.1),(15.7,14.45,18.55,18.5,18.45,18.05)])
    for s in (-1,1):
        for a,b in zip(roof.stations,roof.stations[1:]):
            for idx,(u,v) in enumerate(zip(roof.lateral,roof.lateral[1:])):
                window = idx == 2 or a[0] in (-24,7.5)
                m.face([roof.at(s*u,a[0]),roof.at(s*v,a[0]),roof.at(s*v,b[0]),roof.at(s*u,b[0])],
                       GLASS if window else IVORY)
            tube(m,roof.at(s*.86,a[0],.22),roof.at(s*.86,b[0],.22),.42,IVORY)
        for y,r in ((-14,.76),(-3.1,.35),(7.5,.56)):
            foot_y = y+(-7.1 if y==-14 else 6.8 if y==7.5 else -.24)
            tube(m,roof.at(s*.86,y,.2),roof.at(s,foot_y,.22),r,IVORY)
        tube(m,roof.at(s,-23.9,.3),roof.at(s,15.7,.3),.33,ALLOY)
        tube(m,roof.at(0,15.7,.31),roof.at(s,15.7,.31),.34,ALLOY)
        roof.inlay(m,[(s*.13,12.7),(s*.47,12.7),(s*.53,15.2),(s*.13,15.2)],"#8c7365",.60)
        tube(m,roof.at(s*.75,15.36,.36),roof.at(s*.29,14.16,.55),.28,SEAL)
        # Paint follows each station, first around the bonnet and then along the beltline.
        for k,color in enumerate(STRIPES):
            u=.931-k*.038
            for y,z in zip((15.7,19,25.7,32.5,39.9),(19,25.7,32.5,39.9,40.85-k*.69)):
                shell.inlay(m,[(s*u,y),(s*(u-.039),y),(s*(u-.039),z),(s*u,z)],color,.35)
            end=40.85-k*.69
            shell.inlay(m,[(0,end),(s*u,end),(s*(u-.039),end-.69),(0,end-.69)],color,.42)
            for a,b in zip(shell.stations,shell.stations[1:]):
                def stripe(row,h):
                    x,y,z = shell.at(s,row[0])
                    return x+s*.09,y,z-h
                m.face([stripe(a,.1+k*.62),stripe(b,.1+k*.62),
                        stripe(b,.75+k*.62),stripe(a,.75+k*.62)],color)
        for axle in WHEELS[1]:
            arch(m,s,18.53,axle,7.3,1.32,IVORY)
        # Hinged doors and rectangular slatted cooling vents sit below the color band.
        outline=[(s*17.15,10.6,15.1),(s*17.1,10.6,6.7),(s*17.0,-10.7,6.7),(s*17.5,-12.0,15.2)]
        for a,b in zip(outline,outline[1:]):
            tube(m,a,b,.22,FLANK[0])
        m.box(s*17.15-.25,-9.85,13.35,.5,3.4,.63,ALLOY)
        for z in (12.4,13.1,13.8):
            tube(m,(s*17.27,13,z),(s*17.71,17.2,z),.23,SEAL)
        tube(m,(s*14.7,12.4,17.9),(s*17.95,11.1,20),.46,ALLOY)
        m.cylinder((s*18.1,10.7,20.3),1.48,1.49,1.45,"y",ALLOY,12)
        # Tall deck-wing cheeks have a long triangular foot and a short horizontal cap.
        cheek=[(s*15.4,y,z) for y,z in ((-42,17),(-32.1,17.25),(-34.4,18.55),
                (-37,20.7),(-38.3,25.4),(-42.5,25.9))]
        m.part("#887e79")
        m.solid(cheek,[(x+s*.78,y,z) for x,y,z in cheek],IVORY)
        m.part()
    roof.inlay(m,[(-.65,8.3),(-.53,8.3),(-.27,12.05),(-.40,12.25)],"#90a2a0",.6)
    m.part("#847c75")
    m.box(-13.0,-15.0,29.35,26,3.3,1.30,IVORY)
    m.box(-16.15,-42.7,25.1,32.3,4.65,1.05,IVORY)
    m.part()
    for s in (-1,1):
        for k,col in enumerate(STRIPES):
            for y,z,width,depth in ((-42.65,26.22,12.25,4.55),(-14.95,30.72,10.45,3.18)):
                x=s*(width-.73*k)
                m.face([(x,y,z),(x-s*.75,y,z),(x-s*.75,y+depth,z),(x,y+depth,z)],col)
    # Projecting shark nose, four inset circular headlights and two vertical kidney openings.
    m.box(-15.95,41.95,9.2,31.9,1.1,6.4,ALLOY)
    m.box(-15.7,42.72,9.55,31.4,.51,5.62,SEAL)
    for s in (-1,1):
        for z in (10.2,11.2,12.25,13.3,14.3):
            tube(m,(s*2.6,43.36,z),(s*15.2,43.36,z),.19,"#605f5f")
        for x in (8.25,13.0):
            m.cylinder((s*x,43.22,12.46),2.17,2.03,.69,"y",ALLOY,20)
            m.cylinder((s*x,43.87,12.46),1.72,1.68,.22,"y",BULB,20)
            tube(m,(s*x-.70,44.16,11.84),(s*x-.70,44.16,13.12),.17,"#cfbda0")
        kidney=[(s*x,43.98,z) for x,z in ((.2,15.85),(1.56,16.05),(2.4,15.52),(2.28,9.65),
                 (1.47,9.25),(.21,9.44))]
        m.face(kidney,SEAL)
        for a,b in zip(kidney,kidney[1:]+kidney[:1]):
            tube(m,a,b,.29,ALLOY)
        tube(m,(s*1.16,44.08,9.72),(s*1.16,44.08,15.5),.16,"#797779")
        m.box(s*15.4-.6,42.98,13.85,1.2,.40,.95,AMBER)
        for x,w,color in ((5.0,2.0,"#d3cbac"),(7.0,5.7,"#aa5553"),(12.7,2.3,AMBER)):
            m.box(min(s*x,s*(x+w)),-43.65,10.25,w,.91,2.35,color)
    m.box(-15.25,42.1,6.15,30.5,1.25,1.18,IVORY)
    m.box(-5.0,43.32,5.1,10,.2,1.05,SEAL)
    m.box(-4.4,-43.61,10.05,8.8,.51,2.62,SEAL)
    m.box(-15.4,-43.63,7.24,30.8,1.12,1.03,ALLOY)
    for x in (-8.3,-6.7):
        m.cylinder((x,-44,5.3),.78,.78,1.37,"y",ALLOY,12)
    shell.oval(m,0,39.55,.07,1.02,"#536f87",.48)
    for x in range(-5,6):
        tube(m,shell.at(x/19,16.7,.44),shell.at(x/19,17.8,.43),.17,SEAL)
    return m


if __name__ == "__main__":
    bake_car(HERE,"Bmw30Csl1973",e9(),WHEELS,WIRE,10,hub=.21,half_width=18.5,
             rear=-44,front=44.13,lamp=(11,43.8,12.45),door_y=2.4,speed=278,acceleration=423,
             brake=609,turn=149,lateral_settle_time=.29,
             inks={"#857d77":IVORY+FLANK,"#384549":GLASS})
