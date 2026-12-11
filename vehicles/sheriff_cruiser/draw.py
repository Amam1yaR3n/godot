"""Eight native-pixel headings for the island vehicle."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle_art import AMBER, BULB, DARK, STEEL, TAIL, Model, cabin, mirrors, panel, road_vehicle, tires

from math import cos, sin, tau
from compact_sedan.draw import compact, WHEELS
from emergency_art import BLUE, add_beacons, lightbar
from draw_beach import tube

BLACK = ("#24262a", "#34373b", "#484b50")
WHITE = ("#c4c4bc", "#e3e3db", "#f5f4ec")

BAR = (-3, 29.1, 19, BLUE)


def patrol():
    m=compact(BLACK, WHITE)
    panel(m,(12.1,-16.2,7.2,27.3,1.6),(11.7,-15.9,7,29,1.6),WHITE)
    for side in (-1,1):
        for a,b in [(-17,-3.9),(-3.5,12)]:
            m.face([(side*x,y,z) for x,y,z in [(15.6,a,6.4),(15.6,b,6.4),(16.1,b,11),(15.8,b,15),
                                                  (15.8,a,15),(16.1,a,11)]],BLACK)
            m.box(side*16.13-.2,a,10.2,.4,b-a,.85,"#c59c5e")
            m.box(side*16.05-.3,a+1.2,12.9,.6,2.85,.9,DARK)
        star=[]
        for i in range(12):
            angle=tau*i/12
            r=2.9 if i%2==0 else 1.6
            star.append((side*16.45,4.5+r*cos(angle),11.5+r*sin(angle)))
        m.face(star,"#b58b4a")
        m.box(side*7.5-.8,36,6.3,1.6,3.2,9.5,DARK)
    for z in (8.8,13):
        tube(m,(-7.7,38.2,z),(7.7,38.2,z),.7,DARK)
    lightbar(m, *BAR)
    tube(m,(8,-14.2,29),(8.2,-15.5,34.5),.52,DARK)
    return m


def add_driver_view():
    scene = HERE / "SheriffCruiser.tscn"
    text = scene.read_text().replace('[sub_resource type="CanvasItemMaterial"',
        '[ext_resource type="Script" path="res://vehicles/sheriff_cruiser/driver.gd" id="driver"]\n\n'
        '[sub_resource type="CanvasItemMaterial"', 1)
    text = text.replace('[node name="Beacon"',
        '[node name="DriverView" type="Sprite2D" parent="Sprite"]\n'
        'visible = false\nvframes = 8\nscript = ExtResource("driver")\n\n[node name="Beacon"', 1)
    scene.write_text(text)


if __name__ == "__main__":
    road_vehicle(HERE,"SheriffCruiser",patrol(),WHEELS,half_width=16,rear=-37,front=39,
                 lamp=(12,35.5,12.7),door_y=4,speed=224,acceleration=315,brake=665,turn=146,
                 height=36,density=2,compact_rolling=True,inks={"#191b20":BLACK,"#777972":WHITE})
    add_beacons(HERE,"SheriffCruiser",BAR,siren="siren.ogg")
    add_driver_view()
