"""Native pixel artwork and Godot scenes for the roadside diner. Requires Pillow."""
from math import cos, sin, pi
from pathlib import Path
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette
from mounted_sign import paint_sign


OUT = Path(__file__).resolve().parent
SIZE = (360, 320)
ORIGIN = (177, 189)
INK = '#685e56'
CREAM = '#edd9b9'
IVORY = '#fff0d1'
SILL = '#b4a38b'
STEEL = '#bcbab1'
PEWTER = '#999a92'
RED = '#bf6957'
PEACH = '#dc9176'
TURQUOISE = '#698e87'
DARK = '#47645e'


def outline(inset=0):
    """Straight kitchen end and a semicircular dining room in plan coordinates."""
    r = 48-inset
    points = [(-137+inset,-r)]
    for i in range(25):
        theta = -pi/2 + pi*i/24
        points.append((87+round(r*cos(theta)),round(r*sin(theta))))
    return points+[(-137+inset,r)]


class View:
    def __init__(self, name):
        self.name = name

    def project(self,x,y,z=0):
        if self.name == 'Back':
            x,y = -x,-y
        elif self.name == 'Side':
            x,y = -y,x
        return ORIGIN[0]+x, ORIGIN[1]+round(.6*y)-round(.8*z)

    def ring(self,inset,z):
        return [self.project(x,y,z) for x,y in outline(inset)]

    def path(self,d,points,color,width=1):
        d.line([self.project(*p) for p in points],fill=color,width=width)

    def deck(self,d,plan,z,fill,edge=None):
        x,y,r,b=plan
        d.polygon([self.project(a,k,z) for a,k in [(x,y),(r,y),(r,b),(x,b)]],
                  fill=fill,outline=edge)


def near_edge(points):
    """Nearest ground pixel in each screen column, used for cladding and sorting."""
    mask=Image.new('1',SIZE)
    ImageDraw.Draw(mask).polygon(points,fill=1)
    l,t,r,b=mask.getbbox()
    return {x:max(y for y in range(t,b) if mask.getpixel((x,y))) for x in range(l,r)}


def panel(d,box,fill,edge=INK,r=0):
    d.rounded_rectangle(box,r,fill=fill,outline=edge)


def booth(d,left,right,b):
    """Two padded seats with a pedestal table behind a pane of glass."""
    mid=(left+right)//2
    for end,direction in ((left,1),(right,-1)):
        def p(n,y):
            return end+direction*n,b+y
        d.polygon([p(0,0),p(0,-12),p(2,-15),p(6,-15),p(8,-12),p(8,-6),
                   p(12,-6),p(13,-4),p(13,0)],fill='#a36557',outline='#785c50')
        d.line([p(2,-12),p(3,-14),p(6,-14)],fill=PEACH)
        d.line([p(8,-5),p(11,-5)],fill='#d58b73')
    d.rectangle((mid-1,b-8,mid+1,b),fill='#b6a68b')
    panel(d,(mid-8,b-11,mid+8,b-8),'#e4cda6',None,2)
    d.line((mid-6,b-11,mid+6,b-11),fill=IVORY)
    d.rectangle((mid+2,b-14,mid+4,b-12),fill='#f2dfbd')
    d.point((mid+5,b-13),fill='#d9c4a1')


