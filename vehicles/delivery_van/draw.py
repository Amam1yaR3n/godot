"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from commercial_art import CREAM, NAVY, cab, rear_doors, rear_lights

WHEELS = (15.5,(-23,22),6.5,4.2)


def van():
    m = Model()
    tires(m,*WHEELS)
    panel(m,(15,-35,35,7.8,2),(16.7,-36,35.2,13,2),NAVY)
    cab(m,16.1,6,34.5,CREAM,22.5,36.5)
    panel(m,(16.2,-35.4,8,12,2),(15.9,-34.9,8.2,36.4,1.7),CREAM)
    panel(m,(15.9,-35,26.6,36.1,2),(15,-34,26.4,38.15,2.2),CREAM)
    for side in (-1,1):
        m.box(side*8-.65,-28,38.1,1.3,48,.75,CREAM)
        m.box(side*16.05-.4,-30,31, .8,34,1.25,DARK)
        for z in (17.3,22,26.7):
            m.box(side*16.1-.36,-26,z,.72,27,1.25,CREAM)
        m.box(side*16.22-.38,3,19,.76,1.25,3.4,DARK)
    rear_doors(m,13.4,-36.1,13.4,33.1,CREAM,3)
    rear_lights(m,16.5,-36.3,13)
    return m


if __name__ == "__main__":
    road_vehicle(HERE,"DeliveryVan",van(),WHEELS,half_width=17,rear=-36,front=36,
                 lamp=(12.5,35.3,16.5),door_y=15,speed=218,acceleration=310,brake=555,turn=128,
                 height=40,density=2,inks={"#76654f":CREAM,"#293e49":NAVY})
