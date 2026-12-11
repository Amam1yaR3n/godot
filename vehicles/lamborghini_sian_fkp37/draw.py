"""Sián FKP 37, with three-branch front optics and six hexagonal rear lamps."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import arch, bake_car, side_face, tube
from vehicle_art import BULB, Model

OLIVE=("#79794f","#9c9c66","#bfbd81")
BRONZE=("#8b6951","#b58c69","#d8ad86")
CARBON=("#303038","#45444b","#5b5960")
PANE=("#36414f","#505c69","#697484")
WHEELS=(18.4,(-25,26),7.4,4.3)
SPOKE=((.12,-.22),(.44,-.16),(.69,-.39),(.78,-.33),(.55,-.04),
       (.78,.22),(.74,.31),(.44,.07),(.14,.17))


def sian():
    m=Model()
    shell=Skin((0,.38,.68,.84,1),[(-43.8,13.9,12.8,13.3,13.7,13.7,12),
       (-40.8,18.6,16.2,16.4,17.1,16.5,14.1),(-32.4,19.9,17.8,18.4,19.1,18.7,15.4),
       (-24.5,20.1,19.4,20,19.7,19.1,17),(-16.5,18.9,20.2,19.7,18.7,17.5,15.7),
       (-8,18.3,18.4,18.3,17.4,16.8,14.2),(4.5,17.9,16.9,16.7,16.4,16.1,13.7),
       (15.8,18.8,16.7,16.3,17.6,17.7,15.3),(26,20,14.6,14.8,17.1,17.4,15.6),
       (34,19.7,12,12.4,15,15.4,13.6),(40,17.1,10.3,10.6,11.8,12.6,10.6),
       (43.2,10.3,9.8,9.9,10.1,10.1,8.8)])
    shell.draw(m,(OLIVE,OLIVE,OLIVE,OLIVE),OLIVE,CARBON)
    canopy=Skin((0,.64,.84,1),[(-27,6.7,20.1,20.2,19.9,19.3),(-20,10.0,23,22.7,21.6,19.1),
       (-13.2,12.1,25.1,24.9,23,18.1),(-8,13.6,26.2,26.1,24,17.8),
       (1.6,14.6,26.3,26,23.6,17),(11.5,14.6,21.4,21.2,19.6,16.8),
       (17.1,13.1,17.3,17.5,17.1,16.9)])
    for s in (-1,1):
        for a,b in zip(canopy.stations,canopy.stations[1:]):
            for i,(u,v) in enumerate(zip(canopy.lateral,canopy.lateral[1:])):
                col=PANE if a[0]>=1.6 or (i==2 and a[0]>=-13.2) else OLIVE
                m.face([canopy.at(s*u,a[0]),canopy.at(s*v,a[0]),canopy.at(s*v,b[0]),canopy.at(s*u,b[0])],col)
        tube(m,canopy.at(s*.84,1.6,.19),canopy.at(s*.99,14.6,.42),.50,CARBON)
        tube(m,canopy.at(s*.86,-11.5,.2),canopy.at(s,-8.7,.2),.43,CARBON)
        canopy.inlay(m,[(s*.19,8.2),(s*.45,8.2),(s*.52,11.4),(s*.17,11.4)],"#5b5e68",.7)
        centre=canopy.at(s*.34,9.8,.9)
        for u,y in ((.23,8.2),(.46,8.2),(.34,12.8)):
            tube(m,centre,canopy.at(s*u,y,.9),.25,BRONZE[0],sides=6)
        # Each Y is set into a deep inclined corner intake, spanning its upper and lower edges.
        def point(x,z,forward=0):
            return s*x,45.75-.39*(x-8)-.30*(z-9)+forward,z
        bezel=[point(x,z) for x,z in ((6.7,10.2),(9.7,12),(18.6,16.3),
                 (18.5,10.2),(16.9,6.3),(10.1,6.8))]
        # The tapered painted backs carry each light into the fender in side and rear views.
        m.solid([(x-.3*s,y-5.4,z+.25) for x,y,z in bezel],bezel,OLIVE)
        m.face([(x,y+.07,z) for x,y,z in bezel],CARBON[0])
        joint=point(14.35,11.55,.39)
        for x,z in ((8.3,11.1),(18.05,15.7),(16,7.0)):
            tube(m,joint,point(x,z,.46),.55,BULB,sides=8)
        for u,y,v,k in ((.40,16.5,.36,28.8),(.36,28.8,.32,39),(.84,20,.39,37)):
            tube(m,shell.at(s*u,y,.35),shell.at(s*v,k,.35),.30,OLIVE[0])
        shell.inlay(m,[(s*.41,23.8),(s*.56,23.2),(s*.43,28.3)],"#55573d",.60)
        blade=[(s*x,y,z) for x,y,z in ((0,43.8,4),(8,43.8,4),(11,42.8,4.1),(16.8,42,4.4),
                      (19.6,37,4.7),(18.2,41.6,5.8),(12,42.2,5),(0,43.1,5))]
        m.face(blade,CARBON[0])
        m.face([(0,43.5,5),(s*8,43.5,5),(s*7.4,43.5,8.4),(0,43.5,8.4)],CARBON[0])
        for axle in WHEELS[1]:
            arch(m,s,20.14,axle,7.4,.52,OLIVE)
        side_face(m,s,[(19.35,-16,17.8),(18.6,-6.2,15.1),(18.25,-10.8,8.1),(19,-14.7,10.3)],CARBON[0])
        side_face(m,s,[(18.6,-13.5,6.3),(18.7,13,6.3),(17.9,9.1,8.7),(17.9,-9.4,8.2)],CARBON)
        tube(m,(s*14.2,11.2,18.4),(s*19.4,10.4,19.8),.64,CARBON)
        m.cylinder((s*19.8,9.7,20.1),1.56,1.92,1.8,"y",OLIVE,8)
        # Geometric vents and a bronze fin occupy each raised rear shoulder.
        for y in (-35,-32,-29,-26,-23):
            shell.inlay(m,[(s*.57,y-.8),(s*.84,y-2.1),(s*.85,y+.1),(s*.60,y+1.3)],CARBON[0],.83)
        tube(m,shell.at(s*.74,-40,.7),shell.at(s*.63,-34.1,1.45),.52,BRONZE)
        # Triple hexagonal light cells and a high exhaust on each side of the centerline.
        m.box(s*11.2-5.9,-43.7,9.5,11.8,1.75,4.9,CARBON)
        for x in (7.8,11.4,15):
            m.cylinder((s*x,-43.94,12),1.64,1.64,.45,"y",CARBON[0],6)
            m.cylinder((s*x,-44.05,12),1.29,1.29,.38,"y","#c5635b",6)
        m.cylinder((s*2.05,-44.1,8.7),2,2,1.6,"y",BRONZE,6)
        m.cylinder((s*2.05,-44.3,8.7),1.52,1.52,.4,"y",CARBON[0],6)
    # Faceted transparent engine lid, both bronze banks separated by a central graphite spine.
    engine=Skin((0,.67,1),[(-35.5,3.6,18.7,18.7,18.2),(-29,7.2,20.6,20.7,19.6),
          (-21.7,8,23.5,23.2,22),(-17.5,5.3,24.4,24.3,23.5)])
    m.part("#484a43")
    engine.draw(m,(PANE,PANE))
    m.part()
    for s in (-1,1):
        for y in (-28.5,-26.8,-25.1,-23.4):
            tube(m,engine.at(s*.24,y,.68),engine.at(s*.58,y,.68),.36,BRONZE[1])
    canopy.inlay(m,[(-.75,3.1),(-.62,3.1),(-.39,9.9),(-.50,9.9)],"#9aa8b2",.84)
    return m


if __name__=="__main__":
    bake_car(HERE,"LamborghiniSianFKP37",sian(),WHEELS,SPOKE,7,metal=BRONZE,rim_metal=BRONZE,
             hub=.2,half_width=20.3,rear=-44.3,front=44,lamp=(15.4,37.9,12.2),door_y=3,
             speed=389,acceleration=571,brake=763,turn=133,lateral_settle_time=.18,
             inks={"#575743":OLIVE,"#39373b":CARBON,"#38424a":PANE})
