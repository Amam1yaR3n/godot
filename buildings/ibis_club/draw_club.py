"""Native pixel artwork for the Ibis Club and its open rear bandstand."""
from math import sqrt
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
from swing_door import swing_sheet

SIZE, ORIGIN = (306, 314), (144, 186)
INK, DEEP = '#64574d', '#40584f'
PINK, PEACH, SHADE = '#d99885', '#e7b298', '#b47f73'
WINE, PLUM = '#814f53', '#603f44'
SAGE, PINE, LIGHT_GREEN = '#93a58d', '#768f7d', '#b4bf9e'
TEAL, CREAM, IVORY = '#668879', '#e1c6a4', '#f9e6c6'
BRASS, GOLD = '#c1995d', '#e9c782'
WOOD, OAK = '#aa805e', '#d1a57c'
MAIN = (-72,-68,72,49)
PILLARS = [(-72,49,-48,74),(48,49,72,74)]
DECK = (-58,-133,58,-68)
POSTS = [(-56,-131,-51,-126),(51,-131,56,-126)]
GEAR = [('Bass',(25,-122,41,-114)),('Microphone',(-8,-111,6,-103)),('Amp',(-45,-92,-23,-80))]


def blank():
    return Image.new('RGBA',SIZE)


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


def panel(d,rect,fill,edge=INK):
    d.rectangle(rect,fill=fill,outline=edge)


def lettering(d,x,y):
    glyph={'I':('111','010','010','010','111'),'B':('110','101','110','101','110'),
           'S':('111','100','111','001','111'),'C':('111','100','100','100','111'),
           'L':('100','100','100','100','111'),'U':('101','101','101','101','111')}
    for ch in 'IBIS CLUB':
        if ch==' ':
            x+=3
            continue
        for j,row in enumerate(glyph[ch]):
            for i,bit in enumerate(row):
                if bit=='1':
                    d.rectangle((x+i*2,y+j*2,x+i*2+1,y+j*2+1),fill=DEEP)
        x+=8


def inner_doors(d,x,b):
    panel(d,(x-23,b-44,x+23,b),PLUM)
    for s in (-1,1):
        a=x-21 if s==-1 else x+1
        panel(d,(a,b-42,a+20,b-2),WINE,PLUM)
        panel(d,(a+3,b-16,a+17,b-5),'#76484c',PLUM)
        cx=a+10
        d.ellipse((cx-6,b-36,cx+6,b-24),fill=GOLD,outline=INK)
        d.ellipse((cx-4,b-34,cx+4,b-26),fill='#637d78',outline=DEEP)
        d.line((cx-2,b-29,cx+1,b-32),fill='#aabdac')
        k=a+(17 if s==-1 else 3)
        d.rectangle((k,b-21,k+1,b-16),fill=GOLD)
    for a,bg in ((x-43,TEAL),(x+28,'#b87f71')):
        panel(d,(a,b-37,a+15,b-13),CREAM)
        panel(d,(a+2,b-35,a+13,b-16),bg)
        if a<x:
            d.line([(a+5,b-22),(a+9,b-21),(a+10,b-31),(a+12,b-32)],fill=GOLD,width=2)
            d.ellipse((a+3,b-23,a+7,b-20),fill=GOLD)
        else:
            d.rounded_rectangle((a+6,b-32,a+10,b-25),2,fill=IVORY)
            d.line((a+8,b-24,a+8,b-20),fill=IVORY)
            d.line((a+5,b-20,a+11,b-20),fill=IVORY)


