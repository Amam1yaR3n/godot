"""Offset-cab dock tug, with a separately articulated insulated-fish-box cart."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB, DARK, STEEL, TAIL, Model, cabin, panel, road_vehicle, tires
from commercial_art import IVORY
from trailer_art import attach_trailer, bake_trailer
from parked_vehicles import tube

RUST=("#a25f48","#c17c59","#dd9870")
YELLOW=("#b0894e","#d3ab65","#e7be77")
COOLER=("#558382","#76a5a1","#9cbcb1")
WHEELS=(11.6,(-11.8,11.8),5.8,4)


def tug():
    m=Model()
    tires(m,*WHEELS)
    panel(m,(11.8,-19.6,20,5.6,2),(12.8,-19.7,20,10,2),DARK)
    panel(m,(12.7,-19.7,20,10,2),(13.1,-19.2,19.7,15.4,2),RUST)
    shifted=Model()
    cabin(shifted,(6.15,-7.4,12,15.5),(5.95,-7,10.5,29.8),IVORY,IVORY)
    for pts,material in shifted.faces:
        m.face([(x-5.5,y,z) for x,y,z in pts],material)
    m.box(2.2,-3,15.5,8.6,11.8,.45,DARK)
    for y in (-2.2,.2,2.6,5,7.4):
        m.box(2.8,y,16,7.4,.8,.32,STEEL)
    m.box(-9,-17,15.4,18,6,.75,STEEL)
    for s in (-1,1):
        m.box(s*8.6-1.7,19.6,11.8,3.4,.9,2.4,BULB)
        m.box(s*8.6-1.6,-20.1,11.5,3.2,1,2,TAIL)
    m.box(-2,-22.1,5,4,3.7,2.3,YELLOW)
    return m


def ice_cart():
    m=Model()
    tires(m,12,(0,),5.3,4.2)
    panel(m,(11.7,-13.2,13.2,5,1),(13,-13.6,13.6,7.9,1),STEEL)
    for x,paint in [(-5.8,COOLER),(5.8,IVORY)]:
        for z in (8.1,14.2):
            m.box(x-5.3,-9.1,z,10.6,18.2,5.4,paint)
            m.box(x-5.55,-9.35,z+4.7,11.1,18.7,1.3,paint)
        for y in (-10.1,10.1):
            tube(m,(x,y,7.8),(x,y*.91,20.5),.64,YELLOW)
        m.box(x-.64,-9.3,20.2,1.28,18.6,.6,YELLOW)
    return m


if __name__=="__main__":
    inks={"#824e3e":RUST,"#8c7145":YELLOW,"#807e72":IVORY,"#436a69":COOLER}
    road_vehicle(HERE,"HarborTractor",tug(),WHEELS,half_width=13.7,rear=-21.7,front=20.5,
                 lamp=(8.6,20.5,13),door_y=2,speed=154,acceleration=293,brake=445,turn=168,
                 height=32,inks=inks,density=2)
    bake_trailer(HERE,"CoolerCart",ice_cart(),(12,(0,),5.3,4.2),inks,
                 [(-13.6,-13),(13.6,-13),(13.6,13),(-13.6,13)],(12.6,8),
                 size=(65,80),density=2)
    (HERE/"HarborTug.tscn").write_text('''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://vehicles/harbor_tug/HarborTractor.tscn" id="tractor"]

[node name="HarborTug" instance=ExtResource("tractor")]
impact_mass = 1.7
drive_speed = 141.0
acceleration = 235.0
braking = 389.0
turn_speed = 105.0
''')
    attach_trailer(HERE/"HarborTug.tscn","CoolerCart",21.6,32,49)
