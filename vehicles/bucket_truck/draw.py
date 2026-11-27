"""Two nested boom sections stowed over an enclosed municipal service body."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import DARK, STEEL, Model, panel, road_vehicle, tires
from commercial_art import ALLOY, IVORY, cab, rear_lights
from parked_vehicles import tube

GREEN=("#526e60","#6a8877","#8ca18d")
ARM=("#b27b40","#d39a4e","#ecb665")
BASKET=("#aaa18e","#ded5bd","#f2e8d1")
WHEELS=(14.1,(-22.6,23),7.2,4.7)


def bucket_truck():
    m=Model()
    tires(m,*WHEELS)
    panel(m,(13.7,-39,34.5,7.2,2),(15,-39.4,34.7,11.6,2),DARK)
    cab(m,15.3,6,35.2,IVORY,sill=21.2,top=35)
    panel(m,(14.5,-38.8,4,11.4,2),(15.1,-38.5,4,23.1,1.5),GREEN)
    for s in (-1,1):
        for y in (-34,-17.8):
            m.box(s*15.1-.3,y,13.6,.6,13.6,7.3,GREEN)
            m.box(s*15.5-.25,y+4.8,18.5,.5,3,1,ALLOY)
        for y in (-36,0):
            m.box(s*14.3-1.1,y-1.2,7.3,2.2,2.4,10.2,ALLOY)
            m.box(s*14.3-1.8,y-2.1,6.8,3.6,4.2,1.4,DARK)
            m.box(s*14.3-1.1,y-1.3,13.1,2.2,2.6,1.8,ARM)
    rear_lights(m,14.2,-39.4,9)
    m.cylinder((-2.5,-26,23.2),5.5,5.5,2.4,"z",ALLOY,12)
    m.box(-5.6,-29,25,6.2,6,3.2,ARM)
    # The longitudinal beams use square sections. An angled return places
    # the open bucket to one side of the rear deck.
    for a,b,r in [((-2.5,-26.3,27.1),(-4,3.2,36.6),2.7),
                  ((-4,3.2,37.1),(5,-29.3,38.4),2.35)]:
        tube(m,a,b,r,ARM,sides=4)
    for x,y,z in [(-2.5,-26,27),(-4,3.2,37),(5,-29.3,38.4)]:
        m.cylinder((x-2.5,y,z),2.2,2.2,5,"x",ALLOY,12)
    # Floor recessed below four walls and a raised ivory lip.
    m.box(2,-39.5,31.8,11.8,10.6,1.4,ALLOY)
    for x in (2,12.8):
        m.box(x,-39.5,33.2,1,10.6,9.6,BASKET)
        m.box(x-.35,-39.9,42.6,1.7,11.4,1.1,BASKET)
    for y in (-39.5,-29.9):
        m.box(2,y,33.2,11.8,1,9.6,BASKET)
        m.box(1.65,y-.35,42.6,12.5,1.7,1.1,BASKET)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"BucketTruck",bucket_truck(),WHEELS,half_width=16.7,rear=-40.1,front=36.5,
                 lamp=(11.7,36,16.5),door_y=14,speed=158,acceleration=206,brake=435,
                 turn=107,height=44,inks={"#445e51":GREEN,"#8f6639":ARM,"#827b70":BASKET+IVORY})
