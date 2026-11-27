"""Native-pixel elevations of the renovated canal villa and its waterfront plot."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (490,390),(190,197)
HOUSE, UPPER = (-106,-48,106,48),(-94,-36,26,32)
POOL = (-83,-150,12,-86)
INK, EDGE, FRAME = '#6b6259','#8c8173','#3c5653'
WHITE, IVORY, SHADE = '#f3ebd7','#e5dfca','#c7bfac'
ROOF, TEAK, OAK = '#bcb8aa','#987457','#c6a17b'
GLASS, GLEAM = '#618581','#9cb8ac'


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class Villa:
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

    def plane(self,rect,h,color,edge=None):
        self.poly([(*p,h) for p in corners(rect)],color,edge)

    def box(self,rect,lo,hi,top,wall):
        pts=corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*b)[0]:
                self.poly([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],wall,INK)
        self.plane(rect,hi,top,INK)

    def limestone(self,rect,height):
        x,y,r,b=rect
        self.box(rect,0,height,'#ded0b8','#b4a28b')
        for v in range(y+19,b,19):
            self.line([(x+1,v,height),(r-1,v,height)],'#c8bba5')
        for i,v in enumerate(range(y,b,19)):
            for u in range(x+14+(i%2)*16,r,34):
                self.line([(u,v+1,height),(u,min(v+18,b-1),height)],'#c8bba5')

    def pool(self):
        self.layer('PoolTerrace',(-108,-173,108,-46),-2)
        self.limestone((-108,-173,108,-46),3)
        self.box((-87,-154,16,-82),3,5,WHITE,SHADE)
        self.plane(POOL,5,'#579493','#457979')
        self.line([(-81,-148,5),(10,-148,5),(10,-87,5)],'#427e80',2)
        for i,col in enumerate(('#94c2b2','#84b7ad','#73aaa4')):
            x=-81+i*7
            self.plane((x,-148,x+6,-88),5,col)
            self.line([(x+6,-148,5),(x+6,-88,5)],'#6a9f98')
        for x,y,length in [(-75,-121,9),(-66,-100,8),(-53,-138,14),(-38,-113,11),
                           (-24,-142,8),(-19,-98,9),(-9,-127,12),(-57,-93,5),(-48,-120,5)]:
            sx,sy=self.p(x,y,5)
            self.d.line((sx,sy,sx+length//2,sy),fill='#a4d1c0')
            self.d.line((sx+length//2+1,sy-1,sx+length,sy-1),fill='#7fb8ae')
        for a,b in [((-57,-108),(-44,-109)),((-46,-132),(-34,-134)),((-21,-117),(-12,-116))]:
            self.line([(*a,5),((a[0]+b[0])/2,a[1],5),(*b,5)],'#73aaa4')
        self.footprints.append(('PoolWater',POOL))
        self.layer('StreetPaving',(-29,48,124,123),-2)
        self.limestone((96,-76,133,-48),2)
        self.limestone((106,-48,133,78),2)
        self.limestone((-24,52,133,78),2)
        self.limestone((-13,78,20,128),2)
        self.box((-31,47,44,63),0,4,'#d5b299','#b29a82')

    def dock(self):
        self.layer('PrivateBerth',(-40,-238,73,-166),-1)
        for rect,cross in [((49,-208,73,-166),True),((-40,-238,73,-208),False)]:
            self.box(rect,0,5,'#c3a583',TEAK)
            x,y,r,b=rect
            if cross:
                for v in range(y+6,b,6):
                    self.line([(x+1,v,5),(r-1,v,5)],'#ab8d70')
            else:
                for u in range(x+6,r,6):
                    self.line([(u,y+1,5),(u,b-1,5)],'#ab8d70')
        for i,x in enumerate((-31,36)):
            rect=(x-3,-235,x+3,-229)
            self.layer('MooringPost'+str(i+1),rect)
            self.box(rect,1,14,'#d7d1bb','#8c978d')
            self.box((x-4,-236,x+4,-228),13,16,'#d7d4bf','#9ca498')
            self.footprints.append(('Cleat'+str(i+1),rect))

    def chair(self,cx):
        rect=(cx-8,-131,cx+8,-94)
        self.layer('Sunbed'+str(cx),rect)
        self.box(rect,3,6,'#bba98e','#877d6f')
        for x in (cx-7,cx+7):
            self.line([(x,-130,5),(x,-122,16),(x,-114,8),(x,-96,8),(x,-95,4)],INK,2)
        self.box((cx-8,-116,cx+8,-94),6,9,'#d99d83','#ba8370')
        self.poly([(cx-8,-116,9),(cx+8,-116,9),(cx+8,-129,19),(cx-8,-129,19)],'#d18f78',INK)
        self.line([(cx-7,-127,18),(cx+7,-127,18)],'#e7b79c')
        self.line([(cx-7,-114,9),(cx+7,-114,9)],'#e8b99e')
        self.footprints.append(('Sunbed'+str(cx),rect))

    def glass(self,x,y,w,h,n,interior=False,plant=False):
        d=self.d
        l,r,t=x-w//2,x+w//2,y-h
        d.rectangle((l-1,t-1,r+1,y+2),fill=SHADE,outline=EDGE)
        d.rectangle((l,t,r,y),fill=GLASS,outline=FRAME)
        if interior:
            a=l+w//4
            d.rectangle((a,y-7,a+13,y-2),fill='#99aca0')
            d.rectangle((a+1,y-9,a+12,y-6),fill='#a2b2a3')
            if plant:
                px=r-16
                for dx,dy in [(-7,-13),(-3,-18),(6,-15)]:
                    d.polygon([(px,y-7),(px+dx//2-1,y-13),(px+dx,y+dy),(px+dx//2+1,y-10)],fill='#8ba180')
                d.rectangle((px-3,y-6,px+3,y-2),fill='#c0bba0')
            else:
                d.line((r-13,y-3,r-13,y-12),fill='#acb4a2')
                d.polygon([(r-16,y-15),(r-11,y-15),(r-9,y-11),(r-18,y-11)],fill='#c0bf9f')
            for a in [l+2,r-6]:
                d.rectangle((a,t+1,a+4,y-2),fill='#ddd5b9')
                d.line((a+2,t+2,a+2,y-2),fill='#c3bca4')
        for i in range(n):
            a=l+round(i*w/n)
            if i:
                d.line((a,t,a,y),fill=FRAME,width=2)
            if w/n>13:
                d.line((a+7,t+10,a+13,t+4),fill=GLEAM)
                d.line((a+10,t+10,a+14,t+6),fill='#80a198')
        d.line((l,y+1,r,y+1),fill='#536a60')

    def room(self,rect,lo,hi,upper=False):
        x,y,r,b=rect
        self.box(rect,lo,hi,IVORY,IVORY)
        if self.view=='Side':
            face=lambda u,h:(r,u,h)
        else:
            wall=b if self.view=='Front' else y
            face=lambda u,h:(u,wall,h)
        if upper:
            panes=[(-33,85,27,4)] if self.view!='Side' else [(1,48,27,3)]
            for u,w,h,n in panes:
                self.glass(*self.p(*face(u,lo+5)),w,h,n,True,True)
        elif self.view=='Front':
            self.glass(*self.p(*face(-70,26)),58,17,3,True)
            self.glass(*self.p(*face(77,24)),46,19,3)
            cx,base=self.p(*face(0,4))
            d=self.d
            d.rectangle((cx-15,base-44,cx+15,base),fill='#a49985',outline=EDGE)
            d.rectangle((cx-10,base-40,cx+10,base),fill='#aa815c',outline=INK)
            for dx in (-7,-3,2,6):
                d.line((cx+dx,base-38,cx+dx,base-2),fill='#bf976b')
            d.rectangle((cx+5,base-22,cx+6,base-13),fill='#d3cbb7')
            d.rectangle((cx-4,base-47,cx+4,base-44),fill=WHITE,outline=INK)
            x1,b1=self.p(*face(-37,4))
            d.rectangle((x1,b1-45,x1+18,b1),fill='#826950')
            for a in range(x1+1,x1+18,4):
                d.line((a,b1-44,a,b1-1),fill=OAK,width=2)
        elif self.view=='Back':
            self.glass(*self.p(*face(-21,5)),131,39,5,True)
            self.glass(*self.p(*face(83,8)),40,36,2,True,True)
        else:
            self.glass(*self.p(*face(-24,8)),46,36,2,True)
            self.glass(*self.p(*face(23,20)),11,26,1)
        outer=(x-4,y-4,r+4,b+4)
        self.box(outer,hi-2,hi+5,WHITE,IVORY)
        self.plane((x-1,y-1,r+1,b+1),hi+5,ROOF,EDGE)
        self.line([(x,y,hi+5),(x,b,hi+5)],'#cfcabc')
        self.line([(x,y,hi+5),(r,y,hi+5)],'#a69f90')
        for seam in range(x+27,r,52):
            self.line([(seam,y+2,hi+5),(seam,b-2,hi+5)],'#b3ad9f')

    def house(self):
        self.layer('HouseShadow',HOUSE,-1)
        self.poly([(x+8,y+9,0) for x,y in corners(HOUSE)],(66,65,56,43))
        self.layer('Residence',HOUSE)
        self.room(HOUSE,0,67)
        self.d.polygon([(sx+5,sy+3) for sx,sy in (self.p(*pt,72) for pt in corners(UPPER))],fill='#aaa697')
        self.room(UPPER,72,119,True)
        self.footprints.append(('HouseWall',HOUSE))
        fin=(18,47,38,56)
        self.layer('CoralStoneFin',fin)
        self.box(fin,0,77,'#e3cbb0','#cfb394')
        if self.view=='Front':
            a,b=self.p(18,56,2)
            for j in range(6):
                yy=b-9*j-5
                pts=[(a+1,yy),(a+7,yy-1),(a+11,yy+1),(a+19,yy)]
                self.d.line(pts,fill='#bba38b')
                xx=a+6+(j%2)*6
                self.d.line((xx,yy-7,xx+1,yy-2),fill='#bba38b')
        self.footprints.append(('StoneFin',fin))

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/canal_villa/{v.lower()}.png" id="art"]','',
               f'[node name="CanalVilla{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='HouseShadow':
                ink_silhouette(im,INK,{'#456e6e':('#94c2b2','#518d8e'),EDGE:(WHITE,IVORY,SHADE)})
            l,t,r,b=im.getbbox()
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1],name
            tile=im.crop((l,t,r,b))
            rows.append((tile,offset))
            nodes.extend([f'[node name="{name}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                          'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {offset}, {r-l}, {b-t})',''])
            offset+=tile.height+2
        atlas=Image.new('RGBA',(max(im.width for im,_ in rows),offset-2))
        for im,y in rows:
            atlas.paste(im,(0,y))
        atlas.save(OUT/f'{v.lower()}.png')
        nodes.extend(['[node name="Exterior" type="StaticBody2D" parent="."]',''])
        for name,rect in self.footprints:
            pts=[self.p(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            nodes.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Exterior"]',f'polygon = PackedVector2Array({coords})',''])
        (OUT/f'CanalVilla{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for orientation in ('Front','Back','Side'):
        villa=Villa(orientation)
        villa.pool()
        villa.dock()
        for lounger in (33,83):
            villa.chair(lounger)
        villa.house()
        villa.save()
