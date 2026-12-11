"""McLaren Speedtail. Triplet cockpit, aero-disc front wheels and tapering tail."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import Model, BULB
from luxury_art import arch, bake_car, tube
from collector_panels import Skin

ICE = ("#718096","#a2b1c7","#c9d9e7")
SHOULDER = ("#64748b","#91a4be","#baccdf")
CARBON = ("#292f3b","#3d4452","#545e6d")
PANE = ("#35424f","#49596b","#64758b")
SEAL = "#363e4a"
WHEELS = (17.8,(-25,26),7.1,4.0)
SPOKE = ((.11,-.27),(.67,-.16),(.72,-.02),(.21,.09))

def speedtail():
    m = Model()
    shell = Skin((0,.52,.83,1),[
        (-54,5.5,11,11.1,10.8,9),(-48,9.8,13.2,13.4,12.6,10.9),
        (-38,14.7,16.1,16,15,12.7),(-26,19.2,18.6,17.8,17.5,14.8),
        (-17,19.4,19.4,17.5,16.8,14.1),(-6,17.7,17,16.1,15.2,12.8),
        (7,17.5,16,15.3,15,12.9),(19,19.1,15.5,15.7,17.4,14.8),
        (27,19.7,13.4,14.7,17,14.2),(34,18.7,11.2,12.5,14.3,12.1),
        (40.4,16.5,9.6,10.1,11,9.4),(43.2,12.4,8.4,8.6,8.4,7.1)])
    shell.draw(m,(ICE,ICE,SHOULDER),SHOULDER,CARBON)
    glass = Skin((0,.59,.83,1),[
        (-21.5,3,19.5,19.5,19.2,19.1),(-15,8.6,23.8,23.1,21.6,18.7),
        (-6,12.7,26,25.3,23,17.4),(3.5,14,26.4,25.5,23,16.6),
        (10.5,13.6,24.8,24.1,21.7,16.5),(17,10.7,21.2,20.7,18.7,16.3),
        (20.7,6.8,17.2,17.2,16.7,16.1),(21.5,2.1,16.3,16.3,16.2,16)])
    m.part("#475464")
    glass.draw(m,(PANE,PANE,PANE))
    m.part()
    for side in (-1,1):
        def detail(skin,points,mat,lift=.3):
            skin.inlay(m,[(side*u,y) for u,y in points],mat,lift)
        # Long dark duct pinched between the rear wheel and glass shoulder.
        detail(shell,[(.90,-24),(.9,-14),(.76,-7),(.67,-9),(.77,-19)],CARBON[0])
        detail(shell,[(.14,-49),(.23,-44),(.34,-28),(.22,-31)],SHOULDER[1])
        for axle in WHEELS[1]:
            arch(m,side,19.65,axle,7.1,.63,SHOULDER)
        # A stationary aerodynamic cap sits outside the front rim.
        m.cylinder((side*20.95-.16,26,7.1),5.87,5.87,.32,"x",CARBON,24)
        m.cylinder((side*21.2-.12,26,7.1),4.88,4.88,.24,"x",CARBON[1],24)
        # Faceted lens recess follows the fender at each bend, with the light inset.
        lamp_path = [shell.at(side*u,y,.35) for u,y in
                     [(.49,39),(.65,37.6),(.79,35.8),(.89,33.7)]]
        for a,b in zip(lamp_path,lamp_path[1:]):
            tube(m,a,b,.82,SEAL,sides=8)
            tube(m,(a[0],a[1]+.21,a[2]+.43),(b[0],b[1]+.21,b[2]+.43),.36,BULB,sides=8)
        x = side*21.42
        m.face([(x,23.5,8.4),(x,26.1,10.3),(x,28.7,10.2),
                (x,27.5,9.6),(x,25.0,9.3)],"#727887")
        m.cylinder((side*21.4-.11,26,7.1),.9,.9,.22,"x","#747b85",12)
        if side < 0:
            detail(glass,[(.68,5.6),(.77,5.6),(.67,10.1),(.52,12.1)],"#a4afba",.87)
        for y in (-24,-22.3,-20.6):
            a,b = shell.at(0,y,.4),shell.at(side*.14,y,.4)
            tube(m,a,b,.27,CARBON[1],sides=6)
        detail(glass,[(.42,3),(.55,1),(.70,2),(.74,7),(.42,8)],"#50596a",.5)
        for a,b in zip(glass.stations,glass.stations[1:]):
            tube(m,glass.at(side,a[0]),glass.at(side,b[0]),.29,SEAL)
        for a,b in zip(shell.stations[:2],shell.stations[1:3]):
            tube(m,shell.at(side,a[0],-.55),shell.at(side,b[0],-.55),.44,"#b95f58")
        m.face([(side*17.7,-9,14),(side*18.2,-13,10.4),(side*18.3,13,7.7),
                (side*17.9,8.4,10.5)],SHOULDER[0])
    glass.inlay(m,[(-.22,6),(-.16,4),(.16,4),(.24,6),(.28,12),(-.28,12)],"#677080",.64)
    glass.oval(m,0,13,.15,.92,SEAL,.7)
    glass.inlay(m,[(-.25,-14),(.25,-14),(.19,-4),(-.19,-4)],CARBON,.6)
    # Subtle bonnet crease and the black splitter under the front lip.
    for sign in (-1,1):
        points = [shell.at(sign*u,y,.3) for u,y in ((.64,19),(.61,24),(.48,32),(.26,38))]
        for a,b in zip(points,points[1:]):
            tube(m,a,b,.24,SHOULDER[1],sides=6)
        m.face([(sign*2,43.3,5),(sign*7,42.8,7.4),(sign*13,42.2,6.8),
                (sign*15,42.1,4.8)],CARBON[0])
    m.box(-6.5,43,4.65,13,.5,2.1,CARBON)
    return m

if __name__ == "__main__":
    bake_car(HERE,"McLarenSpeedtail",speedtail(),WHEELS,SPOKE,8,
             half_width=20,rear=-54,front=43,lamp=(14.5,35,13.5),door_y=5,
             speed=418,acceleration=555,brake=747,turn=119,lateral_settle_time=.19,
             inks={"#4b586b":ICE+SHOULDER,"#323944":PANE+CARBON})