def elevation(view,width):
    # Draw continuous trim and window bands flat; wrap each column around the nose below.
    b=64
    im=Image.new('RGBA',(width,b+1),CREAM)
    d=ImageDraw.Draw(im)
    for y,color,h in [(0,INK,1),(1,'#d2bba1',4),(5,IVORY,2),(42,IVORY,2),
                      (44,RED,3),(47,IVORY,2),(49,RED,2),(51,STEEL,13),
                      (53,'#e7decb',1),(56,PEWTER,2),(58,'#f2e5d0',1),
                      (62,'#92918a',2),(64,INK,1)]:
        d.rectangle((0,y,width-1,y+h-1),fill=color)
    if view=='Front':
        start=88
        end=width-2
        mullions=[start,start+46,start+91,start+137,start+158,end]
        seats=[(start+4,start+42),(start+49,start+87),(start+95,start+132)]
    elif view=='Side':
        start,end=1,width-2
        mullions=[start,13,25,width-26,width-14,end]
        seats=[(29,width-30)]
    else:
        start,end=1,51
        mullions=[start,13,32,end]
        seats=[]
    panel(d,(start,8,end,41),TURQUOISE,DARK)
    d.rectangle((start+1,9,end-1,12),fill='#5b7971')
    d.rectangle((start+1,36,end-1,40),fill='#79998c')
    for a,c in seats:
        booth(d,a,c,39)
    for a,c in zip(mullions,mullions[1:]):
        if c-a>10:
            d.line((a+4,24,a+11,16),fill='#acc6b5',width=2)
        if c-a>36:
            d.line((a+11,23,a+17,17),fill='#92b2a3')
    for a in mullions:
        d.line((a,8,a,41),fill=DARK,width=2)
        d.line((a+1,9,a+1,40),fill='#93b1a0')
    d.line((start,41,end,41),fill='#9cb5a3')
    if view=='Front':
        a=49
        panel(d,(a-2,9,a+27,63),IVORY,'#b49a84')
        panel(d,(a,11,a+25,61),DARK)
        panel(d,(a+2,13,a+23,59),'#4f6056',DARK)
        panel(d,(a+3,35,a+22,39),'#a28e72',INK)
        d.rectangle((a+6,32,a+9,34),fill='#f3dfb8')
        d.line((a+1,61,a+24,61),fill=IVORY)
    elif view=='Back':
        for a in (78,111):
            panel(d,(a,12,a+16,34),CREAM,'#a99785',1)
            for y in (16,20,24,28):
                d.rectangle((a+3,y,a+13,y+1),fill='#979b92')
                d.line((a+3,y+2,a+13,y+2),fill='#dad5c2')
        a=151
        panel(d,(a,15,a+27,63),'#a8aba1',INK)
        panel(d,(a+2,17,a+25,61),'#526254',DARK)
        d.line((a+4,41,a+23,41),fill='#aa906f',width=2)
        d.line((a+1,62,a+25,62),fill=IVORY)
        panel(d,(a+6,7,a+21,11),IVORY,INK,2)
        panel(d,(214,22,241,38),STEEL,INK,2)
        for y in (26,29,32):
            d.line((219,y,236,y),fill='#828880')
        d.line((235,22,235,3,240,0),fill=INK,width=6)
        d.line((234,21,234,4,238,1),fill='#ddd7c6',width=3)
    for a in (0,width-1):
        d.line((a,0,a,b),fill=INK)
    return im


def facade(v,canvas,depths):
    xs=list(depths)
    sheet=elevation(v.name,len(xs))
    for i,x in enumerate(xs):
        column=sheet.crop((i,0,i+1,sheet.height))
        canvas.paste(column,(x,depths[x]-sheet.height+1))


def roof(v,d):
    # Four successively smaller rings give the aluminum roof its rolled edge.
    for inset,z,color in [(-4,79,INK),(-4,81,PEWTER),(-3,84,'#e7e1d3'),
                          (-1,86,'#adafa6'),(2,89,'#c6c6bb'),(7,92,'#d4d1c4'),
                          (15,94,'#d9d5c8')]:
        d.polygon(v.ring(inset,z),fill=color)
    arch=[(-45,85),(-40,90),(-31,93),(0,94),(31,93),(40,90),(45,85)]
    for a in (-116,-46,23,83):
        v.path(d,[(a,y,z) for y,z in arch],'#b7b8ad')
    # The kitchen ventilator has one cap, a dark louver and a short cast shadow.
    x,y=v.project(-116,-17,94)
    panel(d,(x-8,y-2,x+14,y+4),'#b3aea0',None,2)
    panel(d,(x-11,y-12,x+11,y+1),'#b5b4a9',INK,2)
    for yy in (y-5,y-2):
        d.line((x-8,yy,x+7,yy),fill='#7e827a')
    panel(d,(x-13,y-15,x+13,y-7),'#dad7c9',INK,2)
    d.line((x-10,y-14,x+10,y-14),fill='#f4ead7')


FONT={
    'G':['0111','1000','1011','1001','0111'],
    '&':['0110','1010','0100','1011','0111'],
    'Y':['1001','1001','0110','0010','0010'],
    'D':['1110','1001','1001','1001','1110'],
    'I':['111','010','010','010','111'],
    'N':['1001','1101','1111','1011','1001'],
    'E':['1111','1000','1110','1000','1111'],
    'R':['1110','1001','1110','1010','1001'],
}


def sign(v,image):
    front = View('Front')
    mount = (-70, 32)
    paint_sign(image, v.project(*mount), front.project(*mount), lambda d: draw_face(front,d))


