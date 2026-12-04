"""Black and silver Phantom VIII, with a tapered bonnet and upright wheel medallions."""
from math import cos, pi, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, STEEL, Model, cabin, mirrors, panel
from parked_vehicles import GLASS, WINDOW_OUTLINES, tube
from luxury_art import bake_car

ONYX = ("#303136", "#44464a", "#585b60")
SILVER = ("#959493", "#b9b8b3", "#d3d1c9")
TINT = ("#40505b", "#586976", "#788a90")
WHEELS = (17.6, (-28.8, 29), 8.1, 4.6)
SPOKE = ((.17,-.36),(.63,-.19),(.65,.16),(.34,.35),(.19,.34))


def coachwork(m):
    panel(m, (17,-44,45,5,3), (19.2,-46,46,11,3.2), ONYX)
    panel(m, (19.2,-46,46,11,3.2), (18.6,-45.3,45.5,20.4,3.4), ONYX)
    cabin(m, (17.6,-35.2,14.8,20.4), (14.7,-24.8,6.2,34), SILVER, SILVER, (.24,.58))
    # Keep the shared cool window gasket, with quieter highlights on privacy glass.
    for index,(vertices, material) in enumerate(m.faces):
        if material == GLASS:
            m.faces[index] = (vertices, TINT)
        elif material == "#bed0cf":
            m.faces[index] = (vertices, "#93a4a5")
    WINDOW_OUTLINES[TINT] = (66,79,86,255)
    for side in (-1,1):
        def surface(points, material):
            m.face([(side*x,y,z) for x,y,z in points],material)
        # Crown, bevel and coach line each follow the same narrowing bonnet.
        surface([(0,14,22),(12.8,14,21.6),(7.4,45.6,21.2),(0,46,21.7)], SILVER[2])
        surface([(12.8,14,21.6),(15.7,14,20.6),(9.4,44.8,20.55),(7.4,45.6,21.2)], SILVER[1])
        surface([(13.1,14,21.75),(13.9,14,21.5),(8.15,44,21.25),(7.4,44,21.45)], "#dfdcd1")
        surface([(12.5,-24.2,35.5),(13.9,-23,35.5),(13.9,5.5,35.5),
                 (12.4,5.3,35.7)], SILVER[1])
        surface([(18.74,-40,19.4),(18.74,40,19.4),(18.85,39,18.5),
                 (18.85,-40,18.5)], "#878984")
        # Paired rear-hinged coach-door pulls meet at the B-pillar.
        for y in (-6.8,-2.1):
            m.box(side*19.05-.4,y,16,.8,3.5,1.1,STEEL)
        m.box(side*19.15-.35,-2.8,8.8,.7,.65,8.1,"#35373c")
        m.box(side*19.15-.45,-20.8,7.4,.9,42.6,1.05,STEEL)
        # Two raised coach lines, recessed door returns and shallow fluting catch the side light.
        for y in (-19,12.8):
            tube(m,(side*18.8,y,18.6),(side*19.3,y+.6,11.6),.25,"#44454a",sides=5)
            tube(m,(side*19.3,y+.6,11.6),(side*18.8,y+1.5,8.6),.29,"#535258",sides=5)
        surface([(18.9,-18,13.5),(19.15,15.4,13.7),(19.05,13,12.8),
                 (18.95,-18,12.7)], "#575a60")
        surface([(0,15,22.35),(.48,15,22.35),(.36,43,21.95),(0,43,22)], "#e2e0d8")
        for axle in WHEELS[1]:

            for part in range(8):
                a,b = pi*part/8,pi*(part+1)/8
                def arch(angle,r):
                    return 19.9,axle+r*cos(angle),8.1+r*sin(angle)
                surface([arch(a,8.3),arch(a,9.3),arch(b,9.3),arch(b,8.3)], "#68696a")
        m.box(side*14.25-2.8,44.4,14.9,5.6,1.8,3.6,"#858c8c")
        m.box(side*14.25-2.4,46.3,16.1,4.8,.45,1.3,BULB)
        m.box(side*14.15-1.7,46.8,15.15,3.4,.24,.55,"#707b7e")
        m.box(side*14.7-1.7,-46.8,11.4,3.4,1.5,7.7,"#a2504c")
        m.box(side*14.7-.8,-47,13.5,1.6,.4,4.4,"#dc8574")
    mirrors(m,17.3,10.8,22,ONYX)


def phantom():
    m = Model()
    coachwork(m)
    # Keep dark slots between the bright pillars even in the two oblique views.
    m.box(-9,45.1,8.7,18,2,12.5,SILVER)
    grille_y = 47.6
    m.face([(-7.8,grille_y,10),(7.8,grille_y,10),(7.8,grille_y,20),
            (-7.8,grille_y,20)], "#62686a")
    for x in range(-7,8,2):
        m.face([(x-.42,grille_y,10.2),(x+.42,grille_y,10.2),
                (x+.42,grille_y,19.6),(x-.42,grille_y,19.6)], "#cbc9bb")
    m.box(-6.8,46.4,5.9,13.6,1.4,2.5,"#34383c")
    m.box(-2.9,47.72,6.1,5.8,.3,1.8,"#d8d0b9")
    m.box(-16,45,6,32,1.6,1.55,"#969996")
    m.cylinder((0,43.5,21.4),.8,.55,2.4,"z",STEEL)
    m.face([(-1.6,43.5,25.4),(0,43.5,23),(1.55,43.5,25.4),(0,43,24.4)],"#dcd9c9")
    panel(m,(13.8,-45.2,-34.5,19.9,2),(12.8,-44,-35,21.2,2),ONYX)
    m.box(-10,-46.5,16.9,20,.8,1.15,STEEL)
    m.box(-4,-46.6,10.4,8,.7,3.25,"#cbbda3")
    return m


if __name__ == "__main__":
    bake_car(HERE, "RollsRoycePhantom", phantom(), WHEELS, SPOKE, 9, hub=.33, half_width=20,
                 rear=-47, front=48, lamp=(14.25,46.7,16.65), door_y=5,
                 speed=276, acceleration=275, brake=585, turn=102,
                 inks={"#27292e":ONYX,"#646567":SILVER,"#303d45":TINT})
