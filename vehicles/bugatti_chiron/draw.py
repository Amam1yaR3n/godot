"""Two-tone Chiron with a horseshoe radiator and a three-dimensional swept side intake."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from collector_panels import Skin
from luxury_art import ALLOY, arch, bake_car, tube
from vehicle_art import BULB, Model

AZURE=("#5079a0","#77a2cc","#a5c7e2")
INDIGO=("#393b55","#4c506f","#626984")
GLASS=("#353e4c","#4b5768","#667385")
CARBON=("#2b2d38","#40414d","#545562")
SILVER=("#8794a5","#b6c3cd","#dde4df")
WHEELS=(18.1,(-25.1,24.4),7.5,4.3)
SPOKE=((.16,-.3),(.34,-.28),(.74,-.40),(.75,-.28),(.47,-.07),
       (.74,.19),(.72,.31),(.33,.05),(.18,.1))


def chiron():
    m=Model()
    widths=(0,.48,.78,1)
    joint=(-13,19.2,17.7,18.7,19.3,16.5)
    rear=Skin(widths,[
        (-42.3,13.7,13.5,13.3,13,11.8),(-40.6,17.4,16,15.9,15.3,13.4),
        (-35,19.8,18.1,18,18.6,15.5),(-26,20.1,19.4,19.5,20.1,17.2),joint])
    front=Skin(widths,[joint,(-5,18.7,17.2,17.9,18.2,15.6),(8,18.5,17.1,17.5,18.1,15.8),
        (18,19.7,16.6,17.1,18.5,16.7),(26,20,14.9,15.8,17.9,16.2),
        (34,19.4,13.1,14.2,15.7,13.9),(39.5,17,11.9,12.9,13.6,11.5),
        (42.4,12,10.7,10.9,11.4,9.8)])
    rear.draw(m,(INDIGO,INDIGO,INDIGO),INDIGO,CARBON)
    front.draw(m,(AZURE,AZURE,AZURE),AZURE,INDIGO)
    roof=Skin((0,.54,.82,1),[
        (-24.6,8.5,19.7,19.8,19.5,19.2),(-17.2,13.3,24,23.8,22,19.2),
        (-9.1,15,26.7,26.5,24.6,18.9),(-1.6,15.6,27.4,27.1,25,17.9),
        (4.8,15.7,26.5,26.2,24.1,17.8),(11.6,15.5,23.5,23,21.5,17.8),
        (17.5,14.7,18.8,18.8,18.1,17.5),(19,11.7,17.5,17.6,17.4,17.2)])
    for s in (-1,1):
        for a,b in zip(roof.stations,roof.stations[1:]):
            for i,(u,v) in enumerate(zip(roof.lateral,roof.lateral[1:])):
                mat=GLASS if a[0]>=4.8 or (i==2 and a[0]>=-17.2) else INDIGO
                m.face([roof.at(s*u,a[0]),roof.at(s*v,a[0]),roof.at(s*v,b[0]),roof.at(s*u,b[0])],mat)
        # The C terminates along the sill, clear of the physical front wheel.
        arc=[(s*x,y,z) for x,y,z in
             ((15.2,16.9,18.7),(13.4,9.9,23.2),(12.4,3.8,25.3),
              (12.6,-3.9,25.8),(14.2,-10.4,24.6),(17.2,-15.5,21.2),
              (19.7,-17.0,17.2),(19.7,-16.3,13.8),(19.45,-13.5,10.5),
              (19.1,-9,8),(18.8,-3,6.9),(18.7,12,6.7))]
        pocket=[(s*x,y,z) for x,y,z in ((19.5,-15.5,16.9),(19.35,-10.5,17.9),
                    (19.2,-7.7,16.8),(19,-6.9,8.8),(19.35,-12.7,11.1),(19.5,-15.5,14))]
        m.face(pocket,CARBON[0])
        for a,b in zip(arc,arc[1:]):
            tube(m,a,b,.67,SILVER)
        for axle,mat in zip(WHEELS[1],(INDIGO,AZURE)):
            arch(m,s,20.05,axle,7.5,.58,mat)
        # The engine intakes sit proud of the rear shoulders. Their mouths open toward the tail.
        pod=Skin((0,.63,1),[(-37,2.5,18.5,18.5,18),(-33,3.4,20.7,20.4,19),
                 (-25,3.6,22.6,22.1,20),(-20,2.5,22.5,22,19.9)])
        unit=Model()
        pod.draw(unit,(INDIGO,INDIGO))
        pod.inlay(unit,[(-.70,-35),(.70,-35),(.70,-25),(-.70,-25)],CARBON[0],1.2)
        for y in (-33.8,-31.6,-29.4,-27.2):
            tube(unit,pod.at(-.62,y,1.52),pod.at(.62,y,1.52),.36,"#828596")
        m.append(unit,(1,0),(s*8,0,0))
        tube(m,(s*15,14.7,18.6),(s*19.4,13,19.9),.5,CARBON)
        m.cylinder((s*19.8,12,20),1.62,1.8,1.9,"y",AZURE,16)
        # Cognac seat backs glimpsed through the tinted front screen.
        for y0,y1,low,high in ((8.8,10.1,.27,.43),(10.1,11.6,.21,.49),(11.6,14.8,.19,.51)):
            roof.inlay(m,[(s*low,y0),(s*high,y0),(s*high,y1),(s*low,y1)],"#947c71",.8)
        roof.inlay(m,[(s*.28,10.1),(s*.42,10.1),(s*.42,10.8),(s*.28,10.8)],GLASS[0],1.2)
        # An angled, flat optical carrier exposes four distinct cells even when seen head-on.
        def lamp_point(across,height,offset=0):
            return (s*(8.3+across),37.6-.33*across-.46*height+offset,
                    14.35+.15*across+height)
        m.face([lamp_point(x,h) for x,h in ((0,0),(8.7,0),(9.0,2.05),(8.45,2.5),(.45,2.5))],CARBON[0])
        for i in range(4):
            u=.48+i*2.12
            m.face([lamp_point(x,h,.22) for x,h in
                    ((u,.50),(u+1.33,.50),(u+1.33,1.88),(u,1.88))],BULB)
        line=[front.at(s*u,y,.32) for u,y in ((.74,18),(.61,24),(.43,31),(.27,37))]
        for a,b in zip(line,line[1:]):
            tube(m,a,b,.29,AZURE[0],sides=6)
        m.face([(s*6,42.55,5.8),(s*7.4,42.6,8.9),(s*12,42.6,9.5),
                (s*16.9,39.7,9.1),(s*17.2,39.4,6.7),(s*12,42.6,6.1)],CARBON[0])
    roof.inlay(m,[(-.79,7),(-.65,6.7),(-.35,13.2),(-.45,13.7)],"#a4b4bf",.89)
    tube(m,roof.at(-.68,16,.7),roof.at(-.12,17.2,.7),.30,CARBON[0])
    # Lean the base of the horseshoe toward the bumper so its opening reads from above.
    profile=[(-3.55,4.6),(-4.75,7.2),(-4.95,10.9),(-4.55,13.2),(-3.3,15.25),
             (-1.5,16.2),(0,16.4),(1.5,16.2),(3.3,15.25),(4.55,13.2),
             (4.95,10.9),(4.75,7.2),(3.55,4.6)]
    def radiator(x,z):
        return x,44.3-(z-4.6)*.24,z
    ring=[radiator(x,z) for x,z in profile]
    m.face(ring,CARBON[0])
    for a,b in zip(ring,ring[1:]+ring[:1]):
        tube(m,a,b,.56,ALLOY)
    for x in (-2.5,0,2.5):
        a,b=radiator(x,5.5),radiator(x,14)
        tube(m,(a[0],a[1]+.22,a[2]),(b[0],b[1]+.22,b[2]),.17,CARBON[2],sides=6)
    x,y,z=radiator(0,13.6)
    m.cylinder((x,y+.32,z),.77,.77,.37,"y","#b66060",12)
    tail=[(-18,-39.8,14.4),(-15,-42.2,13.8),(-8,-42.8,13.6),(0,-42.9,13.5),
          (8,-42.8,13.6),(15,-42.2,13.8),(18,-39.8,14.4)]
    for a,b in zip(tail,tail[1:]):
        tube(m,a,b,.92,CARBON)
        tube(m,(a[0],a[1]-.50,a[2]+.24),(b[0],b[1]-.50,b[2]+.24),.41,"#d97070")
    for x in (-2.1,2.1):
        m.box(x-1.83,-42.9,5.2,3.66,1.1,2.6,ALLOY)
        m.box(x-1.38,-43.07,5.7,2.76,.25,1.56,CARBON[0])
    return m


if __name__=="__main__":
    bake_car(HERE,"BugattiChiron",chiron(),WHEELS,SPOKE,5,
             half_width=20.2,rear=-43.1,front=44.5,lamp=(13.6,35.9,14.5),door_y=4,
             speed=426,acceleration=574,brake=782,turn=122,lateral_settle_time=.20,
             inks={"#405976":AZURE,"#303347":INDIGO,"#35404c":GLASS})
