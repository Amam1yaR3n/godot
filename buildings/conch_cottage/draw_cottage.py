"""Conch cottage: native pixel elevations projected from a shared timber frame."""
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (356, 320), (178, 193)
HOUSE = (-62,-76,62,76)
DECK = (-63,76,63,112)
BARREL = (63,-70,79,-54)
RAILS = [(-62,108,-17,112),(17,108,62,112),(-62,76,-59,110),(59,76,62,110)]
POSTS = [(x-2,108,x+2,112) for x in (-60,-18,18,60)]
INK, DARK = '#675d54', '#415d56'
CREAM, WHITE, SEAM = '#e9d8b9', '#f8ead1', '#ccbaa0'
TEAL, LIGHT_TEAL, GLASS = '#60867b', '#86a595', '#587675'
MINT, MINT_SHADOW = '#adc4ac', '#7f9c8d'
METAL, STEEL, SILVER = '#c1c0bb', '#9da4a5', '#d9d8cb'
CORAL, ROSE = '#ca8776', '#a16c60'
WOOD, OAK = '#a78669', '#c6ab8a'


def blank():
    return Image.new('RGBA', SIZE)


def corners(box):
    l,t,r,b=box
    return [(l,t),(r,t),(r,b),(l,b)]


def panel(d,box,color,edge=INK):
    d.rectangle(box,fill=color,outline=edge)


def window(d,cx,b,w,shutters=True):
    l=cx-w//2
    r=l+w
    t=b-30
    panel(d,(l,t,r,b),CREAM)
    panel(d,(l+3,t+3,r-3,b-3),GLASS,DARK)
    for y in (t+6,t+19):
        d.line((l+5,y+4,l+10,y-1),fill='#9eb4a6')
    if not shutters:
        for x in range(l+4,r-3,5):
            d.rectangle((x,t+15,min(x+4,r-4),b-4), fill=WHITE)
            d.line((x,t+16,x,b-5),fill='#c7b79c')
    d.line((l+2,t+14,r-2,t+14),fill=WHITE,width=2)
    panel(d,(l-2,t-2,r+2,t+1),WHITE)
    panel(d,(l-2,b-1,r+2,b+2),CREAM)
    if shutters:
        for a,c in [(l-7,l-1),(r+1,r+7)]:
            panel(d,(a,t+2,c,b-1),TEAL,DARK)
            for y in range(t+5,b-3,4):
                d.line((a+1,y,c-1,y),fill=LIGHT_TEAL)
                d.line((a+1,y+1,c-1,y+1),fill='#537569')


