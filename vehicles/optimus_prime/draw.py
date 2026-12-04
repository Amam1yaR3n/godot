"""G1 Convoy. Flat split windshield, chromed stacks and a blue tandem tractor."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, STEEL, Model, panel
from luxury_art import ALLOY, bake_car, side_face, tube, wheels
from optimus_prime.elevation import elevation_sheet
from parked_vehicles import chain

RED = ("#9b3e40","#c34e49","#e27160")
BLUE = ("#344361","#435c82","#647ba1")
GLASS = ("#425866","#698694","#9ab1b5")
SEAL = "#3b484e"
WHEELS = (17.3,(-34,-14,25),8.5,5.1)
SPOKE = ((.16,-.45),(.53,-.34),(.65,-.15),(.64,.18),(.33,.32),(.16,.38))


def tractor():
    m=Model()
    for s in (-1,1):
        m.box(s*10-1.5,-44,8,3,80,5,BLUE)
        m.box(s*15.4-2.7,-42,11.5,5.4,38.4,4.3,BLUE)
        tube(m,(s*16,-5,12),(s*16,7,12),4.6,ALLOY,sides=20)
        for y in (-3.6,4.7):
            tube(m,(s*16,y,12),(s*16,y+.75,12),4.75,"#676f73",sides=20)
        m.box(s*18-1.5,7,12,3,9,2,STEEL)
    m.box(-12,-41,9.8,24,3,3.5,BLUE)
    m.box(-12,-26,11.7,24,12,3.1,SEAL)
    m.cylinder((0,-22,14.6),8.6,8.6,2.1,"z","#52595c",28)
    m.face([(-2.8,-30,16.82),(2.8,-30,16.82),(.8,-21.8,16.82),(-.8,-21.8,16.82)],"#283138")
    panel(m,(17.9,1,40,14.7,2),(18.5,1,40,28.5,2),RED)
    panel(m,(18.5,1,40,28.4,2),(18.5,1,40,31,2),ALLOY)
    panel(m,(18.5,1,40,31,2),(17.9,2,39.8,43.3,2),RED)
    panel(m,(18,1.5,40,43,2),(17.3,2.4,39,45,2.5),RED)
    for s in (-1,1):
        def front(points,mat):
            m.face([(s*x,y,z) for x,y,z in points],mat)
        front([(1,40.15,32),(16.45,40.15,32),(16.1,39.98,41.5),(1,39.98,41.5)],SEAL)
        front([(1.65,40.42,32.9),(15.7,40.42,32.9),(15.4,40.22,40.8),(1.65,40.22,40.8)],GLASS)
        front([(3,40.53,33.5),(4.8,40.53,33.5),(9,40.43,40),(7.3,40.43,40)],"#a6babe")
        side_face(m,s,[(18.52,17,32),(18.58,36.7,32),(18.38,36.7,41.1),(18.38,17,41.1)],SEAL)
        side_face(m,s,[(18.77,18.1,32.8),(18.79,35.8,32.8),(18.65,35.8,40.45),(18.65,18.1,40.45)],GLASS)
        tube(m,(s*18.7,15.9,20),(s*18.7,15.9,41),.31,"#944246")
        m.box(s*18.65-.5,17.1,27,.95,3.5,.88,ALLOY)
        chain(m,[(s*18.1,33.4,32),(s*21,32.5,32),(s*21.4,31,37.6)],.46,ALLOY)
        m.box(s*21.1-.65,29.8,35.2,1.3,2.2,4.4,ALLOY)
        tube(m,(s*16.6,-.4,16),(s*17.2,-1.7,28),1.25,STEEL)
        m.cylinder((s*17.2,-1.7,27),1.65,1.65,10.5,"z",ALLOY,16)
        m.cylinder((s*17.2,-1.7,37.5),.98,.98,13.6,"z",ALLOY,14)
        m.cylinder((s*17.2,-1.7,51.15),.68,.68,.2,"z",SEAL,12)
        for z in (29,32,35):
            m.cylinder((s*17.2,-1.7,z),1.7,1.7,.48,"z","#7a8181",16)
        m.box(s*13.45-3.5,39.9,20,7,1.05,4,STEEL)
        for x in (11.8,15.1):
            m.box(s*x-1.12,41.02,20.7,2.24,.5,2.5,BULB)
        m.box(s*13-2.15,-42,10.8,4.3,.6,1.9,"#bb655d")
    m.box(-6.6,39.8,14.8,13.2,1.55,15.4,ALLOY)
    m.box(-5.7,41.45,15.7,11.4,.32,13.3,SEAL)
    for x in range(-5,6,2):
        m.box(x-.39,41.81,15.9,.78,.42,12.9,ALLOY)
    for x in (-13,-6.5,0,6.5,13):
        m.box(x-.7,36.8,45,1.4,1.8,.9,AMBER)
    m.box(-19,39.5,10.4,38,3,3.45,ALLOY)
    for x in (-11,11):
        m.box(x-.42,5,45.1,.84,27,.3,"#d06054")
    return m


if __name__ == "__main__":
    cab = tractor()
    bake_car(HERE,"OptimusPrime",cab,WHEELS,SPOKE,8,hub=.28,half_width=20,rear=-44,front=43,
             lamp=(13.4,41.4,22),door_y=20,speed=248,acceleration=315,brake=530,turn=100,
             inks={"#793c3c":RED,"#2d3a52":BLUE,"#354751":GLASS})
    wheels(cab, WHEELS, 0, SPOKE, 8, hub_fraction=.28)
    elevation_sheet(cab, (236,268), HERE/"trailer"/"tractor_elevation.png")
