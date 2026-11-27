"""Native pixel art for a harbor ice plant, delivery chute and elevated loading dock."""
from pathlib import Path
import sys
from math import cos, sin, pi

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (330,260), (160,145)
INK, DARK = '#52615c', '#3e5556'
PANEL, SEAM, CHALK = '#e4dcc5', '#c3beaa', '#f1e7cd'
TEAL, AQUA, PALE = '#698d88', '#91aca0', '#bad0bf'
METAL, STEEL, SHADOW = '#bec4b7', '#93a399', '#6f827b'
ICE, BLUE = '#e5eee5', '#abcbd1'
HOUSE = (-81,-81,81,45)
FANS = (-41,-5,31)
FRAMES = 8


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class IcePlant:
    def __init__(self,view):
        self.view=view
        self.layers=[]
        self.footprints=[]

    def p(self,x,y,z=0):
        if self.view=='Back':
            x,y=-x,-y
        elif self.view=='Side':
            x,y=-y,x
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y-.8*z)

    def layer(self,name,rect,z=0):
        depth=max(self.p(*pt)[1] for pt in corners(rect))-ORIGIN[1]
        im=Image.new('RGBA',SIZE)
        self.layers.append((name,im,depth,z))
        self.d=ImageDraw.Draw(im)

    def poly(self,points,color,edge=None):
        self.d.polygon([self.p(*pt) for pt in points],fill=color,outline=edge)

    def line(self,points,color,width=1):
        self.d.line([self.p(*pt) for pt in points],fill=color,width=width)

    def box(self,rect,lo,hi,top,wall):
        pts=corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*b)[0]:
                self.poly([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],wall,INK)
        self.poly([(*pt,hi) for pt in pts],top,INK)

    def slab(self,rect,z,color,edge=None):
        self.poly([(*pt,z) for pt in corners(rect)],color,edge)

    def solid(self,name,rect):
        self.footprints.append((name,corners(rect)))

    def face(self,pt,u,z,r,h,fill,edge=None):
        self.poly([pt(u,z),pt(r,z),pt(r,h),pt(u,h)],fill,edge)

    def tube(self,points,width=4):
        self.line(points,INK,width)
        self.line(points,'#c7c7ae',max(1,width-2))

    def louvers(self,at,x,z,w,h):
        self.face(at,x,z,x+w,z+h,STEEL,INK)
        self.face(at,x+2,z+2,x+w-2,z+h-2,DARK)
        for k in range(z+3,z+h-2,4):
            self.line([at(x+3,k),at(x+w-3,k)],'#a0b0a3',2)

    def door_and_lamp(self,at):
        self.face(at,28,1,57,48,'#c2bda7',INK)
        self.face(at,31,2,54,45,TEAL,DARK)
        self.face(at,35,24,51,39,'#506e70',PALE)
        self.line([at(37,26),at(43,35)],'#91aead',2)
        self.line([at(33,19),at(38,19)],CHALK,2)
        for z in (7,10,13):
            self.line([at(38,z),at(50,z)],'#516d66')
        self.face(at,41,50,44,55,STEEL,DARK)
        self.poly([at(35,50),at(39,55),at(44,55),at(49,50)],TEAL,INK)
        self.line([at(38,48),at(46,48)],'#ebca91',2)

    def maintenance(self,at):
        points=[at(64,61),at(64,53),at(60,49),at(53,49),at(50,45),at(50,4)]
        self.tube(points,5)
        for z in (13,40):
            self.line([at(47,z),at(53,z)],SHADOW,2)
        self.face(at,27,14,43,37,'#acb7a6',INK)
        self.face(at,29,33,41,35,PALE)
        self.line([at(30,20),at(30,24)],DARK,2)
        for x in (31,39):
            self.tube([at(x,14),at(x,6)],3)
        self.louvers(at,-54,18,49,27)

    def loading_door(self,at):
        self.face(at,-33,15,20,51,SHADOW,INK)
        self.face(at,-30,17,18,49,'#d5d8c9',INK)
        for z in (21,29,37,45):
            self.line([at(-28,z),at(16,z)],'#b0bab0')
            self.line([at(-28,z+1),at(16,z+1)],'#e4e5d4')
        self.face(at,-27,29,-23,39,STEEL,INK)
        self.line([at(-25,31),at(-25,37)],DARK)
        self.face(at,-41,49,33,53,'#a3aba0',INK)
        for y in (-24,11):
            self.face(at,y,47,y+4,55,STEEL,INK)
            self.d.point(self.p(*at(y+2,52)),fill=CHALK)

    def shell(self):
        self.layer('Plant',HOUSE)
        self.box(HOUSE,0,78,'#c7c6b6',PANEL)
        at={'Front':lambda u,z:(u,45,z),'Back':lambda u,z:(u,-81,z),'Side':lambda u,z:(81,u,z)}[self.view]
        l,r=(-81,45) if self.view=='Side' else (-81,81)
        for u in range(l+5,r,13):
            self.line([at(u,8),at(u,75)],SEAM)
            self.line([at(u+1,9),at(u+1,73)],CHALK)
        self.face(at,l,0,r,8,TEAL,INK)
        self.line([at(l+1,9),at(r-1,9)],PALE)
        {'Front':self.door_and_lamp,'Back':self.maintenance,'Side':self.loading_door}[self.view](at)
        self.box((-84,-84,84,48),74,81,'#b7c1b5',TEAL)
        self.slab((-81,-81,81,45),81,'#b9beb0','#97a69a')
        for x in (-54,-14,23,63):
            self.line([(x,-80,81),(x,43,81)],'#acb4a7')
        self.solid('ExteriorWalls',HOUSE)

    def machinery(self):
        self.slab((-58,-31,57,12),81,'#99a396')
        for x in (-56,44):
            self.box((x,-32,x+5,4),81,87,METAL,SHADOW)
        for x,y in [(-73,-11),(-68,-20)]:
            self.box((x-3,y+16,x+3,y+23),81,83,STEEL,SHADOW)
            self.tube([(x,y+19,83),(x,y+19,89),(x,y+15,92),(x,y+2,92),(x+3,y,92),(-58,y,92)],4)
        self.box((-61,-34,52,6),86,101,'#bdc7b8',TEAL)
        self.box((-61,-34,52,6),99,102,'#c4ccbc','#96aa9b')
        at={'Front':lambda u,z:(u,6,z),'Back':lambda u,z:(u,-34,z),'Side':lambda u,z:(52,u,z)}[self.view]
        left,right=(-33,5) if self.view=='Side' else (-60,51)
        for u in range(left+4,right-5,12):
            for z in (90,93):
                self.line([at(u,z),at(min(u+8,right-1),z)],'#536f69')
        for x in (-58,49):
            for y in (-31,3):self.d.point(self.p(x,y,102),fill=SHADOW)

    def fan_frame(self,index):
        im=Image.new('RGBA',SIZE)
        self.d=ImageDraw.Draw(im)
        for n,x in enumerate(FANS):
            y=-14
            cx,cy=self.p(x,y,102)
            oval=(cx-15,cy-9,cx+15,cy+9)
            self.d.ellipse(oval,fill=DARK,outline=INK)
            self.d.arc((cx-14,cy-8,cx+14,cy+8),170,332,fill='#a9baaa')
            phase=2*pi*(index/(3*FRAMES)+n/9)
            for blade in range(3):
                angle=phase+blade*2*pi/3
                pts=[(x+r*cos(angle+t),y+r*sin(angle+t),102) for r,t in
                     ((3,-.18),(9,-.38),(13,-.26),(13,.09),(10,.42),(5,.5))]
                self.poly(pts,'#a9bbb0')
            for angle in (pi/4,3*pi/4):
                dx,dy=13*cos(angle),13*sin(angle)
                self.line([(x-dx,y-dy,102),(x+dx,y+dy,102)],'#768b82')
            self.d.ellipse((cx-3,cy-2,cx+3,cy+2),fill='#c4caba',outline='#758980')
        return im

    def dispenser(self):
        housing=(-61,45,7,56)
        self.layer('IceMachine',housing)
        self.box(housing,0,48,AQUA,TEAL)
        self.box((-63,44,9,58),33,54,'#9eb4a8','#6f9390')
        at=lambda u,z:(u,58,z)
        if self.view=='Front':
            x,y=self.p(-44,58,50)
            letters=['111 1111 1111','010 1000 1000','010 1000 1110','010 1000 1000','111 1111 1111']
            for row,pattern in enumerate(letters):
                for col,c in enumerate(pattern):
                    if c=='1':self.d.rectangle((x+2*col,y+2*row,x+2*col+1,y+2*row+1),fill=CHALK)
            self.louvers(lambda u,z:(u,56,z),-58,9,11,15)
            self.face(at,-11,8,1,24,AQUA,INK)
            for x in (-59,5):
                for z in (36,50):self.d.point(self.p(x,58,z),fill=PALE)
        self.solid('Dispenser',housing)
        self.layer('DeliveryChute',(-46,54,-14,78))
        for x in (-46,-14):
            self.poly([(x,56,33),(x,78,21),(x,78,16),(x,56,27)],STEEL,INK)
        self.poly([(-46,56,33),(-14,56,33),(-14,78,21),(-46,78,21)],METAL,INK)
        for x,y,w in [(-42,60,8),(-30,72,9),(-39,75,4)]:
            h=33-(y-56)*12/22
            self.line([(x,y,h),(x+w,y,h)],'#dce0d4')
        for x in (-45,-15):
            self.line([(x,56,35),(x,78,23)],'#dbe0d1',2)
        self.solid('Chute',(-46,55,-14,78))
        rect=(-50,75,-10,96)
        self.layer('IceTote',rect)
        self.box((-47,77,-13,94),0,4,STEEL,SHADOW)
        self.box(rect,4,16,PALE,'#8ba9a4')
        self.slab((-48,77,-12,94),16,'#7e9e9a',INK)
        # Stagger the blocks across the tote. Each cube has its own top and shadow face.
        chunks=[(-45,78,8,21),(-35,79,10,23),(-24,78,8,20),(-44,86,9,19),
                (-32,87,8,21),(-21,85,7,19),(-35,81,7,26)]
        for x,y,size,h in sorted(chunks,key=lambda c:self.p(c[0],c[1],c[3])[1]):
            # Light edges of the chipped ice stay cooler and softer than the metal bin.
            rim=[(x+2,y),(x+size,y+1),(x+size,y+size-2),(x+size-2,y+size),(x,y+size-1),(x,y+2)]
            for a,b in zip(rim,rim[1:]+rim[:1]):
                if self.p(*a)[0]>self.p(*b)[0]:
                    self.poly([(*a,15),(*b,15),(*b,h),(*a,h)],BLUE,'#8faeb0')
            self.poly([(*pt,h) for pt in rim],ICE,'#adc5bc')
            self.line([(x+1,y+1,h),(x+size-2,y+1,h)],'#f4f1de')
        at={'Front':lambda u,z:(u,96,z),'Back':lambda u,z:(u,75,z),'Side':lambda u,z:(-10,u,z)}[self.view]
        l,r=(75,96) if self.view=='Side' else (-50,-10)
        for u in range(l+4,r-1,7):self.line([at(u,6),at(u,12)],'#70918b')
        self.line([at(l,15),at(r,15)],PALE,2)
        self.solid('IceTote',rect)

    def platform(self):
        rect=(81,-39,106,27)
        self.layer('LoadingPlatform',rect)
        self.box(rect,0,16,'#c5bca6','#a09784')
        for y in (-29,11):
            self.box((104,y,108,y+7),6,14,'#84877b','#656f67')
        self.solid('LoadingPlatform',rect)
        for i in range(3):
            y0=27+i*6
            rect=(82,y0,104,y0+6)
            self.layer('Tread'+str(i),rect)
            self.box(rect,0,12-4*i,'#d4c9b0','#a99f8c')
        self.solid('StairBase',(82,27,104,45))
        for j,y in enumerate((-37,24)):
            rect=(102,y,106,y+4)
            self.layer('DockGuard'+str(j),rect)
            self.box(rect,15,32,'#e3bc78','#d4a864')
            at=(lambda u,z:(106,u,z)) if self.view=='Side' else (lambda u,z:(u,y+(4 if self.view=='Front' else 0),z))
            a=y if self.view=='Side' else 102
            for z in (18,25): self.line([at(a,z),at(a+4,z+3)],INK,2)

    def paint(self):
        self.layer('Shade',(-81,-81,108,96),-1)
        self.slab((-78,-79,87,50),0,(65,69,54,49))
        self.slab((-46,73,-6,100),0,(65,69,54,35))
        self.shell()
        self.machinery()
        self.dispenser()
        self.platform()

    def save(self):
        view=self.view.lower()
        resources=[f'[ext_resource type="Texture2D" path="res://buildings/harbor_ice_plant/{view}.png" id="art"]','']
        nodes=[f'[node name="HarborIcePlant{self.view}" type="Node2D"]','texture_filter = 1',
               'y_sort_enabled = true','z_index = 2','']
        rows=[]
        cursor=0

        def pack(im,bounds):
            nonlocal cursor
            l,t,r,b=bounds
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
            tile=im.crop(bounds)
            rows.append((tile,cursor))
            region=f'Rect2(0, {cursor}, {r-l}, {b-t})'
            cursor+=tile.height+2
            return region

        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im,INK,{DARK:(TEAL,AQUA),SHADOW:(METAL,ICE,BLUE)})
            bounds=im.getbbox()
            region=pack(im,bounds)
            nodes.extend([f'[node name="{name}" type="Sprite2D" parent="."]',
                          f'position = Vector2(0, {depth})',f'z_index = {z}','centered = false',
                          f'offset = Vector2({bounds[0]-ORIGIN[0]}, {bounds[1]-ORIGIN[1]-depth})',
                          'texture = ExtResource("art")','region_enabled = true',f'region_rect = {region}',''])
            if name=='Plant':
                frames=[]
                for i in range(FRAMES):
                    frame=self.fan_frame(i)
                    box=frame.getbbox()
                    if i==0: fan_bounds=box
                    assert box==fan_bounds
                    resources.extend([f'[sub_resource type="AtlasTexture" id="Fan{i}"]',
                                      'atlas = ExtResource("art")',f'region = {pack(frame,box)}',''])
                    frames.append('{"duration": 1.0, "texture": SubResource("Fan%d")}'%i)
                resources.extend(['[sub_resource type="SpriteFrames" id="FanCycle"]',
                                  'animations = [{"frames": ['+', '.join(frames)+'], "loop": true, "name": &"turn", "speed": 8.0}]',''])
                nodes.extend(['[node name="FanRotors" type="AnimatedSprite2D" parent="Plant"]',
                              f'position = Vector2({box[0]-ORIGIN[0]}, {box[1]-ORIGIN[1]-depth})',
                              'centered = false','sprite_frames = SubResource("FanCycle")',
                              'animation = &"turn"','autoplay = "turn"',''])
        atlas=Image.new('RGBA',(max(tile.width for tile,_ in rows),cursor-2))
        for tile,offset in rows: atlas.paste(tile,(0,offset))
        atlas.save(OUT/f'{view}.png')
        nodes.extend(['[node name="Exterior" type="StaticBody2D" parent="."]',''])
        for name,outline in self.footprints:
            coords=[self.p(*pt) for pt in outline]
            vertices=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in coords)
            nodes.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Exterior"]',
                          f'polygon = PackedVector2Array({vertices})',''])
        (OUT/f'HarborIcePlant{self.view}.tscn').write_text('\n'.join(['[gd_scene format=3]','']+resources+nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        plant=IcePlant(direction)
        plant.paint()
        plant.save()
