"""Bake the Iron Shield patrol truck at the same pixel density as the county cruiser."""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, TAIL, Model, mirrors, panel, road_vehicle, tires
from emergency_art import BLUE, add_beacons, lightbar
from parked_vehicles import GLASS, tube

PINE = ("#47574a", "#63745e", "#829079")
CREAM = ("#bda888", "#ddc9a9", "#f1dfbe")
IRON = ("#414448", "#595c5e", "#787a76")
GOLD = "#c4954e"
GASKET = "#49545a"
WHEELS = (17.5, (-24, 24), 8.8, 5.4)
BAR = (3.5, 38, 21, BLUE)


def fender(model, side, axle):
    # Separate convex sections leave the tire and the underside of the arch exposed.
    arch = [(-12, 8), (-12, 15), (-7, 21), (7, 21), (12, 15), (12, 8)]
    inner = [(-9.5, 8), (-9.5, 13.7), (-5.8, 17.7), (5.8, 17.7), (9.5, 13.7), (9.5, 8)]
    model.part("#41464a")
    for i in range(len(arch) - 1):
        section = [arch[i], arch[i+1], inner[i+1], inner[i]]
        model.solid([(side*16, axle+y, z) for y,z in section],
                    [(side*20.8, axle+y, z) for y,z in section], IRON)
    model.part()


def side_panels(model, side):
    def plate(x, points, paint):
        model.face([(side*x, y, z) for y,z in points], paint)

    door = [(-8, 11), (6, 11), (12, 18), (12, 23), (7, 33), (-8, 33)]
    model.part("#877b64")
    plate(17.25, door, CREAM)
    model.detail()
    plate(17.35, [(-7, 12), (5.8, 12), (9, 16), (-7, 13.5)], GOLD)
    for back, front in [(-29, -20), (-18.5, -10.5), (-6.4, 8)]:
        nose = front - 2 if front > 0 else front
        plate(17.5, [(back,25), (front,25), (nose,31.5), (back,31.5)], GASKET)
        plate(17.62, [(back+.8,26), (front-1.1,26), (nose-.6,30.7), (back+.8,30.7)], GLASS)
    plate(17.55, [(-6,19), (-4.4,19), (-4.4,23), (-6,23)], IRON)
    badge = []
    for i in range(12):
        angle = tau*i/12
        radius = 3.5 if i % 2 == 0 else 1.9
        badge.append((2+radius*cos(angle), 20+radius*sin(angle)))
    plate(17.55, badge, GOLD)
    model.box(side*18-1.4, -11, 7, 2.8, 22, 2, IRON)
    model.part()


def truck():
    m = Model()
    tires(m, *WHEELS)
    panel(m,(15,-36,36,8,3),(17,-36,36,13,3),PINE)
    panel(m,(17,-36,36,13,3),(17,-36,36,20,3),PINE)
    # Vertical sides receive the cream door and recessed ports. The front face slopes.
    panel(m,(17,-35.5,17,20,2),(17,-35.5,8.5,34,2),PINE)
    m.part("#485746")
    panel(m,(17,-35.5,8.5,34,2),(15.5,-34,7.7,38,2.6),PINE)
    m.part("#515953")
    panel(m,(7.8,-29,-15,38,1.5),(7.2,-28.5,-15.5,39.8,1.5),IRON)
    panel(m,(7.2,-28.5,-15.5,39.8,1.5),(6.7,-28,-16,40.6,1.5),PINE)
    m.detail()
    for x in (-5.1,5.1):
        for y in (-26.4,-17.7):
            m.box(x-.5,y-.6,40.7,1,1.2,.35,"#a0a596")
    m.part("#4c5849")
    panel(m,(13.8,16.4,35.8,20,2),(12.5,16.7,34.2,22.7,2.6),PINE)
    m.part("#626f5b")
    panel(m,(7,20,30.5,22.7,1.1),(6.6,20.5,30,23.6,1.1),PINE)
    for s in (-1, 1):
        side_panels(m,s)
        for axle in WHEELS[1]:
            fender(m,s,axle)
        # Two windscreen ports follow the slope of the armored front bulkhead.
        def windshield(x,z,depth):
            return (s*x, 17 - (z-20)*8.5/14 + depth, z)
        for left,right,bottom,top,offset,paint in [
            (.65,14.2,21.7,32.8,.3,IRON), (1.65,13,23.4,31.5,.46,GLASS)
        ]:
            m.face([windshield(x,z,offset) for x,z in [
                (left,bottom+1), (left+1,bottom), (right-1,bottom),
                (right,bottom+1), (right,top-1), (right-1,top),
                (left+1,top), (left,top-1)]], paint)
        m.detail()
        m.face([windshield(x,z,.6) for x,z in
                [(4,25.6), (5.5,25.6), (8.7,29.8), (7.2,29.8)]], "#aabcc0")
        m.part()
        m.box(s*13-3.2,35.8,13,6.4,1.3,5.3,IRON)
        m.box(s*13-2.4,37.15,14,4.8,.5,3.4,BULB)
        m.box(s*15.1-.45,37.7,14,.9,.3,3.4,AMBER)
        m.box(s*8.8-.95,36.5,8.7,1.9,3,10.1,IRON)
        # Individual armored rear doors and their small inset windows.
        m.part("#3f4d41")
        m.box(s*7.25-6.8,-36.6,12.8,13.6,1.1,20.1,PINE)
        m.detail()
        m.box(s*7.25-4.5,-36.9,24,9,.6,6.7,GASKET)
        m.box(s*7.25-3.8,-37.05,24.7,7.6,.4,5.3,GLASS)
        m.box(s*2.1-.65,-37.2,17.8,1.3,.8,3,IRON)
        m.box(s*15.3-1.7,-36.7,12.8,3.4,1,5.4,TAIL)
        m.part()
    m.box(-8,36.2,12.7,16,.75,5.9,GASKET)
    for z in (10,16.6):
        tube(m,(-9,39.3,z),(9,39.3,z),.86,IRON)
    m.box(-2.6,39.6,11.1,5.2,.8,2.5,CREAM)
    m.box(-15,-38,8,30,2.4,2.8,IRON)
    m.box(-3.3,-38.2,8.6,6.6,.4,1.5,CREAM)
    mirrors(m,17,10.5,24.3,PINE)
    lightbar(m,*BAR)
    return m


if __name__ == "__main__":
    road_vehicle(HERE, "ArmoredCruiser", truck(), WHEELS, half_width=20, rear=-38, front=40,
                 lamp=(13,37.65,15.7), door_y=3, speed=198, acceleration=246, brake=550,
                 turn=115, height=43, density=2, frame_size=(96,120), authored_contacts=True,
                 inks={"#303b33":PINE, "#73695a":CREAM, "#323539":IRON},
                 compact_rolling=True, driver_scene="ArmoredCabin.tscn")
    add_beacons(HERE, "ArmoredCruiser", BAR, siren="res://vehicles/sheriff_cruiser/siren.ogg")
