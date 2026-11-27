"""Delivery scooter from street_props/commercial/art/delivery_{east,south}.png and art/turns.png."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, motorcycle_wheel, panel, road_vehicle
from draw_beach import chain, tube
from driver_art import bake_rider

CREAM=("#baa689","#dbc4a1","#f2dfba")
TEAL=("#476a68","#678c82","#88a99a")
ORANGE=("#a55d3e","#ce7a4c","#ed965e")
WHEELS=(0,(-16,15),5.5,3.5)


INKS = {"#7f705a":CREAM,"#44625a":TEAL,"#804d36":ORANGE}
GRIP = (7.2, 9.1, 23.1)


def scooter(phase=0):
    m=Model()
    for y in WHEELS[1]:
        motorcycle_wheel(m,y,5.5,3.5,phase)
    panel(m,(4,-23,-2,6.5,2),(5.5,-21,-2,13,2.7),CREAM)
    panel(m,(4.7,-16,-2,13,2),(5,-15.7,-1,16.0,2.3),CREAM)
    panel(m,(4.5,-12.8,.2,16,2),(4.2,-12,1.2,18.5,2),TEAL)
    panel(m,(4,-4,10,4.5,2),(4.8,-4.5,10.5,6.9,2),CREAM)
    m.box(-3.7,-2,6.95,7.4,10.1,.65,DARK)
    panel(m,(4.7,7.5,11.5,6.6,1),(5.2,9.8,13,20,1),CREAM)
    panel(m,(2.7,11,20,9.8,2),(2.3,12,18,13.2,2),CREAM)
    tube(m,(0,12,14.6),(0,15,5.5),.9,STEEL)
    for s in (-1,1):
        chain(m,[(0,11.5,21.5),(s*5.4,10,23.0),(s*7.7,8.8,23.1)],.7,DARK)
        tube(m,(s*5.1,10,23),(s*7,10,28),.38,STEEL)
        m.cylinder((s*7,9.8,28),1.5,1.5,.7,"y",STEEL,12)
        chain(m,[(s*5.4,-17.4,11.3),(s*5.5,-14,12.2),(s*5.5,-11,11.4)],.5,TEAL)
    m.box(-2.2,10.8,20.5,4.4,2.9,3.8,CREAM)
    m.box(-1.6,13.7,21,3.2,.5,2.7,BULB)
    m.box(-4.7,-23.8,14.1,9.4,10.3,1.45,DARK)
    panel(m,(5.1,-24.2,-13.4,15.5,1.4),(5.9,-25,-12.5,23.2,1.4),ORANGE)
    panel(m,(6,-25,-12.5,23.1,1.3),(5.55,-24.6,-12.9,25.1,1.4),ORANGE)
    m.box(-1,-25.25,21.8,2,.6,1.3,DARK)
    # Delivery cloche on the back of the box.
    m.face([(-2.8,-25.15,18.3),(-2.1,-25.15,19.5),(0,-25.15,20.4),
            (2.1,-25.15,19.5),(2.8,-25.15,18.3)],"#f7dfb5")
    m.box(-3.4,-25.2,17.6,6.8,.28,.5,"#f7dfb5")
    m.box(-1.9,-23.4,9.1,3.8,.8,1.6,TAIL)
    return m


if __name__=="__main__":
    road_vehicle(HERE,"DeliveryScooter",scooter(),WHEELS,half_width=6,rear=-25,front=21,
                 lamp=(0,14,22.2),door_y=-3,speed=197,acceleration=380,brake=605,turn=190,
                 driver_scene="DeliveryRider.tscn",height=40,density=2,pose_model=scooter,
                 combustion=False,enclosed=False,single_lamp=True,
                 inks=INKS)
    # Sit ahead of the cargo box, inclining the shoulders as road speed rises.
    bake_rider(HERE, scooter(), INKS, seat=(0, -4.8, 18.4), grip=GRIP,
               poses=[(3, 0), (7, 0), (11, 0)])
