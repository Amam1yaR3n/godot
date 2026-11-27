"""Native pixel artwork for the walk-through MiMo courtyard apartments."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (450, 400), (215, 222)
INK, DEEP, SAGE = '#695e54', '#425a58', '#789d90'
MINT, PALE = '#9fb8a6', '#c3d0b8'
STUCCO, TRIM, CREAM = '#e5c9a2', '#c8b293', '#f6e2bd'
GLASS, GLINT = '#65847f', '#a7b9a7'
BRICK, MORTAR = '#cb9781', '#ba8a77'


def corners(rect):
    x,y,r,b = rect
    return [(x,y),(r,y),(r,b),(x,b)]


class Apartment:
    def __init__(self, direction):
        self.direction = direction
        self.layers = []
        self.footprints = []

    def pt(self,x,y,z=0):
        if self.direction == 'Back':
            x,y = -x,-y
        elif self.direction == 'Side':
            x,y = -y,x
        return ORIGIN[0]+round(x), ORIGIN[1]+round(.6*y-.8*z)

    def depth(self,rect):
        return max(self.pt(*p)[1] for p in corners(rect))-ORIGIN[1]

    def layer(self,name,rect,z=0):
        im = Image.new('RGBA',SIZE)
        self.layers.append((name,im,self.depth(rect),z))
        self.d = ImageDraw.Draw(im)

    def poly(self, points, fill, edge=None):
        self.d.polygon([self.pt(*p) for p in points],fill=fill,outline=edge)

    def line(self,points,color,width=1):
        self.d.line([self.pt(*p) for p in points],fill=color,width=width)

    def box(self,rect,lo,hi,top,wall,edge=INK):
        pts=corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.pt(*a)[0] > self.pt(*b)[0]:
                self.poly([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],wall,edge)
        self.poly([(*p,hi) for p in pts],top,edge)

    def paving(self):
        self.layer('Walks',(0,0,0,0),-2)
        self.poly([(*p,0) for p in corners((-156,-201,156,-105))],'#c7bcab','#ae9f8e')
        for x in range(-130,156,51):
            self.line([(x,-201,0),(x,-106,0)],'#baae9d')
        self.line([(-155,-152,0),(155,-152,0)],'#b8ab99')
        self.poly([(*p,0) for p in corners((-81,-106,81,112))],BRICK,'#a78070')
        for i,y in enumerate(range(-106,112,10)):
            self.line([(-80,y,0),(80,y,0)],MORTAR)
            for x in range(-80+(i%2)*12,81,24):
                self.line([(x,y+1,0),(x,min(y+9,111),0)],MORTAR)
        for y in (-106,102):
            self.box((-82,y,82,y+5),0,1,'#e0c4a5','#c8ac8e')
        self.layer('ArcadeShade',(0,0,0,0),-1)
        for rect in [(-146,-99,-54,91),(84,-99,156,91),(-78,-80,82,-49),(58,-77,80,79)]:
            self.poly([(*p,0) for p in corners(rect)],(84,74,64,42))

    def window(self,x,y,w,h,brow=True,curtain=False):
        # Anchor at sill centre; details stay aligned to the native pixel grid.
        d=self.d
        l,r,t=x-w//2,x+w//2,y-h
        d.rectangle((l-1,t-1,r+1,y+1),fill=TRIM,outline=INK)
        d.rectangle((l+1,t+1,r-1,y-1),fill=GLASS,outline=DEEP)
        if curtain:
            for a in (l+2,r-6):
                d.rectangle((a,t+2,a+4,y-2),fill='#ddd0af')
                d.line((a+2,t+2,a+2,y-2),fill='#c2b49c')
        for dx in (-w//6,w//6):
            d.line((x+dx-3,t+11,x+dx+2,t+6),fill=GLINT)
        for a in ([x-w//6,x+w//6] if w>29 else [x]):
            d.line((a,t+1,a,y-1),fill=TRIM,width=2)
        d.line((l-2,y+2,r+2,y+2),fill=TRIM)
        if brow:
            d.rectangle((l-3,t-5,r+3,t-1),fill=SAGE,outline=DEEP)
            d.line((l-1,t-4,r+1,t-4),fill=MINT)

    def door(self,x,y):
        d=self.d
        d.rectangle((x-9,y-40,x+9,y),fill=CREAM,outline=INK)
        d.rectangle((x-7,y-38,x+7,y-1),fill='#688c81',outline=DEEP)
        d.rectangle((x-5,y-35,x+5,y-16),outline='#83a294')
        d.line((x+4,y-16,x+5,y-16),fill='#f2d095',width=2)
        d.line((x-8,y,x+8,y),fill='#a38c75')

    def wing(self,west):
        x,r=(-150,-80) if west else (80,150)
        rect=(x,-104,r,84)
        name='WestWing' if west else 'EastWing'
        self.layer(name,rect)
        self.footprints.append((name,rect))
        self.box(rect,0,130,TRIM,STUCCO)
        self.box(rect,0,5,STUCCO,'#c3aa8e')
        if self.direction in ('Front','Back'):
            front=self.direction=='Front'
            wall=84 if front else -104
            cx,base=self.pt((x+r)/2,wall)
            self.window(cx,base-72,41,22,curtain=True)
            if front:
                self.window(cx,base-19,41,22,curtain=True)
            else:
                sign=1 if west else -1
                self.door(cx+sign*17,base-2)
                a=cx-sign*12
                self.d.rectangle((a-8,base-34,a+8,base-18),fill='#b6aa92',outline=INK)
                for y in range(base-32,base-18,3):
                    self.d.line((a-6,y,a+6,y),fill='#877c6d')
                for off in (-5,2):
                    self.d.line((a+off,base-15,a+off,base-5),fill='#938779')
                    self.d.rectangle((a+off-2,base-16,a+off+2,base-10),fill='#aaa99a',outline=INK)
        else:
            wall=r
            for y in (-70,-10,50):
                for z in (0,68):
                    cx,base=self.pt(wall,y,z)
                    if west:
                        self.door(cx-16,base-1)
                        self.window(cx+10,base-13,22,23,False)
                        self.d.rectangle((cx-4,base-33,cx-1,base-27),fill='#f5d498',outline=INK)
                    else:
                        self.window(cx,base-17,36,23,True,True)
            if not west:
                a,b=self.pt(wall,-98)
                self.d.line((a,b-102,a,b-5),fill='#9f9380',width=3)
                for dy in (9,64):
                    self.d.line((a-2,b-dy,a+2,b-dy),fill=INK)
        # Flat roofs have a raised coping, inset roofing membrane and two low vents.
        self.box((x-2,-106,r+2,86),127,133,CREAM,SAGE,DEEP)
        self.poly([(*p,133) for p in corners((x+2,-102,r-2,82))],'#b5ab99',INK)
        self.poly([(*p,133) for p in corners((x+5,-98,r-5,78))],'#c9bfab')
        for y in (-38,30):
            self.line([(x+6,y,133),(r-6,y,133)],'#beb4a0')
        for y in (-77,53):
            a=x+16 if west else r-16
            self.box((a-4,y-4,a+4,y+4),133,136,'#b8b09d','#ab9f8e')
            px,py=self.pt(a,y,136)
            self.d.rectangle((px-2,py-3,px+2,py),fill='#8f8c7e',outline=INK)
            self.d.line((px-3,py-3,px+3,py-3),fill='#a9a796')
        if west:
            # The service unit and capped conduit distinguish the laundry end from the street end.
            unit=(x+28,-68,x+48,-49)
            shadow=[self.pt(*p,133) for p in corners(unit)]
            self.d.polygon([(a+4,b+3) for a,b in shadow],fill='#aea491')
            self.line([(x+36,-66,134),(x+36,-82,134),(x+51,-82,134)],'#958e7c',2)
            self.box(unit,133,141,'#bdc1ad','#949f91')
            px,py=self.pt(x+37,-59,141)
            self.d.ellipse((px-5,py-3,px+5,py+3),fill='#8b998b',outline='#67776d')
            self.d.line((px-3,py,px+3,py),fill='#b1b9a5')
            self.d.point((px,py),fill=DEEP)

    def rail(self,a,b,base=68):
        spans=max(1,round((abs(a[0]-b[0])+abs(a[1]-b[1]))/8))
        for i in range(spans+1):
            x=a[0]+(b[0]-a[0])*i/spans
            y=a[1]+(b[1]-a[1])*i/spans
            self.line([(x,y,base),(x,y,base+19)],DEEP,2 if i%3==0 else 1)
        for h in (3,18):
            self.line([(*a,base+h),(*b,base+h)],DEEP,2)
        self.line([(*a,base+20),(*b,base+20)],MINT)

    def porch(self,west):
        x,r=(-80,-58) if west else (58,80)
        edge=r if west else x
        rect=(x,-86,r,72)
        self.layer(('West' if west else 'East')+'Gallery',rect)
        self.box(rect,62,68,'#dbc5aa','#bd9e82')
        self.rail((edge,-57),(edge,72))
        self.rail((x,72),(r,72))
        for i,y in enumerate((-76,-10,67)):
            leg=(edge-2,y-2,edge+2,y+2)
            name=('West' if west else 'East')+'Post'+str(i+1)
            self.layer(name,leg)
            self.box(leg,0,62,CREAM,'#cdb398')
            self.footprints.append((name,leg))

    def bridge(self):
        rect=(-58,-86,58,-57)
        self.layer('CourtyardBridge',rect)
        self.box(rect,62,68,'#d6bca0','#b89b81')
        self.rail((-58,-85),(58,-85))
        self.rail((-58,-57),(30,-57))
        self.rail((56,-57),(58,-57))

    def stair(self):
        rect=(31,-57,56,21)
        self.layer('Stairs',rect)
        self.footprints.append(('Stair',rect))
        xs=sorted((31,56),key=lambda x:self.pt(x,0)[1])
        def balustrade(x):
            for i in range(0,13,2):
                y,z=21-i*6.5,i*68/12
                self.line([(x,y,z),(x,y,z+18)],DEEP,2)
            self.line([(x,21,18),(x,-57,86)],DEEP,3)
            self.line([(x,21,20),(x,-57,88)],MINT)
        balustrade(xs[0])
        for x in (32,55):
            self.poly([(x,21,5),(x,-57,68),(x,-57,59),(x,21,0)],'#998470',INK)
        for i in sorted(range(12),key=lambda i:self.pt(44,18-i*6.5)[1]):
            y=21-i*6.5
            self.box((31,y-6.5,56,y),i*68/12,(i+1)*68/12,'#d7baa0','#aa8f7b')
        balustrade(xs[1])

    def front_walls(self):
        for name,x,r in [('West',-80,-51),('East',51,80)]:
            rect=(x,79,r,84)
            self.layer(name+'EntryWall',rect)
            self.footprints.append((name+'Entry',rect))
            self.box(rect,0,24,CREAM,STUCCO)
            free=r if x<0 else x
            self.box((free-3,78,free+3,85),0,27,CREAM,TRIM)
            self.box((free-4,77,free+4,86),26,28,CREAM,STUCCO)

    def planter(self):
        rect=(-46,8,-18,46)
        self.layer('HibiscusBed',rect)
        self.footprints.append(('FlowerBed',rect))
        self.box(rect,0,9,'#dfb69b','#ba8571')
        self.poly([(*p,9) for p in corners((-44,10,-20,44))],'#967d63',INK)
        d=self.d
        for x,y,z,rad in [(-34,17,18,9),(-29,33,23,11),(-37,29,17,10),(-30,24,32,8),(-26,36,16,7)]:
            a,b=self.pt(x,y,z)
            d.polygon([(a-rad,b),(a-rad+2,b-5),(a-3,b-5),(a-2,b-8),(a+4,b-7),(a+5,b-4),(a+rad,b-1),(a+rad-1,b+4),(a+2,b+6),(a-5,b+5)],fill='#79916c',outline='#566e57')
            d.line((a-5,b-3,a-2,b-5),fill='#a3ad7b',width=2)
            d.rectangle((a,b-2,a+3,b+2),fill='#bc7166')
            d.line((a-1,b-1,a+4,b-1),fill='#e89880',width=2)
            d.point((a+1,b),fill='#ebbc81')

    def save(self):
        direction=self.direction
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/courtyard_apartments/{direction.lower()}.png" id="art"]','',
               f'[node name="CourtyardApartments{direction}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        row=0
        for name,im,depth,z in self.layers:
            if z==0:
                ink_silhouette(im,INK,{DEEP:(MINT,PALE,SAGE,GLASS)})
            l,t,r,b=im.getbbox()
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1],name
            tile=im.crop((l,t,r,b))
            rows.append((tile,row))
            nodes.extend([f'[node name="{name}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                          'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {row}, {tile.width}, {tile.height})',''])
            row+=tile.height+2
        atlas=Image.new('RGBA',(max(im.width for im,_ in rows),row-2))
        for tile,y in rows:
            atlas.paste(tile,(0,y))
        atlas.save(OUT/(direction.lower()+'.png'))
        nodes+=['[node name="Structure" type="StaticBody2D" parent="."]','']
        for name,rect in self.footprints:
            pts=[self.pt(*p) for p in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            nodes.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Structure"]',f'polygon = PackedVector2Array({coords})',''])
        (OUT/f'CourtyardApartments{direction}.tscn').write_text('\n'.join(nodes))


def build(direction):
    art=Apartment(direction)
    art.paving()
    for west in (True,False):
        art.wing(west)
        art.porch(west)
    art.bridge()
    art.stair()
    art.front_walls()
    art.planter()
    art.save()


if __name__=='__main__':
    for view in ('Front','Back','Side'):
        build(view)
