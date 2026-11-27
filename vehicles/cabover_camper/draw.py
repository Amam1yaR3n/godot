"""Island motorhome with an over-cab berth, starboard awning and rear access ladder."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, Model, panel, road_vehicle, tires
from commercial_art import cab, rear_lights
from parked_vehicles import GLASS, tube

IVORY = ("#baa998","#dfcfb8","#eee2ca")
STRIPE = ("#a3634f","#c58163","#da9772")
WHEELS = (18.5,(-33,31),7.6,4.5)


def camper():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(17.5,-51,48,8.2,2.4),(19.8,-52,48.4,13,2.2),STEEL)
    cab(m,17,8,47,IVORY,21.2,34.8)
    panel(m,(19.8,-51.4,12,12,2),(19.8,-51.4,12,45.3,2),IVORY)
    panel(m,(19.6,-51.4,35,35.9,2),(19.8,-51.4,37.6,45.3,2.6),IVORY)
    panel(m,(19.8,-51.4,37.6,45.3,2.6),(18.5,-50,36,47.2,2.5),IVORY)
    m.box(-11,37.4,40,22,.9,4.2,GLASS)
    for s in (-1,1):
        for lo,hi in [(-42,-18),(-14,-3)]:
            m.box(s*19.85-.25,lo,27.5,.5,hi-lo,10.9,GLASS)
        for z,thickness in [(19.8,2),(23.1,.85)]:
            m.box(s*19.83-.3,-49.2,z,.6,58,thickness,STRIPE)
    # Starboard entry and rolled canopy share the same side when the coach turns.
    m.box(-20.25,-3.6,12.2,.8,12.3,28.5,DARK)
    m.box(-20.55,-2.7,13.2,.65,10.6,26.5,IVORY)
    m.box(-20.9,-1.4,29,.6,7.8,8.4,GLASS)
    m.box(-21.4,-3,10.7,2.4,11.5,1.1,STEEL)
    m.cylinder((-20.4,-45,42.7),1.5,1.5,53,"y",STRIPE,12)
    for y in range(-42,8,8):
        m.cylinder((-20.4,y,42.7),1.55,1.55,3.2,"y",IVORY,12)
    for y in (-39,17):
        m.box(-7.6,y,47.2,15.2,9.5,1.5,DARK)
        m.box(-6.8,y+.9,48.7,13.6,7.8,.4,GLASS)
    panel(m,(6.5,-14,-1,47.2,1),(6,-13.4,-1.6,50.2,1),IVORY)
    for y in (-11,-8.5,-6):
        m.box(-3.5,y,50.15,7,.75,.3,DARK)
    m.box(.5,-52,28.2,15.6,.8,10.4,GLASS)
    for x in (-14,-7):
        tube(m,(x,-52.8,13),(x,-52.8,50),.8,STEEL)
        tube(m,(x,-52.8,50),(x,-49,48.2),.7,STEEL)
    for z in range(15,51,5):
        tube(m,(-14,-53,z),(-7,-53,z),.6,STEEL)
    rear_lights(m,19,-52.2,15)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"CaboverCamper",camper(),WHEELS,half_width=21,rear=-54,front=49,
                 lamp=(13.4,47.7,16.5),door_y=21,speed=178,acceleration=205,brake=433,
                 turn=90,height=52,inks={"#7a6c5e":IVORY,"#855745":STRIPE},density=2)