def door(d,x,b,screen=False):
    t=b-43
    panel(d,(x-13,t-2,x+13,b),CREAM)
    panel(d,(x-10,t+1,x+10,b-1),TEAL if screen else CORAL,DARK if screen else ROSE)
    panel(d,(x-14,t-3,x+14,t),WHITE)
    if screen:
        for top,bottom in ((t+4,t+22),(t+26,b-4)):
            panel(d,(x-7,top,x+7,bottom),'#6d8076',DARK)
            for yy in range(top+2,bottom,3):
                for xx in range(x-5+(yy%2),x+6,3):
                    d.point((xx,yy),fill='#849386')
    else:
        for dx in (-7,1):
            for yy,h in [(t+4,17),(t+25,12)]:
                panel(d,(x+dx,yy,x+dx+5,yy+h),'#bc7a69',ROSE)
                d.line((x+dx+1,yy+1,x+dx+4,yy+1),fill='#dfa78a')
    d.rectangle((x+7,b-21,x+9,b-19),fill='#eed295' if not screen else CREAM)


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

    def box(self,d,rect,lo,hi,top,face):
        pts=corners(rect)
        for a,c in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,lo),(*c,lo),(*c,hi),(*a,hi)],face)
        self.poly(d,[(*a,hi) for a in pts],top)

    def roof(self,d):
        # Standing seams run from ridge to gutter. Rotate the roof, keep the light screen-left.
        slopes=[(-67,0,86,128),(0,67,128,86)]
        slopes.sort(key=lambda s:self.p((s[0]+s[1])/2,0)[1])
        for x,r,z,h in slopes:
            left=self.p(x,0)[0]<self.p(r,0)[0]
            lit=(x<0)==left if self.name!='Side' else x<0
            self.poly(d,[(x,-80,z),(r,-80,h),(r,80,h),(x,80,z)],METAL if lit else STEEL)
            for y in range(-71,80,16):
                self.line(d,[(x,y,z),(r,y,h)],'#89908e')
                self.line(d,[(x,y+2,z),(r,y+2,h)],SILVER if lit else '#b6bcb5')
        self.line(d,[(0,-81,129),(0,81,129)],INK,3)
        self.line(d,[(0,-80,129),(0,80,129)],SILVER,2)

    def wall(self):
        im=blank()
        d=ImageDraw.Draw(im)
        l=min(self.p(*pt)[0] for pt in corners(HOUSE))
        r=max(self.p(*pt)[0] for pt in corners(HOUSE))
        b=ORIGIN[1]+self.depth(HOUSE)
        panel(d,(l,b-69,r,b-6),CREAM)
        for y in range(b-64,b-7,6):
            d.line((l+1,y,r-1,y),fill=SEAM)
        for x in (l+1,r-3):
            d.rectangle((x,b-66,x+2,b-7),fill=WHITE)
        panel(d,(l,b-7,r,b-1),'#879c8a')
        for x in (l+2,(l+r)//2,r-5):
            panel(d,(x,b-7,x+3,b),'#a49c88')
        if self.name=='Front':
            door(d,ORIGIN[0],b-6)
            for x in (-40,40):
                window(d,ORIGIN[0]+x,b-17,19)
            # The floorboards meet the sill and cover the front foundation.
            d.rectangle((l,b-5,r,b),fill=(0,0,0,0))
        elif self.name=='Back':
            door(d,ORIGIN[0]+28,b-6,True)
            window(d,ORIGIN[0]-26,b-20,32,False)
        else:
            for x in (l+41,r-45):
                window(d,x,b-19,25)
        if self.name!='Side':
            y=76 if self.name=='Front' else -76
            self.poly(d,[(-62,y,83),(0,y,125),(62,y,83)],CREAM)
            for h in range(87,121,6):
                a=round((125-h)*62/42)
                self.line(d,[(-a,y,h),(a,y,h)],SEAM)
            cx,cy=self.p(0,y,94)
            if self.name=='Front':
                d.pieslice((cx-13,cy-13,cx+13,cy+13),180,360,fill=WHITE,outline=INK)
                d.pieslice((cx-10,cy-10,cx+10,cy+10),180,360,fill=TEAL)
                for angle in (30,60,90,120,150):
                    rad=angle*pi/180
                    d.line((cx,cy,cx+round(10*cos(rad)),cy-round(10*sin(rad))),fill=WHITE)
                panel(d,(cx-14,cy,cx+14,cy+2),CREAM)
            else:
                panel(d,(cx-9,cy-8,cx+9,cy+3),WHITE)
                for yy in (cy-5,cy-2,cy+1):
                    d.line((cx-6,yy,cx+6,yy),fill='#918e7e')
        self.roof(d)
        if self.name!='Side':
            y=80 if self.name=='Front' else -80
            for x,r,z,h in [(-67,0,86,128),(0,67,128,86)]:
                self.poly(d,[(x,y,z),(r,y,h),(r,y,h-4),(x,y,z-4)],WHITE)
        else:
            self.box(d,(62,-80,67,80),82,86,SILVER,'#bcb9a8')
        return im

    def awning(self):
        im=blank()
        d=ImageDraw.Draw(im)
        ring=[(-65,75,86),(65,75,86),(65,113,80),(-65,113,80)]
        for a,c in zip(ring,ring[1:]+ring[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[a,c,(c[0],c[1],c[2]-4),(a[0],a[1],a[2]-4)],CREAM)
        self.poly(d,ring,MINT)
        for x in range(-58,64,15):
            self.line(d,[(x,76,86),(x,112,80)],MINT_SHADOW)
            self.line(d,[(x+1,76,86),(x+1,112,80)],'#c9d4bb')
        return im

    def post(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        x,y,r,b=rect
        self.box(d,rect,6,78,WHITE,CREAM)
        for z in (7,24,70):
            self.box(d,(x-1,y-1,r+1,b),z,z+3,WHITE,CREAM)
        # Scalloped brackets with a small open notch and a curl at the tip.
        for sign in (-1,1):
            if (x<-55 and sign<0) or (x>55 and sign>0):
                continue
            edge=x if sign<0 else r
            shape=[(0,77),(12,77),(12,73),(9,72),(8,74),(6,73),(6,69),(2,65),(0,65)]
            self.poly(d,[(edge+n*sign,y+2,h) for n,h in shape],WHITE)
        return im

    def rail(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        l,t,r,b=rect
        for z in (9,25):
            self.box(d,rect,z,z+3,WHITE,CREAM)
        if r-l>b-t:
            balusters=[(x,t+1,x+3,b-1) for x in range(l+4,r-2,7)]
        else:
            balusters=[(l,y,r,y+3) for y in range(t+5,b-2,7)]
        # Rail caps are wider than the balusters and keep a continuous top edge.
        for bar in balusters:
            self.box(d,bar,12,25,CREAM,'#d4c4a8')
        return im

    def barrel(self):
        im=blank()
        d=ImageDraw.Draw(im)
        x,y=self.p(71,-62)
        pipe=[(62,-76,85),(65,-76,78),(65,-76,29),(70,-65,23),(70,-65,20)]
        self.line(d,pipe,INK,4)
        self.line(d,pipe,STEEL,2)
        d.rounded_rectangle((x-8,y-16,x+8,y),3,fill=WOOD,outline=INK)
        for dx in (-4,1,5):
            d.line((x+dx,y-13,x+dx,y-2),fill='#8f7156')
        for yy in (y-13,y-4):
            d.line((x-7,yy,x+7,yy),fill='#676f67',width=2)
        d.ellipse((x-8,y-20,x+8,y-13),fill=OAK,outline=INK)
        d.ellipse((x-5,y-18,x+5,y-15),fill='#656d60')
        self.line(d,[(70,-65,24),(70,-65,21)],STEEL,2)
        return im


def build(name):
    v=View(name)
    floor=blank()
    d=ImageDraw.Draw(floor)
    # The porch and steps sit on the ground layer so feet stay visible on approach.
    v.box(d,DECK,0,7,OAK,MINT_SHADOW)
    for y in range(79,111,6):
        v.line(d,[(-62,y,7),(62,y,7)],'#b2977c')
    for box,h in [((-17,111,17,126),2),((-17,111,17,119),5),
                  ((-45,-93,-11,-75),3),((-45,-85,-11,-75),6)]:
        v.box(d,box,0,h,OAK,WOOD)
    for y in (131,146):
        v.box(d,(-12,y,12,y+9),0,1,'#c8baa1','#ae9d84')
    shadow=blank()
    sd=ImageDraw.Draw(shadow)
    for dx in range(11):
        for rect in (HOUSE,DECK):
            sd.polygon([(x+dx,y+round(dx*.7)) for x,y in [v.p(*pt) for pt in corners(rect)]],fill=(59,51,48,42))
    layers=[('PorchDeck',floor,-2,0),('Shade',shadow,-1,0),('House',v.wall(),0,v.depth(HOUSE))]
    for i,rect in enumerate(RAILS):
        layers.append((f'Rail{i+1}',v.rail(rect),0,v.depth(rect)))
    for i,rect in enumerate(POSTS):
        layers.append((f'Column{i+1}',v.post(rect),0,v.depth(rect)))
    layers.extend([('RainBarrel',v.barrel(),0,v.depth(BARREL)),('PorchRoof',v.awning(),0,v.depth((-65,75,65,113))+1)])
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/conch_cottage/{name.lower()}.png" id="art"]','',
           f'[node name="ConchCottage{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    row=0
    tiles=[]
    for label,im,z,depth in layers:
        if z==0:
            ink_silhouette(im,INK,{DARK:(TEAL,GLASS,MINT_SHADOW),'#767e7e':(STEEL,METAL,SILVER)})
        l,t,r,b=im.getbbox()
        assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
        tile=im.crop((l,t,r,b))
        tiles.append((tile,row))
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                      'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                      'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
        row+=tile.height+2
    atlas=Image.new('RGBA',(max(tile.width for tile,_ in tiles),row-2))
    for tile,y in tiles:
        atlas.paste(tile,(0,y))
    atlas.save(OUT/f'{name.lower()}.png')
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,rect in [('House',HOUSE),('WaterButt',BARREL)]+[(f'PorchRail{i+1}',r) for i,r in enumerate(RAILS)]:
        pts=[v.p(*pt) for pt in corners(rect)]
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'ConchCottage{name}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