class View:
    def __init__(self,name):
        self.name=name

    def p(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=-y,x
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y-.8*z)

    def depth(self,rect):
        return max(self.p(*pt)[1] for pt in corners(rect))-ORIGIN[1]

    def poly(self,d,pts,color,edge=INK):
        d.polygon([self.p(*pt) for pt in pts],fill=color,outline=edge)

    def line(self,d,pts,color,width=1):
        d.line([self.p(*pt) for pt in pts],fill=color,width=width)

    def box(self,d,rect,lo,hi,cap,face):
        pts=corners(rect)
        for a,c in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,lo),(*c,lo),(*c,hi),(*a,hi)],face)
        self.poly(d,[(*pt,hi) for pt in pts],cap)

    def crest(self,d):
        # Stepped shoulders and a shallow arch, modelled on both sides of the facade.
        def h(x):
            a=abs(x)
            if a<=25:
                return 106+round(22*sqrt(1-(a/25)**2))
            return 106 if a<36 else 98 if a<51 else 92 if a<65 else 87
        profile=([(x,h(x)) for x in range(-72,73)])
        edge=74 if self.name=='Front' else 69
        self.poly(d,[(x,edge,z) for x,z in profile]+[(72,edge,65),(-72,edge,65)],PINK if edge==74 else SHADE)
        for x in range(-72,73):
            self.line(d,[(x,69,h(x)),(x,74,h(x))],CREAM)
        for y,c in ((69,INK),(74,IVORY)):
            self.line(d,[(x,y,z) for x,z in profile],c)
        if self.name=='Side':
            self.box(d,(69,69,72,74),65,87,CREAM,SHADE)
        if self.name!='Front':
            return
        x,y=self.p(0,74,106)
        d.ellipse((x-16,y-16,x+16,y+16),fill=IVORY,outline=INK)
        d.ellipse((x-13,y-13,x+13,y+13),fill='#567a70')
        coral='#e6a48a'
        d.ellipse((x-4,y-2,x+7,y+4),fill=coral)
        d.polygon([(x-5,y-4),(x-3,y-6),(x-1,y),(x+5,y),(x+9,y+5),(x,y+2),(x-4,y)],fill=coral)
        d.ellipse((x-7,y-8,x-2,y-4),fill=coral)
        d.line([(x-6,y-6),(x-9,y-4),(x-11,y)],fill='#efc09e')
        for a in (x+1,x+4):
            d.line([(a,y+3),(a-1,y+9),(a-4,y+9)],fill=coral)
        a,b=self.p(0,74,77)
        d.rounded_rectangle((a-50,b-7,a+50,b+8),3,fill=GOLD,outline=INK)
        panel(d,(a-47,b-7,a+47,b+8),IVORY)
        lettering(d,a-32,b-4)

    def roof(self,d):
        for a,b,za,zb,col in [(-74,0,85,101,SAGE),(0,74,101,85,PINE)]:
            pts=[(a,-70,za),(b,-70,zb),(b,74,zb),(a,74,za)]
            self.poly(d,pts,col)
            for y in range(-57,74,23):
                self.line(d,[(a+1,y,za),(b-1,y,zb)],'#6f8474')
                self.line(d,[(a+1,y+2,za),(b-1,y+2,zb)],LIGHT_GREEN)
        self.line(d,[(0,-70,101),(0,74,101)],LIGHT_GREEN,3)
        self.line(d,[(0,-70,102),(0,74,102)],INK)

    def main(self):
        im=blank()
        d=ImageDraw.Draw(im)
        if self.name=='Back':
            self.crest(d)
        self.box(d,MAIN,0,85,PEACH,PINK if self.name!='Front' else SHADE)
        if self.name=='Front':
            x,b=self.p(0,49)
            inner_doors(d,x,b)
        elif self.name=='Back':
            x,b=self.p(0,-68)
            panel(d,(x-31,b-40,x-3,b),CREAM)
            panel(d,(x-28,b-37,x-6,b-1),'#515d54',PLUM)
            d.line((x-26,b-16,x-8,b-16),fill=WOOD,width=2)
            panel(d,(x+7,b-40,x+44,b-13),OAK)
            panel(d,(x+9,b-38,x+42,b-15),'#6d8279',DEEP)
            for i,h in enumerate((7,10,8,6,10)):
                a=x+12+i*6
                panel(d,(a,b-18-h,a+3,b-18),(SAGE,GOLD,PEACH)[i%3],DEEP)
                d.line((a+1,b-20-h,a+1,b-18-h),fill=CREAM)
            d.line((x+10,b-17,x+41,b-17),fill=CREAM)
        elif self.name=='Side':
            # The uninterrupted east wall extends forward alongside the recessed door.
            self.poly(d,[(72,-68,0),(72,74,0),(72,74,85),(72,-68,85)],PINK)
            a,b=self.p(72,74)
            panel(d,(a,b-6,a+142,b),'#ac8f7b')
            panel(d,(a+13,b-46,a+39,b),CREAM)
            panel(d,(a+16,b-43,a+36,b-2),TEAL,DEEP)
            panel(d,(a+19,b-39,a+33,b-27),'#77918c',DEEP)
            d.line((a+21,b-29,a+28,b-36),fill='#b5c2b1')
            d.rectangle((a+32,b-20,a+34,b-17),fill=GOLD)
            self.box(d,(72,32,80,62),0,3,CREAM,'#ad9c88')
            d.arc((a+16,b-56,a+27,b-44),180,360,fill=INK,width=2)
            d.polygon([(a+23,b-52),(a+28,b-52),(a+32,b-46),(a+19,b-46)],fill=BRASS,outline=INK)
            for off in (57,99):
                panel(d,(a+off,b-44,a+off+27,b-21),CREAM)
                panel(d,(a+off+2,b-42,a+off+25,b-23),DEEP)
                for y in range(b-40,b-23,4):
                    d.line((a+off+4,y,a+off+23,y),fill='#8da08c',width=2)
        self.poly(d,[(-72,-68,85),(0,-68,101),(72,-68,85)],PINK)
        if self.name=='Side':
            self.crest(d)
        self.roof(d)
        return im

    def pier(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        self.box(d,rect,0,67,CREAM,PINK)
        l=min(self.p(*pt)[0] for pt in corners(rect))
        r=max(self.p(*pt)[0] for pt in corners(rect))
        b=ORIGIN[1]+self.depth(rect)
        panel(d,(l,b-16,r,b),WINE)
        for y in (b-10,b-3):
            d.line((l+1,y,r-1,y),fill='#aa7778')
        for x in range(l+6,r,10):
            d.line((x,b-15,x,b-1),fill='#aa7778')
        panel(d,(l,b-18,r,b-16),CREAM)
        panel(d,(l,b-52,r,b-49),CREAM)
        return im

    def frontage(self):
        im=blank()
        d=ImageDraw.Draw(im)
        self.box(d,(-72,49,72,74),68,72,PEACH,SHADE)
        self.crest(d)
        return im

    def canopy(self):
        im=blank()
        d=ImageDraw.Draw(im)
        ring=[(-60,-134,71),(60,-134,71),(60,-67,80),(-60,-67,80)]
        for a,c in zip(ring,ring[1:]+ring[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[a,c,(c[0],c[1],c[2]-4),(a[0],a[1],a[2]-4)],CREAM)
        self.poly(d,ring,'#779386')
        for x in range(-56,60,9):
            self.line(d,[(x,-133,71),(x,-68,80)],'#627b6f',2)
            self.line(d,[(x+2,-133,71),(x+2,-68,80)],'#a6b9a0')
        if self.name=='Back':
            x,y=self.p(0,-134,72)
            d.rounded_rectangle((x-43,y-10,x+43,y+6),3,fill=PLUM,outline=INK)
            d.line((x-40,y-8,x+40,y-8),fill=PEACH)
            letters={"I":(7,2,2,2,7),"B":(6,5,6,5,6),"S":(3,4,2,1,6),
                     " ":(0,0,0,0,0),"A":(2,5,7,5,5),"R":(6,5,6,5,5)}
            for i,ch in enumerate("IBIS BAR"):
                for j,row in enumerate(letters[ch]):
                    for k in range(3):
                        if row & (4>>k):
                            px,py=x-30+i*8+k*2,y-6+j*2
                            d.rectangle((px,py,px+1,py+1),fill="#f4dbac")
        return im

    def column(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        x,y,r,b=rect
        self.box(d,rect,3,71,IVORY,CREAM)
        self.box(d,(x-1,y-1,r+1,b+1),3,9,IVORY,CREAM)
        dx=11 if x<0 else -11
        self.line(d,[(x+2,y+2,55),(x+2+dx,y+2,69)],INK,3)
        self.line(d,[(x+2,y+2,56),(x+2+dx,y+2,70)],CREAM,2)
        return im

    def equipment(self,label,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        a,c,r,b=rect
        x,y=self.p((a+r)/2,(c+b)/2,4)
        side=self.name=='Side'
        if label=='Amp':
            self.box(d,rect,4,23,'#96938a','#505855')
            l=min(self.p(*pt)[0] for pt in corners(rect))
            right=max(self.p(*pt)[0] for pt in corners(rect))
            base=ORIGIN[1]+self.depth(rect)-3
            panel(d,(l+2,base-13,right-2,base-2),'#666d63',DEEP)
            for ix in range(l+4,right-2,3):
                for iy in range(base-11,base-3,3):
                    d.point((ix,iy),fill='#879083')
            if not side:
                d.line((l+3,base-14,right-3,base-14),fill=GOLD)
        elif label=='Microphone':
            d.line([(x-6,y),(x,y-3),(x+6,y)],fill=INK,width=2)
            d.line((x,y-2,x,y-24),fill='#484e48',width=2)
            d.line((x,y-24,x+4,y-29),fill=INK,width=3)
            d.line((x+2,y-27,x+4,y-29),fill='#c6c7b1',width=2)
        else:
            # Two bouts and a narrow waist, with the endpin resting on the deck.
            sign=-1 if self.name=='Back' else 1
            def pt(u,v):
                return x+round(sign*u*(.55 if side else 1)),y+v
            d.line([pt(0,-5),pt(0,0)],fill=INK,width=2)
            body=[(-3,-24),(-6,-23),(-8,-19),(-5,-16),(-5,-14),(-9,-11),(-9,-7),(-6,-4),(1,-3),(6,-5),(8,-8),(7,-12),(4,-15),(6,-19),(5,-22),(2,-24)]
            d.polygon([pt(*p) for p in body],fill='#b68055',outline='#624d3e')
            d.line([pt(-5,-21),pt(-6,-19),pt(-4,-17)],fill='#dfad77')
            d.line([pt(4,-14),pt(5,-11),pt(3,-10)],fill='#79543e')
            d.line([pt(0,-7),pt(-2,-35)],fill='#584b40',width=3)
            d.line([pt(0,-9),pt(-2,-32)],fill='#c6ab85')
            d.ellipse([min(pt(-5,-38)[0],pt(0,-34)[0]),y-38,max(pt(-5,-38)[0],pt(0,-34)[0]),y-33],fill='#9e704e',outline=INK)
            d.line([pt(-3,-12),pt(2,-12)],fill=GOLD)
        return im


def build(name):
    v=View(name)
    floor=blank()
    fd=ImageDraw.Draw(floor)
    v.poly(fd,[(x,y,0) for x,y in corners((-76,-70,76,88))],'#cbbca7','#9c8e7e')
    v.box(fd,DECK,0,4,OAK,WOOD)
    for y in range(-127,-68,8):
        v.line(fd,[(-57,y,4),(57,y,4)],'#b18a68')
    for x in (-31,0,31):
        v.line(fd,[(x,50,0),(x,86,0)],'#ad9f90')
    shadow=blank()
    sd=ImageDraw.Draw(shadow)
    for dx in range(12):
        for rect in [MAIN,(-72,49,72,74),DECK]:
            sd.polygon([(x+dx,y+round(dx*.65)) for x,y in [v.p(*pt) for pt in corners(rect)]],fill=(58,47,47,44))
    layers=[('Paving',floor,-2,0),('Shadow',shadow,-1,0),('Hall',v.main(),0,v.depth(MAIN))]
    if name=='Front':
        for i,rect in enumerate(PILLARS):
            layers.append((f'PorchPier{i+1}',v.pier(rect),0,v.depth(rect)))
        layers.append(('Marquee',v.frontage(),0,v.depth(PILLARS[0])+1))
    elif name=='Side':
        corner=(48,65,72,74)
        layers.append(('CornerPier',v.pier(corner),0,v.depth(corner)))
    for label,rect in GEAR:
        layers.append((label,v.equipment(label,rect),0,v.depth(rect)))
    for i,rect in enumerate(POSTS):
        layers.append((f'StagePost{i+1}',v.column(rect),0,v.depth(rect)))
    layers.append(('StageRoof',v.canopy(),0,v.depth((-60,-134,60,-67))+1))
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/ibis_club/{name.lower()}.png" id="art"]','',
           f'[node name="IbisClub{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    tiles=[]
    row=0
    for label,im,z,depth in layers:
        if z==0:
            ink_silhouette(im,INK,{DEEP:(SAGE,TEAL,PINE,LIGHT_GREEN),PLUM:(WINE,)})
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
    atlas.save(OUT/f'{name.lower()}.png')
    if name=='Back':
        nodes.insert(3,'[ext_resource type="PackedScene" path="res://buildings/ibis_club/entrance/BarDoor.tscn" id="door"]')
        nodes.extend(['[node name="BarEntrance" parent="." instance=ExtResource("door")]',
                      'position = Vector2(-17,42)',''])
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    solids=[('MainWall',MAIN)]+[(f'PorchSide{i+1}',r) for i,r in enumerate(PILLARS)]+[(f'StagePier{i+1}',r) for i,r in enumerate(POSTS)]+GEAR
    for label,rect in solids:
        points=[v.p(*pt) for pt in corners(rect)]
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in points)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'IbisClub{name}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    def bar_leaf(s):
        s.panel(0,0,20,35,WINE,PLUM)
        s.panel(3,22,17,31,"#925d5d",PLUM)
        s.panel(5,4,15,16,GOLD,PLUM)
        s.panel(7,6,13,14,"#78968b",DEEP)
        s.line([(8,11),(11,8)],IVORY)
        s.line([(16,17),(16,21)],GOLD,2)
    swing_sheet((27,50),(2,10),bar_leaf).save(OUT/"entrance/ibis_leaf.png")
    for direction in ('Front','Back','Side'):
        build(direction)
