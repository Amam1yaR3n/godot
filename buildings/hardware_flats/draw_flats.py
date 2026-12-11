"""Editable native-pixel hardware store and upstairs flats. Run with Pillow."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
import tally

SIZE, ORIGIN = (274, 316), (132, 215)
BODY = (-89,-54,75,54)
STAIR = (75,-53,103,52)
INK, DEEP = '#60554c', '#354d47'
GREEN, MINT = '#52776c', '#84a494'
CREAM, WHITE, TAN = '#e1caab', '#f6e6c8', '#b7a58b'
SIDING, JOINT = '#acbabc', '#92a1a1'
GLASS, SKY = '#5e7777', '#9eb5b1'
RED, CLAY = '#ac7264', '#cd9180'
WOOD, MAPLE = '#a17e5e', '#d5b28a'


def canvas():
    return Image.new('RGBA',SIZE)


def corners(box):
    x,y,r,b=box
    return [(x,y),(r,y),(r,b),(x,b)]


def panel(d,box,color,edge=INK):
    d.rectangle(box,fill=color,outline=edge)


def window(d,x,t,w,h,style):
    panel(d,(x,t,x+w,t+h),CREAM)
    panel(d,(x+3,t+3,x+w-3,t+h-3),GLASS,DEEP)
    mid=t+h//2
    d.line((x+w//2,t+3,x+w//2,t+h-3),fill='#bfbdac')
    if style=='curtain':
        for i in range(x+4,x+w-3,5):
            d.rectangle((i,mid+2,min(i+4,x+w-4),t+h-4),fill=WHITE)
            d.line((i,mid+3,i,t+h-4),fill=TAN)
    else:
        for i in (0,5):
            d.line((x+6+i,t+h-7,x+12+i,t+h-13),fill=SKY)
    d.rectangle((x+2,mid,x+w-2,mid+1),fill=CREAM)
    panel(d,(x-2,t-2,x+w+2,t+1),WHITE)
    panel(d,(x-2,t+h-1,x+w+2,t+h+2),CREAM)
    if style=='shutter':
        for a in [x+1,x+w-1]:
            d.line((a-2,mid-1,a+1,mid+6),fill=INK,width=2)
        d.polygon([(x+1,t+2),(x+w-1,t+2),(x+w+3,mid-1),(x-3,mid-1)],fill=CLAY,outline=INK)
        for dy in range(5,h//2-2,4):
            d.rectangle((x+2,t+dy,x+w-2,t+dy+1),fill='#955f53')
            d.line((x+2,t+dy+2,x+w-2,t+dy+2),fill='#dcaa92')
    if style=='kitchen':
        panel(d,(x+5,mid+4,x+w-4,t+h+1),'#c5c4b6')
        for y in range(mid+7,t+h,3):
            d.line((x+8,y,x+w-7,y),fill='#737f76')


def glass_door(d,l,b,w):
    t=b-43
    panel(d,(l,t,l+w,b),GREEN,DEEP)
    panel(d,(l+3,t+3,l+w-3,b-12),GLASS,DEEP)
    d.line((l+5,b-23,l+15,b-33),fill=SKY)
    panel(d,(l+3,b-10,l+w-3,b-3),'#587e71',DEEP)
    d.rectangle((l+w-4,b-20,l+w-3,b-14),fill=WHITE)
    d.line((l,b,l+w,b),fill=TAN)


def hardware(d,l,b):
    # Cabinet hung on pegboard. The tool silhouettes stay distinct at one pixel.
    panel(d,(l+7,b-44,l+107,b-9),CREAM,DEEP)
    panel(d,(l+10,b-41,l+104,b-12),'#aa9275',INK)
    for x in range(l+14,l+103,5):
        for y in range(b-38,b-23,5):
            d.point((x,y),fill='#8b7760')
    for i in (0,15):
        x=l+21+i
        panel(d,(x+1,b-35,x+4,b-23),'#b98653')
        d.polygon([(x-4,b-38),(x+4,b-38),(x+8,b-34),(x+5,b-35),(x+3,b-34),(x-4,b-34)],fill='#c6c6b7',outline=INK)
    for i in (0,12,24):
        x=l+58+i
        d.line((x,b-34,x-2,b-24),fill=INK,width=3)
        d.line((x,b-34,x-2,b-24),fill='#d1cebb')
        d.line([(x-3,b-38),(x-3,b-35),(x,b-32),(x+3,b-35),(x+3,b-38)],fill='#e3d9c2',width=2)
        d.ellipse((x-4,b-26,x,b-22),fill='#cecaba',outline=INK)
    for i,c in enumerate([CLAY,'#dfb874','#83a5ab']):
        x=l+22+i*26
        panel(d,(x,b-21,x+15,b-12),'#d9cdb5')
        d.rectangle((x+3,b-18,x+12,b-14),fill=c)
        d.line((x+1,b-21,x+14,b-21),fill=WHITE)
    d.line((l+11,b-40,l+20,b-40),fill='#b8ccbf')
    glass_door(d,l+119,b,31)
    for x in (l+1,l+108,l+154):
        panel(d,(x,b-46,x+7,b-4),GREEN,DEEP)
        d.line((x+2,b-41,x+2,b-9),fill=MINT)
    for x in (l+12,l+45,l+78):
        panel(d,(x,b-8,x+24,b-3),GREEN,DEEP)
    panel(d,(l+5,b-62,l+159,b-46),'#deb982',DEEP)
    d.line((l+8,b-60,l+156,b-60),fill='#f3d9a6')
    letters={'H':['1001','1001','1111','1001','1001'],'A':['0110','1001','1111','1001','1001'],
             'R':['1110','1001','1110','1010','1001'],'D':['1110','1001','1001','1001','1110'],
             'W':['10001','10001','10101','10101','01010'],'E':['1111','1000','1110','1000','1111']}
    x=l+41
    for ch in 'HARDWARE':
        for j,row in enumerate(letters[ch]):
            for i,bit in enumerate(row):
                if bit=='1':
                    a,y=x+i*2,b-58+j*2
                    d.rectangle((a,y,a+1,y+1),fill=DEEP)
        x+=len(row)*2+2
    for x in (l+11,l+153):
        d.point((x,b-54),fill=INK)


class View:
    def __init__(self,name):
        self.name=name

    def p(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=-y,x
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y-.8*z)

    def depth(self,box):
        return max(self.p(*pt)[1] for pt in corners(box))-ORIGIN[1]

    def polygon(self,d,pts,color,edge=INK):
        d.polygon([self.p(*pt) for pt in pts],fill=color,outline=edge)

    def line(self,d,pts,color,width=1):
        d.line([self.p(*pt) for pt in pts],fill=color,width=width)

    def box(self,d,rect,lo,hi,cap,side):
        pts=corners(rect)
        for a,c in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.polygon(d,[(*a,lo),(*c,lo),(*c,hi),(*a,hi)],side)
        self.polygon(d,[(*p,hi) for p in pts],cap)

    def shell(self,salvage=False):
        im=canvas()
        d=ImageDraw.Draw(im)
        left=min(self.p(*pt)[0] for pt in corners(BODY))
        right=max(self.p(*pt)[0] for pt in corners(BODY))
        b=ORIGIN[1]+self.depth(BODY)
        t=b-123
        panel(d,(left,t,right,b),SIDING)
        for yy in range(t+5,b-2,6):
            d.line((left+1,yy,right-1,yy),fill=JOINT)
        for a in (left+1,right-4):
            d.rectangle((a,t,a+3,b-1),fill=CREAM)
        if self.name!='Side':
            panel(d,(left,b-63,right,b),GREEN,DEEP)
        panel(d,(left,b-4,right,b),RED)
        if self.name=='Front':
            for off,style in [(14,'shutter'),(66,'curtain'),(117,'shutter')]:
                window(d,left+off,t+13,31,35,style)
            hardware(d,left,b)
            if salvage:
                panel(d,(left+3,b-63,left+161,b-45),'#97a38c',DEEP)
                panel(d,(left+114,b-44,left+153,b),GREEN,DEEP)
                # An old wooden crate tag spans the original trade sign at the left.
                d.line((left+12,b-56,left+52,b-56),'#c4b18d',2)
                for dx in (14,29,44):
                    d.polygon([(left+dx,b-52),(left+dx+4,b-59),(left+dx+6,b-59),
                               (left+dx+2,b-52)],'#ab8364')
                tally.receiving(d,left+113,b)
        elif self.name=='Back':
            for a in range(left+5,right-2,9):
                d.line((a,b-60,a,b-5),fill='#4a6e63')
            for a in (left+1,right-7):
                panel(d,(a,b-61,a+6,b-5),GREEN,DEEP)
                d.line((a+2,b-58,a+2,b-8),fill=MINT)
            for off,style in ((33,'plain'),(97,'kitchen')):
                window(d,left+off,t+13,32,35,style)
            x=left+35
            panel(d,(x,b-46,x+62,b),CREAM)
            panel(d,(x+3,b-43,x+59,b-2),RED)
            for u in range(x+8,x+58,6):
                d.line((u,b-42,u,b-3),fill='#98695c')
            d.line((x+31,b-43,x+31,b-2),fill=INK)
            for u in (x+4,x+52):
                for v in (b-37,b-10):
                    panel(d,(u,v,u+6,v+1),INK)
            d.rectangle((x+27,b-22,x+29,b-17),fill=CREAM)
            for a in (left+120,left+133):
                d.line((a,b-59,a,b-13),fill='#a7ab98',width=2)
                panel(d,(a-4,b-33,a+4,b-21),'#b9b6a5')
                d.ellipse((a-2,b-30,a+2,b-26),fill='#859388',outline=INK)
        else:
            window(d,left+18,t+16,21,30,'plain')
            glass_door(d,right-25,b-62,20)
        # Storey band aligns to the upstairs threshold, with an opening at the stair landing.
        band_end=right-27 if self.name=='Side' else right
        panel(d,(left-1,b-66,band_end,b-62),CREAM)
        d.line((left,b-65,band_end-1,b-65),fill=WHITE)
        for x in range(left+6,right-3,29):
            panel(d,(x,t+2,x+4,t+6),CREAM)
        self.box(d,(-91,-56,77,56),151,157,WHITE,CREAM)
        self.polygon(d,[(x,y,157) for x,y in corners((-87,-52,73,52))],'#908b85')
        roof=[self.p(*pt,157) for pt in corners((-87,-52,73,52))]
        left_edge=min(x for x,y in roof)
        roof_top=min(y for x,y in roof)
        roof_bottom=max(y for x,y in roof)
        d.line((left_edge+1,roof_top+2,max(x for x,y in roof)-2,roof_top+2),fill='#7d7871',width=2)
        d.line((left_edge+1,roof_top+3,left_edge+1,roof_bottom-2),fill='#827c75')
        for x in (-51,7,57):
            for y,dy in ((-56,3),(56,-3)):
                self.line(d,[(x,y,157),(x,y+dy,157)],TAN)
        self.polygon(d,[(x+4,y+4,157) for x,y in corners((-75,-44,-59,-30))],'#7f7a75',None)
        rect=(-74,-43,-60,-31)
        self.box(d,rect,157,177,CLAY,RED)
        l=min(self.p(*pt)[0] for pt in corners(rect))
        r=max(self.p(*pt)[0] for pt in corners(rect))
        y=max(self.p(*pt,177)[1] for pt in corners(rect))
        for j in range(2):
            yy=y+5+j*6
            d.line((l+1,yy,r-1,yy),fill='#d29f8b')
            d.line((l+4+5*j,yy-3,l+4+5*j,yy-1),fill='#cf9885')
        self.box(d,(-76,-45,-58,-29),175,179,CREAM,TAN)
        self.polygon(d,[(a,c,179) for a,c in corners((-73,-42,-61,-32))],'#635d54')
        return im

    def stairs(self):
        im=canvas()
        d=ImageDraw.Draw(im)
        # One flight rises six units per tread to the landing at z=78.
        for y in (-50,-29):
            self.box(d,(99,y,102,y+3),0,76,MAPLE,WOOD)
            self.line(d,[(101,y,52),(82,y,76)],INK,3)
        self.box(d,(77,-52,80,-48),0,74,MAPLE,WOOD)
        self.line(d,[(79,-50,40),(100,-50,69)],WOOD,3)
        for x in (76,101):
            self.polygon(d,[(x,51,1),(x,-27,77),(x,-27,66),(x,45,0)],WOOD)
        parts=[((75,-53,103,-27),72,78)]
        for i in range(13):
            y=51-i*6
            parts.append(((75,y-6,103,y),6*i,6*(i+1)))
        for rect,lo,hi in sorted(parts,key=lambda q:self.depth(q[0])):
            self.box(d,rect,lo,hi,MAPLE,WOOD)
        def rail(a,c):
            x,y,z=a
            u,v,w=c
            self.line(d,[(x,y,z+3),(u,v,w+3)],DEEP,2)
            for i in range(max(abs(u-x),abs(v-y))//6+1):
                n=i/(max(abs(u-x),abs(v-y))//6)
                xx,yy,zz=x+(u-x)*n,y+(v-y)*n,z+(w-z)*n
                self.line(d,[(xx,yy,zz+3),(xx,yy,zz+19)],DEEP,2)
            self.line(d,[(x,y,z+20),(u,v,w+20)],DEEP,3)
            self.line(d,[(x,y,z+21),(u,v,w+21)],'#899e88')
        segments=[((102,51,4),(102,-27,78)),((102,-27,78),(102,-52,78)),((102,-52,78),(76,-52,78))]
        for a,c in sorted(segments,key=lambda ac:sum(self.p(*p[:2])[1] for p in ac)):
            rail(a,c)
        for x,y,z in ((102,51,4),(102,-27,78),(102,-52,78),(76,-52,78)):
            self.line(d,[(x,y,z),(x,y,z+22)],DEEP,3)
            d.point(self.p(x,y,z+23),fill=MINT)
        return im


def build(name,salvage=False):
    model = 'TallySalvage' if salvage else 'HardwareFlats'
    texture = 'tally_front' if salvage else name.lower()
    v=View(name)
    apron=canvas()
    d=ImageDraw.Draw(apron)
    v.polygon(d,[(x,y,0) for x,y in corners((-92,-57,106,77))],'#cfc0aa','#a79782')
    for x in (-52,1,54):
        v.line(d,[(x,55,0),(x,76,0)],'#b5a791')
    shade=canvas()
    sd=ImageDraw.Draw(shade)
    for dx in range(14):
        for box in (BODY,STAIR):
            pts=[v.p(*pt) for pt in corners(box)]
            sd.polygon([(x+dx,y+round(dx*.65)) for x,y in pts],fill=(66,58,53,45))
    layers=[('Pavement',apron,-2,0),('Shadow',shade,-1,0),('Building',v.shell(salvage),0,v.depth(BODY)),
            ('OutsideStair',v.stairs(),0,v.depth(STAIR))]
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/hardware_flats/{texture}.png" id="art"]','',
           f'[node name="{model}{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    if salvage:
        nodes[3:3]=['[ext_resource type="PackedScene" path="res://buildings/hardware_flats/entrance/TallyDoor.tscn" id="receiving"]','']
        nodes.extend(['[node name="TallyEntrance" parent="." instance=ExtResource("receiving")]','position = Vector2(43,33)',''])
    row=0
    tiles=[]
    for label,im,z,depth in layers:
        if z==0:
            ink_silhouette(im,INK,{DEEP:(GREEN,MINT),'#815d4f':(RED,CLAY,WOOD)})
        l,t,r,b=im.getbbox()
        assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
        tile=im.crop((l,t,r,b))
        tiles.append((tile,row))
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                      'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                      'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
        row+=tile.height+2
    atlas=Image.new('RGBA',(max(im.width for im,_ in tiles),row-2))
    for tile,y in tiles:
        atlas.paste(tile,(0,y))
    atlas.save(OUT/f'{texture}.png')
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,box in [('ShopFootprint',BODY),('StairFootprint',STAIR)]:
        points=[v.p(*pt) for pt in corners(box)]
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in points)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    scene = OUT / f'{model}{name}.tscn'
    scene.write_text('\n'.join(nodes))
    if name == 'Front' and not salvage:
        from window_stock import install_windows
        from window_stock_art import windows
        install_windows(scene, "Building", (BODY[0] + 11, -40), windows())


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
    tally.draw_leaf()
    build("Front",salvage=True)
