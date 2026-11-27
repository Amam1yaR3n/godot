"""Native pixel elevations and three placeable Godot scenes for the town shop row."""
from math import cos, sin, pi
from pathlib import Path
import sys
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, O = (352, 320), (176, 181)
INK, CREAM, LIGHT = '#60564e', '#dfc8a7', '#f6e5c6'
TEAL, PALE, SHADE = '#65887c', '#94b1a1', '#445f59'
GLASS, GLEAM = '#537776', '#8eaaa0'
BRICK, CLAY = '#ac7061', '#c38b75'
APRICOT, GOLD = '#dea488', '#e8bc76'
ROOF = '#94897e'
PLAN = (-150,-51,150,51)


def blank():
    return Image.new('RGBA', SIZE)


def panel(d,box,fill,outline=INK):
    d.rectangle(box,fill=fill,outline=outline)


def glazed_door(d,x,b,service=False):
    top=b-42
    panel(d,(x,top,x+20,b),CREAM)
    panel(d,(x+2,top+2,x+18,b-2),'#778b7b' if service else GLASS)
    if service:
        panel(d,(x+7,top+6,x+15,top+13),GLASS)
        d.line((x+9,top+11,x+12,top+8),fill=GLEAM)
    else:
        d.line((x+2,top+8,x+18,top+8),fill=CREAM,width=2)
        d.line((x+6,top+25,x+14,top+17),fill=GLEAM)
        d.line((x+10,top+25,x+15,top+20),fill='#72958b')
    d.rectangle((x+3,b-20,x+4,b-15),fill=LIGHT)
    d.line((x,b,x+20,b),fill='#b0997e')


def barber(d,x,y):
    # Seat on a chrome pedestal and a mirror with its own reflection.
    panel(d,(x+19,y+1,x+44,y+19),'#bfa27f')
    panel(d,(x+21,y+3,x+42,y+17),'#849e95',SHADE)
    for off in (0,5):
        d.line((x+24+off,y+15,x+34+off,y+5),fill='#adbaaa')
    d.rectangle((x+33,y+19,x+49,y+21),fill='#c6a17c')
    for k in (37,43):
        d.rectangle((x+k,y+14,x+k+2,y+18),fill=CREAM)
        d.point((x+k+1,y+13),fill=TEAL)
    d.rectangle((x+15,y+25,x+18,y+32),fill='#b8b6a4')
    d.line((x+10,y+32,x+24,y+32),fill='#d2cbb3',width=2)
    d.rounded_rectangle((x+7,y+10,x+21,y+25),3,fill='#b6705d',outline=INK)
    d.rectangle((x+10,y+12,x+19,y+17),fill='#cb8b72')
    d.rounded_rectangle((x+9,y+23,x+26,y+28),2,fill=BRICK,outline=INK)
    d.line((x+20,y+23,x+25,y+21),fill=CREAM,width=2)
    d.line((x+6,y+23,x+11,y+21),fill=CREAM,width=2)


def laundry(d,x,y):
    for i in range(3):
        a=x+2+18*i
        panel(d,(a,y+8,a+17,y+31),'#cccbc0')
        d.line((a+2,y+10,a+15,y+10),fill=LIGHT)
        d.rectangle((a+3,y+12,a+7,y+13),fill='#8b9082')
        d.point((a+13,y+12),fill=SHADE)
        d.ellipse((a+2,y+16,a+15,y+29),fill='#a2aaa0',outline=INK)
        d.ellipse((a+4,y+18,a+13,y+27),fill=GLASS,outline=SHADE)
        d.line((a+6,y+22,a+9,y+19),fill='#b0c3b2')


def records(d,x,y):
    d.ellipse((x+7,y+1,x+30,y+24),fill='#424c48',outline='#343d38')
    d.arc((x+9,y+3,x+28,y+22),194,267,fill='#77796a')
    d.arc((x+11,y+5,x+26,y+20),17,90,fill='#62695c')
    d.ellipse((x+15,y+9,x+22,y+16),fill=GOLD)
    d.point((x+19,y+12),fill=INK)
    panel(d,(x+37,y+4,x+56,y+21),'#83725e')
    for j,c in enumerate([CLAY,CREAM,PALE,GOLD]):
        d.rectangle((x+39+4*j,y+9,x+40+4*j,y+19),fill=c)
    for i,(color,ink) in enumerate([(PALE,SHADE),('#87a4b0',LIGHT),(CLAY,GOLD)]):
        a=x+5+16*i
        d.polygon([(a+2,y+22),(a+14,y+22),(a+12,y+32),(a,y+32)],fill=color,outline=INK)
        if i==1:
            d.line([(a+3,y+29),(a+6,y+26),(a+9,y+28),(a+12,y+25)],fill=ink)
        else:
            d.ellipse((a+5,y+24,a+10,y+29),fill=ink)
    d.line((x+2,y+32,x+55,y+32),fill='#b59572')


