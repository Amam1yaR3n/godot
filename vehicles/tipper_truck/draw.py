"""Tipper body, open tailgate, hydraulic ram and diminishing gravel load."""
from math import cos,sin,pi
from pathlib import Path
import sys

from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from vehicle_art import DARK, STEEL, Model, bake, render_at_density, rolling_sheets, tires
from commercial_art import cab, rear_lights
from parked_vehicles import tube

BLUE=("#526c85","#6f8ea5","#93adc0")
RUST=("#9c604a","#bf7858","#d9926a")
ROCK=("#807568","#a79a83","#c5b59e")
WHEELS=(14.2,(-21.5,23),7.4,4.7)
SIZE=(112,152)
INKS={"#40596d":BLUE,"#7f4e3d":RUST,"#6b6257":ROCK}


def box_bed(angle,fill):
    m=Model()
    m.box(-11.8,-31.5,14,23.6,34.2,1.5,RUST)
    for s in (-1,1):
        inner=[(s*11.4,-31.5,15),(s*11.4,2.7,15),(s*15.4,4,25.5),(s*15.4,-32.4,25.5)]
        outer=[(x+s*1.2,y,z) for x,y,z in inner]
        m.solid(inner,outer,RUST)
        m.box(s*16-.85,-33.1,25.4,1.7,37.6,1.65,RUST)
        for y in (-26,-14,-2):
            tube(m,(s*12.7,y,15.3),(s*16.7,y,25.1),.95,RUST,sides=4)
    m.solid([(-12,2.7,15),(12,2.7,15),(15.8,4,25.8),(-15.8,4,25.8)],
            [(-12,3.8,15),(12,3.8,15),(15.8,5.1,25.8),(-15.8,5.1,25.8)],RUST)
    def lift(pt):
        x,y,z=pt
        y+=31
        z-=14
        return (x,-31+y*cos(angle)-z*sin(angle),14+y*sin(angle)+z*cos(angle))
    gate=Model()
    gate.solid([(-11.8,-31.4,14.7),(11.8,-31.4,14.7),(15.7,-32.2,25.9),(-15.7,-32.2,25.9)],
               [(-11.8,-32.4,14.7),(11.8,-32.4,14.7),(15.7,-33.2,25.9),(-15.7,-33.2,25.9)],RUST)
    # Top-hinged tailgate swings clear as the bed rotates upwards.
    for pts,mat in gate.faces:
        transformed=[]
        for x,y,z in pts:
            dy,dz=y+32.2,z-25.9
            a=-angle*1.5
            transformed.append((x,-32.2+dy*cos(a)-dz*sin(a),25.9+dy*sin(a)+dz*cos(a)))
        m.face(transformed,mat)
    if fill>0:
        for x,y,r,h in [(-5,-22,7.2,7),(4.2,-18,8.3,10),(-4,-10,8,11),(5,-5.4,7.5,6),(-3,-16,6,12)]:
            base=[(x+r*cos(i*pi/3),y+r*sin(i*pi/3),15.6) for i in range(6)]
            crown=(x-.8,y+.9,15.6+h*fill)
            for i in range(6):
                m.face([base[i],base[(i+1)%6],crown],ROCK)
    return [(list(map(lift,pts)),mat) for pts,mat in m.faces]


def tipper(angle=0,fill=1):
    m=Model()
    tires(m,*WHEELS)
    m.box(-12,-34.2,7.4,24,69.1,5.1,DARK)
    cab(m,15,6,35.8,BLUE,sill=21.1,top=34.5)
    rear_lights(m,13,-34.6,9)
    tube(m,(0,-3.5,11),(0,-31+28*cos(angle),14+28*sin(angle)),1.7,STEEL)
    m.faces.extend(box_bed(angle,fill))
    return m


if __name__=="__main__":
    bake(HERE,"TipperTruck",tipper(),size=SIZE,wheels=WHEELS,lamp=(11.4,36.5,16.5),
         footprint=[(-34,-12),(-31,-16),(32,-16),(36,-12),(36,12),(32,16),(-31,16),(-34,12)],
         door=(27,16),handling=dict(impact_mass=3.0,drive_speed=155,acceleration=167,deceleration=169,braking=328,
         turn_speed=108,reversal_deceleration=147),inks=INKS)
    empty,_,_,_,_=rolling_sheets(tipper(fill=0),SIZE,WHEELS,INKS)
    empty.save(HERE/"empty.png")
    w,h=SIZE
    states=Image.new('RGBA',(12*w,8*h))
    shadows=Image.new('RGBA',states.size)
    angles=(0,8,18,29,42,49,49,42,29,18,8,0)
    for step,angle in enumerate(angles):
        m=tipper(angle*pi/180,max(0,1-max(0,step-2)/3))
        for head in range(8):
            frame,shade,_=render_at_density(m,(head-2)*pi/4,SIZE,INKS,1)
            states.paste(frame,(step*w,head*h));shadows.paste(shade,(step*w,head*h))
    states.save(HERE/"unloading.png")
    shadows.save(HERE/"unloading_shadow.png")
    scene=HERE/'TipperTruck.tscn'
    scene.write_text(scene.read_text().replace('[node name="TipperTruck"', '[ext_resource type="Script" path="res://vehicles/tipper_truck/tipper.gd" id="work"]\n\n[node name="TipperTruck"')
         .replace('instance=ExtResource("chassis")]','instance=ExtResource("chassis")]\nscript = ExtResource("work")'))
