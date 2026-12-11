"""Draw a mid-century bungalow and its drive-through carport at game resolution."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
from surface_wear import rain, mark

SIZE, ORIGIN = (340,290), (170,166)
HOUSE = (-124,-66,32,44)
LIVING = (-124,44,-22,66)
SCREEN = (9,60,32,65)
POSTS = [(115,-62,120,-57),(115,56,120,61)]
INK, DEEP = '#635b53', '#354f50'
TEAL, STEEL = '#577d7b', '#85a19a'
WALL, SHADE, PLINTH = '#d8c8b0', '#bcae9c', '#a69b8d'
CREAM, WHITE = '#e8d5b2', '#f6e7ca'
GLASS, GLINT = '#658481', '#9cb4a7'
HONEY, OCHRE = '#b58451', '#d0a06a'
TERRA, TILE = '#bb8171', '#d9a088'


def blank():
    return Image.new('RGBA',SIZE)


def corners(box):
    x,y,r,b=box
    return [(x,y),(r,y),(r,b),(x,b)]


def panel(d,box,fill,edge=INK):
    d.rectangle(box,fill=fill,outline=edge)


def pivot_window(d,l,t,r,b,panes,curtains=False):
    panel(d,(l,t,r,b),CREAM)
    panel(d,(l+2,t+2,r-2,b-2),GLASS,DEEP)
    for i in range(panes):
        a=l+2+round(i*(r-l-4)/panes)
        c=l+2+round((i+1)*(r-l-4)/panes)
        d.line((a+5,b-7,a+14,b-16),fill=GLINT)
        if curtains:
            if i in (0,panes-1):
                start=a+2 if i==0 else c-8
                for dx in (0,3,6):
                    d.rectangle((start+dx,t+4,start+dx+1,b-6-(dx//3)%2),fill=WHITE)
                    d.line((start+dx+2,t+5,start+dx+2,b-7),fill='#c7bea3')
        else:
            d.line((a+1,t+8,c-1,t+8),fill=CREAM,width=2)
        if i:
            d.line((a,t+2,a,b-2),fill=CREAM,width=2)
    panel(d,(l-1,b,r+1,b+3),CREAM)
    d.line((l,b+1,r,b+1),fill=WHITE)


def recessed_door(d,x,b):
    t=b-45
    panel(d,(x-12,t,x+12,b),CREAM)
    panel(d,(x-10,t+2,x+10,b-1),HONEY)
    d.line((x-8,t+3,x-8,b-2),fill=OCHRE)
    for dx,dy in [(-6,9),(-1,16),(4,23)]:
        panel(d,(x+dx-1,t+dy-1,x+dx+5,t+dy+5),CREAM)
        d.rectangle((x+dx,t+dy,x+dx+3,t+dy+3),fill=GLASS)
        d.point((x+dx+1,t+dy+1),fill=GLINT)
    d.ellipse((x-8,b-18,x-5,b-15),fill='#d2b482',outline=INK)
    d.line((x-7,b-4,x+7,b-4),fill='#a6774b')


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

    def poly(self,d,points,fill,edge=INK):
        d.polygon([self.p(*pt) for pt in points],fill=fill,outline=edge)

    def line(self,d,points,fill,width=1):
        d.line([self.p(*pt) for pt in points],fill=fill,width=width)

    def box(self,d,rect,lo,hi,top,side):
        pts=corners(rect)
        for a,c in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,lo),(*c,lo),(*c,hi),(*a,hi)],side)
        self.poly(d,[(*pt,hi) for pt in pts],top)

    def block(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        self.box(d,rect,0,80,WALL,SHADE if self.name=='Side' else WALL)
        l=min(self.p(*pt)[0] for pt in corners(rect))
        r=max(self.p(*pt)[0] for pt in corners(rect))
        b=ORIGIN[1]+self.depth(rect)
        d.rectangle((l+1,b-5,r-1,b-1),fill=PLINTH)
        d.line((l+1,b-6,r-1,b-6),fill='#b8a996')
        if self.name=='Front' and rect==LIVING:
            pivot_window(d,l+10,b-43,r-11,b-17,3,True)
            # The middle pane has been reglazed. Glazing putty follows the rebate.
            d.rectangle((l+40,b-40,l+58,b-20),fill="#758d87")
            d.line((l+41,b-23,l+47,b-29),fill="#a5b6a6")
            d.line((l+40,b-20,l+58,b-20),fill="#b5b7a2")
            rain(im,(l,b),13,-13)
        elif self.name=='Front' and rect==HOUSE:
            x,y=self.p(-5,44)
            d.rectangle((x-18,y-57,r-1,y-5),fill=SHADE)
            recessed_door(d,x,y-3)
            d.line((x-7,y-18,x-4,y-17),fill="#c8a473")
            d.rectangle((x-8,y-8,x+7,y-5),fill="#a7aba0")
            d.line((x-7,y-8,x+6,y-8),fill="#c6c7b4")
        elif self.name=='Back' and rect==HOUSE:
            x,y=self.p(6,-66)
            panel(d,(x-12,y-44,x+12,y-2),CREAM)
            panel(d,(x-9,y-41,x+9,y-3),'#9e9d8a')
            for top,bt in [(y-38,y-20),(y-17,y-6)]:
                panel(d,(x-7,top,x+7,bt),'#758178',DEEP)
                for yy in range(top+2,bt,3):
                    for xx in range(x-5+yy%2,x+6,3):
                        d.point((xx,yy),fill='#89958a')
            d.rectangle((x+7,y-24,x+8,y-19),fill=WHITE)
            pivot_window(d,l+60,b-43,r-14,b-24,2)
            rain(im,(l,b),64,-19)
            d.rectangle((x-8,y-10,x+8,y-5),fill="#939d93")
            d.point((x-7,y-9),fill="#68776f")
        elif self.name=='Side' and rect==HOUSE:
            # Seen through the eastern opening, the reel lies clear of the parking bay.
            pivot_window(d,l+44,b-44,l+78,b-27,1)
            x,y=l+24,b-17
            panel(d,(x-8,y-7,x+8,y+6),CREAM)
            d.ellipse((x-7,y-8,x+7,y+7),fill='#718775',outline=DEEP)
            d.ellipse((x-5,y-6,x+5,y+5),outline='#a1ad8c')
            d.ellipse((x-3,y-4,x+3,y+3),outline=DEEP)
            d.line([(x+5,y+3),(x+5,y+11),(x+3,y+13)],fill=DEEP,width=2)
            d.point((x+3,y+13),fill='#cbb074')
            rain(im,(x,y),0,8)
        return im

    def breeze_blocks(self):
        im=blank()
        d=ImageDraw.Draw(im)
        self.box(d,SCREEN,0,48,WHITE,CREAM)
        if self.name=='Side':
            return im
        l=min(self.p(*pt)[0] for pt in corners(SCREEN))
        b=ORIGIN[1]+self.depth(SCREEN)
        for row in range(3):
            for col in range(2):
                x=l+6+col*11
                y=b-31+row*12
                hole=[(x,y-4),(x+4,y),(x,y+4),(x-4,y)]
                d.polygon(hole,fill=(0,0,0,0),outline='#a29580')
                d.line((x-4,y,x,y-4),fill='#807968')
            if row<2:
                d.line((l+1,y+6,l+22,y+6),fill='#c3b197')
        d.line((l+12,b-36,l+12,b-2),fill='#c3b197')
        return im

    def column(self,rect):
        im=blank()
        d=ImageDraw.Draw(im)
        self.box(d,rect,0,78,STEEL,TEAL)
        l=min(self.p(*pt)[0] for pt in corners(rect))
        b=ORIGIN[1]+self.depth(rect)
        d.line((l+1,b-60,l+1,b-2),fill=STEEL)
        self.box(d,(rect[0]-1,rect[1]-1,rect[2]+1,rect[3]+1),0,2,TEAL,DEEP)
        mark(im,(l,b),1,-8,".bb bbb sbb ssb",{"b":"#818675","s":"#987961"})
        return im

    def roof(self):
        im=blank()
        d=ImageDraw.Draw(im)
        a,b,c,e=[(*pt,82) for pt in corners((-128,-70,125,71))]
        n,s=(-52,-50,108),(-52,48,108)
        # Horizontal rows follow the slope of each hip and meet along its diagonal flashing.
        faces=[(a,b,n,n),(b,c,s,n),(c,e,s,s),(e,a,n,s)]
        colors={'Front':['#a7b0a5','#9eaa9e','#b0b8a9','#c0c7b8'],
                'Back':['#afb7ab','#bcc4b5','#a9b2a7','#9da99d'],
                'Side':['#9ba99c','#aeb9aa','#bac3b3','#a0ac9f']}[self.name]
        def lerp(u,v,t):
            return tuple(a+(b-a)*t for a,b in zip(u,v))
        ordered=sorted(zip(faces,colors),key=lambda pair:sum(self.p(*q[:2])[1] for q in pair[0]))
        for (u,v,w,z),color in ordered:
            self.poly(d,[u,v,w,z],color)
            for t in (.22,.46,.70):
                aa,bb=lerp(u,z,t),lerp(v,w,t)
                self.line(d,[aa,bb],'#8c9b90')
                self.line(d,[lerp(u,z,t+.025),lerp(v,w,t+.025)],'#c7cebd')
        for u,v in [(a,n),(b,n),(c,s),(e,s),(n,s)]:
            self.line(d,[u,v],'#d1d5c5',2)
        ring=[a,b,c,e]
        for u,v in zip(ring,ring[1:]+ring[:1]):
            if self.p(*u)[0]>self.p(*v)[0]:
                self.poly(d,[u,v,(v[0],v[1],76),(u[0],u[1],76)],TEAL,DEEP)
                self.line(d,[(u[0],u[1],80),(v[0],v[1],80)],STEEL)
        return im

    def paving(self):
        im=blank()
        d=ImageDraw.Draw(im)
        # Narrow driveway joins the public sidewalk. Expansion joints continue under the car.
        self.poly(d,[(x,y,0) for x,y in corners((33,-68,123,135))],'#c8c1af','#a59b89')
        for y in (-65,-6,59,121):
            self.line(d,[(34,y,0),(122,y,0)],'#ada695')
        self.poly(d,[(x,y,0) for x,y in corners((30,71,53,77))],'#c8c1af',None)
        self.box(d,(-23,43,33,79),0,3,TILE,TERRA)
        for x in range(-13,32,12):
            self.line(d,[(x,45,3),(x,78,3)],'#bb8b76')
        self.line(d,[(-21,63,3),(32,63,3)],'#b78775')
        self.box(d,(-9,-83,22,-65),0,3,'#c4bcab','#a59b89')
        return im


def build(name):
    v=View(name)
    shadow=blank()
    sd=ImageDraw.Draw(shadow)
    for dx in range(10):
        sd.polygon([(x+dx,y+round(dx*.65)) for x,y in [v.p(*pt) for pt in corners((-125,-66,121,65))]],fill=(60,57,52,46))
    layers=[('Paving',v.paving(),-2,0),('Shade',shadow,-1,0)]
    for label,rect in [('House',HOUSE),('LivingRoom',LIVING)]:
        layers.append((label,v.block(rect),0,v.depth(rect)))
    layers.append(('EntryScreen',v.breeze_blocks(),0,v.depth(SCREEN)))
    for i,rect in enumerate(POSTS):
        layers.append((f'CarportPost{i+1}',v.column(rect),0,v.depth(rect)))
    layers.append(('ContinuousRoof',v.roof(),0,v.depth((-128,-70,125,71))+1))
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/carport_bungalow/{name.lower()}.png" id="art"]','',
           f'[node name="CarportBungalow{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    tiles=[]
    row=0
    for label,im,z,depth in layers:
        if z==0:
            ink_silhouette(im,INK,{DEEP:(TEAL,STEEL),'#858d82':('#c7cebd','#d1d5c5')})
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
    footprints=[('MainWall',HOUSE),('LivingWall',LIVING),('ScreenWall',SCREEN)]+[(f'Pier{i+1}',r) for i,r in enumerate(POSTS)]
    for label,rect in footprints:
        pts=[v.p(*pt) for pt in corners(rect)]
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'CarportBungalow{name}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