def pole(d,x,b):
    d.rectangle((x+3,b-35,x+6,b-31),fill=SHADE)
    d.rectangle((x+3,b-15,x+6,b-12),fill=SHADE)
    panel(d,(x-3,b-34,x+3,b-13),CREAM)
    for j,color in enumerate([BRICK,'#577c8d',BRICK]):
        y=b-31+j*6
        d.polygon([(x-2,y+1),(x+2,y-2),(x+2,y+1),(x-2,y+4)],fill=color)
    for y in (b-35,b-13):
        d.rounded_rectangle((x-4,y-1,x+4,y+2),1,fill=GOLD,outline=INK)
    d.pieslice((x-3,b-40,x+3,b-33),180,360,fill=LIGHT,outline=INK)


def bricks(d,x,r,b):
    d.rectangle((x,b-8,r,b),fill=BRICK)
    d.line((x,b-8,r,b-8),fill='#92695a')
    d.line((x,b-4,r,b-4),fill='#9a6a5b')
    for j in range(x+6,r-1,16):
        d.line((j,b-7,j,b-5),fill='#946657')
        d.line((j+7,b-3,j+7,b-1),fill='#946657')


def paint_front(d,l,b):
    for i,(color,display) in enumerate(zip(('#b1bfaa',CREAM,APRICOT),(barber,laundry,records))):
        x=l+100*i
        panel(d,(x,b-58,x+100,b),color)
        bricks(d,x+1,x+99,b)
        a=x+(13 if i==0 else 7)
        w=57 if i==0 else 63
        panel(d,(a,b-44,a+w,b-7),CREAM)
        panel(d,(a+2,b-42,a+w-2,b-10),('#6e7368','#777a6e','#886f5c')[i])
        display(d,a+2,b-42)
        d.line((a,b-7,a+w,b-7),fill='#917c66')
        glazed_door(d,x+74,b)
        if i==0:
            pole(d,x+7,b)
        d.line((x+2,b-49,x+98,b-49),fill='#a4937b')


def back_wall(d,l,b):
    panel(d,(l,b-60,l+300,b),'#c5b19b')
    bricks(d,l+1,l+299,b)
    for x in (l+36,l+137,l+245):
        glazed_door(d,x,b,True)
        d.rounded_rectangle((x+4,b-50,x+16,b-46),2,fill=CREAM,outline=INK)
    for x in (l+169,l+191):
        panel(d,(x,b-46,x+18,b-34),'#d9c5a8')
        for y in range(b-43,b-35,3):
            d.line((x+3,y,x+15,y),fill='#69766d',width=2)
    for off in (87,98):
        x=l+off
        d.line((x,b-59,x,b-24),fill='#847d6f',width=2)
        d.line((x,b-18,x,b-2),fill=INK,width=2)
        panel(d,(x-4,b-30,x+4,b-18),'#b5b1a0')
        d.ellipse((x-2,b-27,x+2,b-22),fill='#76877b',outline=INK)


def mural(d,l,b):
    panel(d,(l,b-60,l+102,b),'#e0ba94')
    x,y=l+1,b-54
    d.ellipse((x+14,y+4,x+39,y+29),fill='#cf9277')
    for base,color in [(32,'#9eaea0'),(40,'#72978d')]:
        crest=[(x+i,y+base+round(2.4*sin(i*pi/18))) for i in range(101)]
        d.polygon(crest+[(u,v+4) for u,v in reversed(crest)],fill=color)
    moss='#6d826e'
    d.polygon([(x+51,y+44),(x+64,y+39),(x+77,y+37),(x+89,y+38),(x+100,y+43),(x+100,y+44)],fill=moss)
    for px,py,s in [(70,12,1),(59,28,.52)]:
        def pts(seq):
            return [(x+px+round(a*s),y+py+round(c*s)) for a,c in seq]
        d.polygon(pts([(0,0),(2,-1),(6,11),(8,26),(4,27),(3,13)]),fill=moss)
        for leaf in [[(1,0),(-3,-6),(-10,-8),(-16,-6),(-8,-4),(-2,0)],
                     [(1,0),(-6,-2),(-13,0),(-19,6),(-12,4),(-6,2)],
                     [(1,0),(-5,2),(-10,7),(-11,12),(-6,8),(0,3)],
                     [(1,0),(5,-6),(12,-8),(17,-6),(11,-4),(5,0)],
                     [(1,0),(8,-2),(14,1),(17,6),(11,3),(6,2)]]:
            d.polygon(pts(leaf),fill=moss)
    bricks(d,l+1,l+101,b)


