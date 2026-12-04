from pathlib import Path
from math import sin, tau
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, CREAM, LIGHT, SAND, TRIM, INK, GLASS, FRAME, CORAL, JADE, GOLD

from weapon_case import place_weapon_case

WALL=(-164,-151,164,91)
BAY=(-41,-151,41,51)


def draw(b):
    b.ground((-171,-175,171,119))
    b.shadow(WALL)
    b.layer('VehiclePassage',BAY,-1)
    b.box((-40,-255,40,51),0,1,'#938e82',SAND)
    for x in (-36,36): b.line([(x,-254,1),(x,21,1)],GOLD,2)
    b.face([(-6,-92,1),(0,-82,1),(6,-92,1),(2,-92,1),(2,-101,1),(-2,-101,1),(-2,-92,1)],LIGHT)
    b.layer('Garage',WALL)
    b.solids.extend([('WestShops',(-164,-151,-41,91)),('EastCore',(41,-151,164,91)),('ShopBack',(-41,51,41,91))])
    b.box(WALL,0,195,SAND,CREAM)
    f=Facade(b,WALL)
    if b.view=='Front':
        for l in (15,171):
            f.window(l,l+72,9,41,4)
            f.door(l+74,23,h=47)
            f.window(l+98,l+128,9,41,2)
            f.rect(l,48,l+128,52,CORAL if l==15 else JADE,TRIM)
    elif b.view=='Back':
        f.rect(123,0,205,48,'#59615b',INK)
        f.poly([(124,0),(204,0),(193,16),(135,16)],'#8a897c')
        f.door(18,23,h=47)
        f.window(240,306,17,37,3)
    else:
        f.door(12,21,h=47)
    for floor in range(3):
        z=53+47*floor
        f.rect(2,z,f.width-2,z+40,'#636e69',INK)
        f.rect(3,z+1,f.width-3,z+12,'#9a998b')
        for x in range(12,f.width-16,43):
            f.line(x,z+1,x+7,z+11,GOLD,2)
            f.line(x,z+35,x+9,z+35,'#ddcc9d',2)
        for x in range(3,f.width-6,66): f.rect(x,z,x+7,z+40,CREAM,TRIM)
        f.line(2,z+39,f.width-2,z+39,TRIM)
        if b.view=='Side':
            ramp=[(5,z+2),(f.width-5,z+36),(f.width-5,z+45),(5,z+11)]
            if floor%2: ramp=[(f.width-x,h) for x,h in ramp]
            f.poly(ramp,CREAM,TRIM)
        if b.view=='Back':
            f.window(6,52,z+4,z+34,1)
            f.line(10,z+5,45,z+30,LIGHT,2)
    if b.view=='Front':
        for z in (55,102,149):
            points=[]
            for x in range(1,131):
                y=z+round(7*sin((x+13)*tau/131))
                points.append((x,y))
                if x%5<=1: f.line(x,y,x,y+36,JADE if x%5 else FRAME)
            for dz in (0,36):
                b.pen.line([f.point(x,y+dz) for x,y in points],LIGHT,2)
    b.roof(WALL,195)
    # A 66 × 32 px car fits the 78 × 44 px stalls; the middle aisle stays clear.
    for x in range(-150,115,44):
        for y,to in ((-143,-65),(83,5)):
            b.line([(x,y,197),(x,to,197)],GOLD,2)
            stop=y+3 if y<to else y-7
            b.box((x+8,stop,x+35,stop+3),197,199,LIGHT,TRIM)
    b.box((111,-142,152,-104),196,220,LIGHT,CREAM)
    b.unit((120,-136,142,-121),221)



def gate(folder,view):
    b=Building(view)
    x,y=b.project(-38,-156)
    tx,ty=b.project(38,-156)
    from commercial_pixel import ORIGIN
    size=(max(4,abs(tx-x)),max(4,abs(ty-y)))
    p=folder/f'WaveGarage{view}.tscn'
    s=p.read_text().replace('[node name="WaveGarage', '''[ext_resource type="Script" path="res://buildings/wave_garage/entry_gate.gd" id="gate"]

[sub_resource type="CircleShape2D" id="trigger"]
radius = 85.0

[sub_resource type="RectangleShape2D" id="arm"]
size = Vector2(%d,%d)

[node name="WaveGarage'''%size,1)
    s+=f'''
[node name="EntryGate" type="StaticBody2D" parent="."]
position = Vector2({x-ORIGIN[0]},{y-ORIGIN[1]})
script = ExtResource("gate")
closed_span = Vector2({tx-x},{ty-y})

[node name="Arm" type="CollisionShape2D" parent="EntryGate"]
position = Vector2({(tx-x)/2},{(ty-y)/2})
shape = SubResource("arm")

[node name="Approach" type="Area2D" parent="EntryGate"]
position = Vector2({(tx-x)/2},{(ty-y)/2})
collision_layer = 0
collision_mask = 3
monitorable = false

[node name="Range" type="CollisionShape2D" parent="EntryGate/Approach"]
shape = SubResource("trigger")
'''
    cx, cy = b.project(22, -137)
    if view == "Back":
        # The south-facing mouth is painted into the main facade sprite.
        s = place_weapon_case(s, "Garage", cx-ORIGIN[0], cy-b.bounds(WALL)[3], 2, shelf=True)
    else:
        s = place_weapon_case(s, ".", cx-ORIGIN[0], cy-ORIGIN[1], 2, shelf=True)
    p.write_text(s)


if __name__=='__main__':
    draw_views(__file__,'WaveGarage',draw)
    for v in ('Front','Back','Side'): gate(Path(__file__).parent,v)
