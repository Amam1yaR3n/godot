"""Draw Station 7 on its native pixel grid and assemble the three Godot scenes."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
RES = 'res://buildings/fire_rescue_station'
OX, OY = 177, 190
INK, REVEAL = '#62564b', '#826e58'
CREAM, LIGHT, SAND = '#e6c9a5', '#f2dcb4', '#c4a98e'
RED, CORAL, OXBLOOD = '#af6052', '#d08268', '#77483f'
ROOF, COPING = '#c3bdae', '#ddd4be'
TEAL, GLASS, GLINT = '#4d7472', '#658482', '#a5b8aa'
GOLD, BLUE = '#e1b276', '#477c82'


class Layer:
    def __init__(self):
        self.image = Image.new('RGBA', (356, 314))
        self.pen = ImageDraw.Draw(self.image)

    def rect(self, box, fill, edge=None):
        x, y, r, b = box
        self.pen.rectangle((OX+x, OY+y, OX+r, OY+b), fill, edge)

    def line(self, points, fill):
        self.pen.line([(OX+x, OY+y) for x,y in points], fill)

    def poly(self, points, fill, edge=None):
        self.pen.polygon([(OX+x, OY+y) for x,y in points], fill, edge)


def project(view, x, y):
    if view == 'Back':
        return -x, round(-0.6*y)
    if view == 'Side':
        return y, round(0.6*x)
    return x, round(0.6*y)


def footprint(view, box):
    x, y, r, b = box
    a, c = project(view,x,y), project(view,r,b)
    return min(a[0],c[0]), min(a[1],c[1]), max(a[0],c[0]), max(a[1],c[1])


def window(p, x, y, w, h, panes):
    p.rect((x-1,y-1,x+w,y+h+1), LIGHT, REVEAL)
    p.rect((x,y,x+w-1,y+h-1), GLASS, '#4d5f5a')
    for i in range(panes):
        a=x+round(i*w/panes)
        if i:
            p.line([(a,y),(a,y+h-1)], SAND)
        p.line([(a+3,y+h-3),(a+6,y+h-6)], GLINT)


def block(p, box, h, garage):
    x, y, r, b = box
    top=b-h
    p.rect((x,top,r,b), CREAM, INK)
    p.rect((x+1,b-7,r-1,b-1), RED)
    p.line([(x+1,b-7),(r-1,b-7)], CORAL)
    for i in range(x+4,r-2,10):
        p.line([(i,b-5),(i,b-4)], '#c47e65')
    p.rect((x+1,top+4,r-1,top+5), SAND)
    p.rect((x-1,y-h,r+1,top+3), ROOF, INK)
    p.rect((x,y-h+1,r,top-1), COPING)
    p.rect((x+3,y-h+3,r-3,top-3), ROOF, '#a59a85')
    p.line([(x+1,y-h+1),(r,y-h+1)], LIGHT)
    p.rect((x,top,r,top+2), RED if garage else SAND)
    if garage:
        p.rect((x,top+12,r,top+14), RED)
        p.line([(x,top+14),(r,top+14)], OXBLOOD)


def condenser(p, view):
    x,y,r,b=footprint(view,(21,-30,41,-14))
    y-=88
    b-=88
    p.rect((x+3,y+7,r+3,b+7),'#a89e8c')
    p.rect((x,y,r,b+5),SAND,INK)
    p.rect((x,y,r,b),COPING,REVEAL)
    p.line([(x+1,y+1),(r-1,y+1)],LIGHT)
    for i in (2,4):
        p.line([(x+3,b+i),(r-3,b+i)],INK)


def fascia(p):
    # Raised central nameplate for the bay. The flame and 7 are hand-pixelled.
    p.rect((17,-67,53,-50),CREAM,REVEAL)
    p.rect((17,-67,53,-65),CORAL,OXBLOOD)
    p.poly([(21,-61),(25,-62),(29,-61),(31,-62),(31,-56),(26,-51),(21,-55)], OXBLOOD)
    p.poly([(23,-59),(25,-57),(27,-61),(28,-57),(29,-56),(27,-54),(24,-54)], GOLD)
    for j,row in enumerate(('11111','00011','00110','00100','01100','01100','01100')):
        for i,v in enumerate(row):
            if v=='1': p.rect((39+i,-61+j,39+i,-61+j),OXBLOOD)


def medical_entry(p,b):
    x=-71
    window(p,x-25,b-40,10,18,1)
    window(p,x+16,b-40,10,18,1)
    p.rect((x-12,b-42,x+12,b),LIGHT,REVEAL)
    p.rect((x-10,b-40,x+10,b-1),TEAL,INK)
    for dx in (-9,1):
        p.rect((x+dx,b-38,x+dx+8,b-12),GLASS)
        p.line([(x+dx+1,b-18),(x+dx+6,b-23)],GLINT)
    p.line([(x,b-39),(x,b-2)],INK)
    for dx in (-2,2): p.line([(x+dx,b-13),(x+dx,b-9)],LIGHT)
    p.rect((x-17,b-45,x+17,b-41),TEAL,INK)
    p.rect((x-16,b-47,x+16,b-44),'#88a79b',INK)
    p.rect((x-7,b-62,x+7,b-49),CREAM,REVEAL)
    for j,row in enumerate(('00011000','11011011','01111110','00111100','01111110','11011011','00011000')):
        for i,v in enumerate(row):
            if v=='1': p.rect((x-4+i,b-59+j,x-4+i,b-59+j),BLUE)
    p.line([(x,b-58),(x,b-54)],LIGHT)


def interior(p, x, r, b):
    t=b-65
    p.rect((x,t,r,b),'#484b49',INK)
    p.rect((x+2,t+2,r-2,t+23),'#65665c')
    p.poly([(x+2,t+24),(r-2,t+24),(r,b-1),(x,b-1)],'#908b77')
    p.line([(x+3,t+24),(r-3,t+24)],'#504f46')
    for i in (x+10,r-10):
        p.line([(i,t+26),(i+(-3 if i<x+20 else 3),b-1)],'#a9a18b')
    p.rect((x+5,t+8,x+20,t+23),'#697770',INK)
    p.line([(x+7,t+10),(x+18,t+10)],GLINT)
    p.line([(x+13,t+11),(x+13,t+22)],INK)
    # Rear equipment shelf and hose rolls.
    p.rect((r-23,t+13,r-4,t+23),'#6b594b',INK)
    for i in (r-19,r-12):
        p.rect((i,t+15,i+4,t+19),GOLD,REVEAL)
    p.line([(r-23,t+20),(r-4,t+20)],SAND)


BAYS=[(-32,41),(48,121)]
OFFICE=(-103,-48,-36,35)
HALL=(-36,-99,128,35)


def render(view):
    pavement,shell,inside=Layer(),Layer(),Layer()
    x,y,r,b=footprint(view,(-106,-103,132,78))
    pavement.rect((x,y,r,b),'#c6bcaa','#8e8372')
    for a in (-36,44,125):
        pavement.line([project(view,a,36),project(view,a,66)],'#a79e8d')
    pavement.line([project(view,-104,65),project(view,104,65)],'#e0d3bb')
    # Bay guides and drain at the end of the concrete apron rotate with the site.
    for a in (-32,41,48,121):
        pavement.line([project(view,a,40), project(view,a,58)],'#e5cf9b')
    for a in (4,84):
        g=footprint(view,(a-9,59,a+9,63))
        pavement.rect(g,'#76786d',INK)
        for k in range(a-6,a+8,3):
            pavement.line([project(view,k,60),project(view,k,62)],'#adab98')
    block(shell,footprint(view,OFFICE),61,False)
    block(shell,footprint(view,HALL),83,True)
    condenser(shell,view)
    x,y,r,b=footprint(view,HALL)
    if view=='Front':
        medical_entry(shell,b)
        fascia(shell)
        for a,c in BAYS:
            shell.rect((a-2,b-66,c+2,b),SAND,REVEAL)
            shell.rect((a,b-65,c,b),(0,0,0,0))
            interior(inside,a,c,b)
        for a in (-35,44,125):
            shell.rect((a-1,b-29,a+1,b-23),GOLD,OXBLOOD)
    elif view=='Back':
        for a in (-94,-27): window(shell,a,b-40,51,11,3)
        x,y,r,b=footprint(view,OFFICE)
        shell.rect((63,b-39,80,b),TEAL,INK)
        window(shell,67,b-35,9,9,1)
        shell.line([(76,b-13),(79,b-13)],LIGHT)
        for a in (45,86):
            shell.rect((a,b-25,a+9,b-14),SAND,REVEAL)
            for j in (2,5,8): shell.line([(a+2,b-25+j),(a+7,b-25+j)],INK)
        shell.rect((68,b-46,76,b-43),LIGHT,REVEAL)
    else:
        window(shell,x+8,b-40,r-x-16,12,4)
    return pavement,inside,shell


def make_shutter():
    p=Layer()
    p.rect((0,0,73,65),RED,OXBLOOD)
    for row in (2,13,32,44,55):
        p.line([(1,row),(72,row)],'#cb7a64')
        p.line([(1,row+1),(72,row+1)],'#955446')
    for x in (5,23,41,59):
        p.rect((x,13,x+11,21),TEAL,OXBLOOD)
        p.line([(x+3,19),(x+7,15)],'#97a59a')
    p.rect((1,63,72,64),'#785e50')
    p.image.crop((OX,OY,OX+74,OY+66)).save(ROOT/'shutter.png')


def scene(view):
    pavement,inside,shell=render(view)
    layers=[('Apron',pavement,-2,0)]
    if view=='Front': layers.append(('BayInterior',inside,0,-60))
    layers.append(('Station',shell,0,footprint(view,HALL)[3]))
    resources=[f'[ext_resource type="Texture2D" path="{RES}/{view.lower()}.png" id="art"]',
               '[ext_resource type="Script" path="res://buildings/auto_repair/roller_door.gd" id="roller"]']
    if view=='Front': resources.append(f'[ext_resource type="Texture2D" path="{RES}/shutter.png" id="slats"]')
    nodes=[f'[node name="FireRescue{view}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2']
    crops=[]
    row=0
    for name,layer,z,sort in layers:
        box=layer.image.getbbox()
        crop=layer.image.crop(box)
        crops.append((row,crop))
        nodes.append(f'[node name="{name}" type="Sprite2D" parent="."]\nposition = Vector2(0, {sort})\nz_index = {z}\ntexture = ExtResource("art")\ncentered = false\noffset = Vector2({box[0]-OX}, {box[1]-OY-sort})\nregion_enabled = true\nregion_rect = Rect2(0, {row}, {crop.width}, {crop.height})')
        row+=crop.height+2
    atlas=Image.new('RGBA',(max(c.width for _,c in crops),row-2))
    for row,c in crops: atlas.paste(c,(0,row))
    atlas.save(ROOT/f'{view.lower()}.png')
    nodes.append('[node name="Walls" type="StaticBody2D" parent="."]')
    for name,box in [('Office',OFFICE),('Rear',(-36,-99,128,-93)),('West',(-36,-93,-32,35)),('Pier',(41,-93,48,35)),('East',(121,-93,128,35))]:
        x,y,r,b=footprint(view,box)
        nodes.append(f'[node name="{name}" type="CollisionPolygon2D" parent="Walls"]\npolygon = PackedVector2Array({x},{y}, {r},{y}, {r},{b}, {x},{b})')
    for idx,(a,c) in enumerate(BAYS,1):
        x,y=project(view,(a+c)//2,35)
        name=f'BayDoor{idx}'
        l,t,r,b=footprint(view,(a,-92,c,115))
        nodes.append(f'[node name="{name}" type="StaticBody2D" parent="."]\nposition = Vector2({x},{y})\nscript = ExtResource("roller")\napproach = Rect2({l-x},{t-y},{r-l+1},{b-t+1})')
        for part,depth in [('Barrier',3),('Clearance',10)]:
            l,t,r,b=footprint(view,(a,35-depth,c,35+depth))
            if idx==1:
                resources.append(f'[sub_resource type="RectangleShape2D" id="{part}"]\nsize = Vector2({r-l+1},{b-t+1})')
            if part=='Clearance':
                nodes.append(f'[node name="Threshold" type="Area2D" parent="{name}"]\ncollision_layer = 0\ncollision_mask = 3\nmonitorable = false')
            parent=name if part=='Barrier' else name+'/Threshold'
            nodes.append(f'[node name="{part}" type="CollisionShape2D" parent="{parent}"]\nposition = Vector2({(l+r)/2-x},{(b+t)/2-y})\nshape = SubResource("{part}")')
        if view=='Front':
            nodes.append(f'[node name="Slats" type="Sprite2D" parent="{name}"]\ntexture = ExtResource("slats")\ncentered = false\noffset = Vector2({a-x},-65)\nregion_enabled = true\nregion_rect = Rect2(0,0,74,66)')
    (ROOT/f'FireRescue{view}.tscn').write_text('\n\n'.join(['[gd_scene format=3]',*resources,*nodes])+'\n')


if __name__=='__main__':
    make_shutter()
    for direction in ('Front','Back','Side'): scene(direction)