class View:
    def __init__(self,name):
        self.name=name

    def p(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=-y,x
        return O[0]+x,O[1]+round(.6*y)-round(.8*z)

    def box(self,d,plan,bottom,top,cap,face):
        x,y,r,b=plan
        corners=[(x,y),(r,y),(r,b),(x,b)]
        xy=[self.p(*pt,top) for pt in corners]
        left,near=min(a for a,_ in xy),max(c for _,c in xy)
        right=max(a for a,_ in xy)
        panel(d,(left,near,right,near+round(.8*top)-round(.8*bottom)),face)
        d.polygon(xy,fill=cap,outline=INK)

    def deck(self,d,plan,z,fill,outline=None):
        x,y,r,b=plan
        d.polygon([self.p(a,c,z) for a,c in [(x,y),(r,y),(r,b),(x,b)]],fill=fill,outline=outline)

    def crest(self,d):
        # Cast-stone sunburst above the middle shop; both faces share one profile.
        xs=range(-41,42)
        height=lambda x: 84+round(16*max(0,1-(x/28)**2)**.5)
        for y in ((46,51) if self.name=='Front' else (51,46)):
            profile=[self.p(x,y,height(x)) for x in xs]
            d.polygon(profile+[self.p(41,y,77),self.p(-41,y,77)],fill=CREAM if self.name=='Front' else '#c5b4a1',outline=INK)
        for x in xs:
            d.line([self.p(x,46,height(x)),self.p(x,51,height(x))],fill=LIGHT)
        if self.name!='Side':
            far,near=(46,51) if self.name=='Front' else (51,46)
            d.line([self.p(x,far,height(x)) for x in xs],fill=INK)
            d.line([self.p(x,near,height(x)) for x in xs],fill='#b89c80')
        if self.name=='Front':
            x,y=self.p(0,51,79)
            d.pieslice((x-9,y-9,x+9,y+9),180,360,fill=GOLD)
            for angle in (205,240,270,300,335):
                rad=angle*pi/180
                d.line([(x+round(r*cos(rad)),y+round(r*sin(rad))) for r in (11,14)],fill='#be9569',width=2)
            d.line((x-18,y+2,x+18,y+2),fill=TEAL,width=2)
        elif self.name=='Side':
            # Looking along the crest, the nearer parts hide the far cap.
            for x in xs:
                a,c=self.p(x,51,height(x)),self.p(x,46,height(x))
                d.line([a,c],fill=CREAM)
                d.point(a,fill='#a89177')
            self.box(d,(40,46,41,51),79,84,CREAM,'#c2ab8f')

    def hvac(self,d,plan,height):
        x,y,r,b=plan
        self.deck(d,(x+3,y+4,r+4,b+6),77,'#796f66')
        self.box(d,plan,77,height,'#c6beab','#a39f8f')
        cap=[self.p(a,c,height) for a,c in [(x,y),(r,b)]]
        left,right=sorted([p[0] for p in cap])
        near=max(p[1] for p in cap)
        top=min(p[1] for p in cap)
        cx=(left+right)//2
        cy=(top+near)//2
        d.ellipse((cx-6,cy-3,cx+6,cy+3),fill='#a3a595',outline='#7f8377')
        for offset in (-2,0,2):
            d.line((cx-3,cy+offset,cx+3,cy+offset),fill='#899183')
        for off in (3,6):
            d.line((left+3,near+off,right-3,near+off),fill='#687269')
        d.line((left+2,min(p[1] for p in cap)+1,right-2,min(p[1] for p in cap)+1),fill=CREAM)

    def canopy(self,d):
        # Pitched standing-seam metal and its narrow fascia.
        left,right=-151,151
        points=[self.p(left,51,67),self.p(right,51,67),self.p(right,64,61),self.p(left,64,61)]
        d.polygon(points,fill=TEAL,outline=SHADE)
        for x in range(-145,151,16):
            d.line([self.p(x,52,67),self.p(x,63,61)],fill=PALE)
        d.polygon([self.p(left,64,61),self.p(right,64,61),self.p(right,64,57),self.p(left,64,57)],fill='#526e63',outline=SHADE)
        if self.name=='Side':
            d.polygon([self.p(right,51,67),self.p(right,64,61),self.p(right,64,57),self.p(right,51,62)],fill=TEAL,outline=SHADE)

    def body(self):
        im=blank()
        d=ImageDraw.Draw(im)
        if self.name!='Front':
            self.canopy(d)
        if self.name=='Back':
            self.crest(d)
        width=102 if self.name=='Side' else 300
        b=self.p(150,-51 if self.name=='Back' else 51)[1]
        l=O[0]-width//2
        {'Front':paint_front,'Back':back_wall,'Side':mural}[self.name](d,l,b)
        self.box(d,PLAN,68,79,CREAM,'#d8c0a1')
        self.deck(d,(-145,-46,145,46),79,ROOF,INK)
        roof=[self.p(a,c,79) for a,c in [(-145,-46),(145,46)]]
        left,top=min(p[0] for p in roof),min(p[1] for p in roof)
        right,bot=max(p[0] for p in roof),max(p[1] for p in roof)
        d.line((left+1,top+2,right-1,top+2),fill='#83776d',width=2)
        d.line((left+1,top+2,left+1,bot-1),fill='#83776d')
        for x in (-106,-36,36,102):
            for y,delta in ((-51,4),(51,-4)):
                d.line([self.p(x,y,79),self.p(x,y+delta,79)],fill='#b9a68e')
        units=[((-116,-39,-87,-17),92),((-86,-35,-76,-18),86),((77,2,99,18),88)]
        for plan,height in sorted(units,key=lambda u:self.p(*u[0][:2])[1]):
            self.hvac(d,plan,height)
        if self.name!='Back':
            self.crest(d)
        if self.name=='Front':
            self.canopy(d)
        ink_silhouette(im,INK,{SHADE:(TEAL,PALE),'#835e51':(BRICK,CLAY)})
        return im


def build(name):
    v=View(name)
    apron=blank()
    d=ImageDraw.Draw(apron)
    v.deck(d,(-153,-54,155,94),0,'#d8c9b3','#a69b88')
    for x in range(-130,151,48):
        d.line([v.p(x,52),v.p(x,93)],fill='#bfb29f')
    d.line([v.p(-152,78),v.p(154,78)],fill='#bdaf9c')
    shadow=blank()
    for k in range(12):
        ImageDraw.Draw(shadow).polygon([(a+k,b+round(.65*k)) for a,b in [v.p(x,y) for x,y in [(-150,-51),(150,-51),(150,51),(-150,51)]]],fill=(65,55,50,48))
    body=v.body()
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/shop_row/{name.lower()}.png" id="art"]','',
           f'[node name="ShopRow{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    depth=max(v.p(x,y)[1] for x,y in [(-150,-51),(150,51)])-O[1]
    tiles=[]
    row=0
    for label,im,z,baseline in [('Sidewalk',apron,-2,0),('Shadow',shadow,-1,0),('Building',body,0,depth)]:
        l,t,r,b=im.getbbox()
        assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
        tile=im.crop((l,t,r,b))
        tiles.append((tile,row))
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0, {baseline})',f'z_index = {z}',
                      'centered = false',f'offset = Vector2({l-O[0]}, {t-O[1]-baseline})','texture = ExtResource("art")',
                      'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
        row+=tile.height+2
    atlas=Image.new('RGBA',(max(im.width for im,_ in tiles),row-2))
    for im,y in tiles:
        atlas.paste(im,(0,y))
    atlas.save(OUT/f'{name.lower()}.png')
    points=[v.p(x,y) for x,y in [(-150,-51),(150,-51),(150,51),(-150,51)]]
    coords=', '.join(f'{x-O[0]}, {y-O[1]}' for x,y in points)
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]','',
                  '[node name="Footprint" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'ShopRow{name}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