def draw_face(v,d):
    for a in (-95,-45):
        v.path(d,[(a,32,86),(a,32,102)],INK,3)
        v.path(d,[(a-1,32,86),(a-1,32,99)],'#d9cbb4')
    pts=[v.project(x,y,z) for x in (-128,-12) for y in (30,35) for z in (96,132)]
    xs,ys=zip(*pts)
    a,t,r,b=min(xs),min(ys),max(xs),max(ys)
    panel(d,(a+1,t+1,r+1,b+1),'#987966',INK,3)
    panel(d,(a,t,r,b),IVORY,INK,4)
    panel(d,(a+2,t+2,r-2,b-2),RED,None,3)
    # Irregular white and off-center yolk remain legible at native scale.
    cx,cy=a+14,(t+b)//2
    d.ellipse((cx-8,cy-4,cx+6,cy+5),fill='#945f50')
    d.ellipse((cx-8,cy-5,cx+5,cy+4),fill=IVORY)
    d.ellipse((cx-3,cy-6,cx+7,cy+2),fill=IVORY)
    d.ellipse((cx-3,cy-3,cx+3,cy+3),fill='#eab457')
    d.point((cx-1,cy-2),fill='#fff1b4')
    cursor=a+28
    for letter in 'EGG&RYE':

        glyph=FONT[letter]
        for j,bits in enumerate(glyph):
            for i,bit in enumerate(bits):
                if bit=='1':
                    x=cursor+i*2
                    y=cy-10+j*2
                    d.rectangle((x,y,x+1,y+1),fill=IVORY)
        cursor+=len(glyph[0])*2+3
    cursor=a+45
    for letter in 'DINER':
        for j,bits in enumerate(FONT[letter]):
            for i,bit in enumerate(bits):
                if bit=='1':
                    d.point((cursor+i,cy+4+j),fill='#ffe4b8')
        cursor+=len(FONT[letter][0])+2
    for lo,hi in ((a+28,a+40),(a+76,r-8)):
        d.line((lo,cy+6,hi,cy+6),fill='#eab457')
    for x in (a+4,r-4):
        d.point((x,t+5),fill='#efba99')


def steps(v,d):
    for depth,height in ((68,2),(61,5),(55,8)):
        plan=(-93,47,-56,depth)
        v.deck(d,plan,height,'#c7b8a0',INK)
        v.deck(d,(plan[0]+1,48,plan[2]-1,depth-1),height+1,'#e6d4b6')
    # Rear receiving step is low enough to keep the service door visible.
    v.deck(d,(-72,-60,-20,-47),3,'#c3b8a4',INK)
    v.deck(d,(-71,-59,-21,-48),5,'#dfd2b8')


def awning(v,d):
    for i in range(6):
        x=-96+i*7
        col=PEACH if i%2==0 else IVORY
        points=[(x,47,77),(x+7,47,77),(x+7,63,67),(x,63,67)]
        d.polygon([v.project(*p) for p in points],fill=col)
        d.polygon([v.project(x,63,67),v.project(x+7,63,67),
                   v.project(x+7,63,62),v.project(x,63,62)],fill=RED if i%2==0 else '#ddc6a7')
    v.path(d,[(-96,63,62),(-54,63,62)],'#a57f68')


def structure(v,depths):
    im=Image.new('RGBA',SIZE)
    d=ImageDraw.Draw(im)
    steps(v,d)
    if v.name=='Back':
        awning(v,d)
    facade(v,im,depths)
    roof(v,d)
    if v.name!='Back':
        awning(v,d)
    sign(v,im)
    return im


def ground(v):
    floor=Image.new('RGBA',SIZE)
    d=ImageDraw.Draw(floor)
    apron=(-145,47,139,141)
    v.deck(d,apron,0,'#b6b4a9','#a09f94')
    v.deck(d,(-144,48,138,140),0,'#c6c3b5')
    # Two bays by the window; leave a clear path to the door on the west end.
    for a in (0,57,114):
        v.path(d,[(a,67,0),(a,138,0)],'#eee4c9',2)
    for a in (28,85):
        v.deck(d,(a-13,62,a+13,67),0,'#a79e8b')
        v.deck(d,(a-13,62,a+13,67),2,'#e5d4b5',SILL)
    v.deck(d,(-110,48,-42,138),0,'#d7c9b0')
    for y in (77,109):
        v.path(d,[(-109,y,0),(-43,y,0)],'#c7baa2')
    if v.name=='Back':
        for plan in ((-162,-69,-136,60),(-161,-75,-16,-47)):
            v.deck(d,plan,0,'#cdbfa6','#ad9e87')
        for x in range(-150,-18,23):
            v.path(d,[(x,-74,0),(x,-49,0)],'#b9aa92')
    return floor


def shadow(v):
    im=Image.new('RGBA',SIZE)
    d=ImageDraw.Draw(im)
    # Union of offset footprints makes one connected shadow around the round end.
    for i in range(15):
        d.polygon([(x+i,y+round(i*.7)) for x,y in v.ring(0,0)],fill=(72,62,64,46))
    return im


