"""Beach ice cream counter, with its striped hinged shutter and roof cone."""
from math import cos,pi,sin,tau
from pathlib import Path
import sys
from PIL import Image

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import BULB,DARK,STEEL,Model,bake,cabin,mirrors,panel,render_at_density,tires
from commercial_art import rear_doors,rear_lights
from parked_vehicles import GLASS

VANILLA=("#c6b5a0","#e3d2b6","#f2e4c9")
BERRY=("#b97e88","#d3969b","#e9afb0")
WAFFLE=("#ac8255","#c9a36d","#e3bf88")
MINT=("#638c7e","#87aa97","#aac4aa")
WHEELS=(13.1,(-18,17),6.5,4.4)
SIZE=(106,142)
INKS={"#978876":VANILLA,"#946674":BERRY,"#8b694a":WAFFLE,"#4e7065":MINT}


def roof_sign(m):
    m.box(-4,-8,34.7,8,8,1.6,VANILLA)
    def ring(radius,z):
        return [(radius*cos(i*tau/12),-4+radius*sin(i*tau/12),z) for i in range(12)]
    levels=[(1.5,36.1),(5.0,44.5),(6.9,45.5),(7.3,49.1),(5.6,52.6),(2.8,54.2)]
    for i,((r,z),(r2,z2)) in enumerate(zip(levels,levels[1:])):
        m.solid(ring(r,z),ring(r2,z2),WAFFLE if i==0 else BERRY)


def van(open_counter):
    m=Model()
    tires(m,*WHEELS)
    panel(m,(13.4,-27,26.2,7.1,2),(14.8,-27.5,26.4,14,2),BERRY)
    panel(m,(14.8,-27.5,26.4,14,2),(14.5,-27,26.1,20,2),VANILLA)
    cabin(m,(14.4,7,26,19.9),(13.7,7.5,23.4,32.6),VANILLA,VANILLA)
    m.box(-14.4,-26.8,19.8,28.8,33.9,13.3,VANILLA)
    panel(m,(14.8,-27.3,23.8,32.6,1.9),(13.8,-26.5,23.3,35.2,2.5),VANILLA)
    rear_doors(m,13,-27.7,15,31.7,VANILLA)
    for s in (-1,1):
        m.face([(s*6.4+x,-27.85,z) for x,z in [(-4.2,22.2),(4.2,22.2),(4.2,29),(-4.2,29)]],GLASS)
        m.box(s*10.3-1.9,26,15.1,3.8,.9,2.8,BULB)
    mirrors(m,14.2,19.5,23.3,DARK)
    rear_lights(m,13.2,-28.3,9.8)
    if open_counter:
        m.box(-14.75,-23,18.5,1,26,13.8,MINT)
        m.box(-18.1,-23.5,18.4,4,27,1.4,WAFFLE)
        for y in (-17.5,-11.4):
            m.cylinder((-16.2,y,19.8),1,1.2,2.2,"z",VANILLA,10)
        m.box(-15.05,-6,23.4,.55,6.4,4.3,DARK)
    else:
        m.box(-14.9,-23.3,20.2,.75,26.8,10.3,VANILLA)
        m.box(-15.1,-13.6,20.7,.6,3.8,.8,DARK)
    extension=4.5 if open_counter else 1.45
    for i in range(7):
        y=-24+i*4.1
        col=BERRY if i%2==0 else VANILLA
        m.face([(-14.55,y,33.4),(-14.55,y+4.1,33.4),(-14.55-extension,y+4.1,32.3),(-14.55-extension,y,32.3)],col)
        m.box(-14.9-extension,y,31.3,.7,4.1,1.05,col)
    roof_sign(m)
    return m


if __name__=="__main__":
    bake(HERE,"IceCreamVan",van(False),size=SIZE,wheels=WHEELS,lamp=(10.3,26.9,16.6),
         footprint=[(-28,-12),(-25,-15),(24,-15),(27,-12),(27,12),(24,15),(-25,15),(-28,12)],
         door=(26,15),handling=dict(drive_speed=169,acceleration=221,braking=425,turn_speed=135),inks=INKS)
    opened=van(True)
    body,shadow=[Image.new('RGBA',(SIZE[0],SIZE[1]*8)) for _ in range(2)]
    for h in range(8):
        pic,shade,_=render_at_density(opened,(h-2)*pi/4,SIZE,INKS,1)
        body.paste(pic,(0,h*SIZE[1]));shadow.paste(shade,(0,h*SIZE[1]))
    body.save(HERE/'counter_open.png')
    shadow.save(HERE/'counter_shadow.png')
    scene=HERE/'IceCreamVan.tscn'
    scene.write_text(scene.read_text().replace('[node name="IceCreamVan"', '[ext_resource type="Script" path="res://vehicles/ice_cream_van/counter.gd" id="counter"]\n\n[node name="IceCreamVan"')
          .replace('instance=ExtResource("chassis")]','instance=ExtResource("chassis")]\nscript = ExtResource("counter")'))
