"""Metered island cab, drawn at map resolution from art/front.png and art/turns.png."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

HONEY = ("#ad783e", "#dba653", "#f3c76e")
ROOF = ("#444c46", "#59655b", "#75816e")
SIGN = ("#c4b5a3", "#e5d8bf", "#fff0d4")
WHEELS = (16, (-26, 25), 6.8, 4)


def taxi():
    m = Model()
    tires(m, *WHEELS)
    panel(m, (15.8,-40,39,5.6,3.6), (17.3,-41,40,11,3.6), HONEY)
    panel(m, (17.3,-41,40,11,3.6), (16.5,-40,39,16.6,4), HONEY)
    cabin(m, (16.2,-27,17,16.6), (13.6,-19,7.5,29.5), HONEY, ROOF, (.45,))
    panel(m, (15.8,17,38.8,16.5,3), (14.4,17.8,37.9,17.8,3.4), HONEY)
    panel(m, (15.5,-39.7,-26,16.5,3), (14.5,-39,-26.3,17.6,3), HONEY)
    panel(m, (7.2,-7,1.2,31.1,1), (7,-6.8,1,32.1,1), DARK)
    panel(m, (6.5,-6.6,.9,32.1,1), (5.5,-5.7,-.1,35.3,1.3), SIGN)
    for side in (-1, 1):
        for door_y in (-17, 0):
            for column in range(5):
                z = 10.6 + (column % 2)*1.8
                y = door_y + column*2.1
                # Follow the sloping door skin to keep both rows visible.
                m.face([(side*(17.5-(v-11)*.14),u,v) for u,v in
                        [(y,z),(y+2.1,z),(y+2.1,z+1.8),(y,z+1.8)]], ROOF)
            m.box(side*16.97-.25,door_y,15,.5,3.2,.95,DARK)
        m.box(side*12-2.9,39,11.9,5.8,1.3,3.5,BULB)
        m.box(side*12-1.3,40.2,7.2,2.6,.5,1.4,AMBER)
        m.box(side*12-2.6,-41.3,11.2,5.2,1.1,3.9,TAIL)
    mirrors(m,16,12.2,18.8,HONEY)
    for y in (-41.6,38.8):
        m.box(-14.2,y,6.5,28.4,1.8,2.4,STEEL)
    m.box(-7.4,39.8,11.4,14.8,.8,4.0,DARK)
    m.box(-6.6,40.6,13.4,13.2,.25,.75,STEEL)
    m.box(-3.5,-41.4,9.3,7,.65,2.4,SIGN)
    return m


if __name__ == "__main__":
    road_vehicle(HERE, "IslandTaxi", taxi(), WHEELS, half_width=18, rear=-42, front=41,
                 lamp=(12,40.4,13.6), door_y=2, speed=256, acceleration=414, brake=660,
                 turn=150, height=36, inks={"#775736":HONEY, "#3e493f":ROOF, "#74685e":SIGN})