def build(name):
    v=View(name)
    foot=v.ring(0,0)
    depths=near_edge(foot)
    body=structure(v,depths)
    ink_silhouette(body, INK, {DARK: (TURQUOISE,), "#894f46": (PEACH, RED)})
    # Short vertical strips share the real ground depth around the curved glass.
    # This lets actors walk right up to the nose without disappearing behind it.
    x,t,r,b=body.getbbox()
    slices=[]
    first=x
    min_x,max_x=min(depths),max(depths)
    def baseline(col):
        return depths[min(max(col,min_x),max_x)]
    depth=baseline(x)
    for col in range(x+1,r+1):
        if col==r or abs(baseline(col)-depth)>2:
            slices.append((first,col,depth))
            first,depth=col,baseline(col)

    path=f'res://buildings/diner/{name.lower()}.png'
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="{path}" id="atlas"]','',
           f'[node name="Diner{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    if name in ('Front','Back'):
        resource=f'res://buildings/diner/entrance/{name}Door.tscn'
        nodes[4:4]=[f'[ext_resource type="PackedScene" path="{resource}" id="door"]','']
        door_x=-76 if name=='Front' else 29
        nodes.extend(['[node name="Entrance" parent="." instance=ExtResource("door")]',
                      f'position = Vector2({door_x},30)',''])
    tiles=[]
    row=0

    def sprite(label, bounds, z, depth, region_x, region_y):
        l,top,right,bottom=bounds
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',
                      f'position = Vector2(0,{depth-ORIGIN[1]})',f'z_index = {z}','centered = false',
                      f'offset = Vector2({l-ORIGIN[0]},{top-depth})','texture = ExtResource("atlas")',
                      'region_enabled = true',
                      f'region_rect = Rect2({region_x},{region_y},{right-l},{bottom-top})',''])

    for label,image,z in [('Forecourt',ground(v),-2),('Shadow',shadow(v),-1)]:
        bounds=image.getbbox()
        sprite(label,bounds,z,ORIGIN[1],0,row)
        tile=image.crop(bounds)
        tiles.append((tile,row))
        row+=tile.height+2

    assert 0<x<r<SIZE[0] and 0<t<b<SIZE[1]
    tiles.append((body.crop((x,t,r,b)),row))
    for i,(start,end,depth) in enumerate(slices):
        l,top,right,bottom=body.crop((start,t,end,b)).getbbox()
        bounds=(start+l,t+top,start+right,t+bottom)
        sprite(f'Facade{i+1}',bounds,0,depth,start-x+l,row+top)

    atlas=Image.new('RGBA',(max(tile.width for tile,_ in tiles),row+b-t))
    for tile,y in tiles:
        atlas.paste(tile,(0,y))
    atlas.save(OUT/f'{name.lower()}.png')
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]','',
                  '[node name="Footprint" type="CollisionPolygon2D" parent="Walls"]',
                  'polygon = PackedVector2Array('+', '.join(f'{a-ORIGIN[0]}, {c-ORIGIN[1]}' for a,c in foot)+')',''])
    (OUT/f'Diner{name}.tscn').write_text('\n'.join(nodes))


def diner_door(side):
    height = 48 if side=='Front' else 43
    width = 22 if side=='Front' else 23
    sheet=Image.new('RGBA',(30*7,65))
    for frame in range(7):
        leaf=Image.new('RGBA',(30,65))
        pen=ImageDraw.Draw(leaf)
        angle=pi*frame/14
        def pt(x,y):
            return 3+round(x*cos(angle)),12+y-round(x*.43*sin(angle))
        def panel(l,t,r,b,tone,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],tone,edge)
        panel(0,0,width,height,'#9caaa1',INK)
        panel(2,2,width-2,height-4,'#77978b' if side=='Front' else '#b8b6a5',DARK)
        bottom=height-13 if side=='Front' else 20
        panel(3,3,width-3,bottom,TURQUOISE,DARK)
        pen.line([pt(5,16),pt(12,6)],'#bcd0bb',2)
        panel(3,height-10,width-3,height-5,'#a4aea3','#7f8980')
        pen.line([pt(width-4,26),pt(width-4,33)],INK,3)
        pen.line([pt(width-4,26),pt(width-4,32)],IVORY)
        sheet.paste(leaf,(frame*30,0))
    sheet.save(OUT/'entrance'/f'{side.lower()}_leaf.png')


if __name__=='__main__':
    for face in ('Front','Back'):
        diner_door(face)
    for direction in ('Front','Back','Side'):
        build(direction)
