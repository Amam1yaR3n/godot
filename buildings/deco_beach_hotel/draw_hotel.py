"""Native pixel art for the three-storey Art Deco beach hotel."""
from math import cos, sin, pi
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (420,410), (204,274)
INK, DARK = '#605e57', '#455b59'
IVORY, CHALK, SAND = '#e8d9bb', '#f4e8ce', '#cdbda4'
CORAL, SALMON, RUST = '#cb8d79', '#e3a98d', '#9d7163'
SEA, MINT, GLASS = '#638982', '#a7bdab', '#74918f'
BRASS, GOLD = '#ae986f', '#deca99'
SHELL = (-87,-44,87,43)
ARC = 25*pi/2


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class BeachHotel:
    def __init__(self,view):
        self.view=view
        self.layers=[]
        self.footprints=[]

    def p(self,x,y,z=0):
        # Keep the street threshold in place as the guest wing gains room depth.
        x *= 1.22
        y = 43 + (y - 43) * 1.35
        z = 1.21 * z + 0.15 * max(0, z - 50)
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

    @staticmethod
    def wall(u,z,offset=0):
        """Unroll the south facade, quarter-circle and east facade into one strip."""
        if u<=149:
            return -87+u,43+offset,z
        if u<149+ARC:
            angle=(u-149)/25
            return 62+(25+offset)*sin(angle),18+(25+offset)*cos(angle),z
        return 87+offset,18-(u-149-ARC),z

    @staticmethod
    def stations(left,right):
        return [left]+[u for u in [149+i*ARC/10 for i in range(11)] if left<u<right]+[right]

    def perimeter(self,offset=0):
        curve=[self.wall(149+i*ARC/10,0,offset)[:2] for i in range(11)]
        return [(-87-offset,-44-offset),(87+offset,-44-offset)]+curve[::-1]+[(-87-offset,43+offset)]

    def extrude(self,pts,bottom,top,cap,side):
        # The curve is shaded in groups, without seams at polygon boundaries.
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*b)[0]:
                self.poly([(*a,bottom),(*b,bottom),(*b,top),(*a,top)],side)
        self.poly([(*q,top) for q in pts],cap)

    def strip(self,left,right,lo,hi,offset,color):
        for a,b in zip(self.stations(left,right),self.stations(left,right)[1:]):
            pa=self.wall(a,lo,offset)
            pb=self.wall(b,lo,offset)
            if self.p(*pa)[0]<self.p(*pb)[0]:
                self.poly([pa,pb,self.wall(b,hi,offset),self.wall(a,hi,offset)],color)

    def eyebrow(self,left,right,z,reach,cap,edge):
        stops=self.stations(left,right)
        for a,b in zip(stops,stops[1:]):
            near_a,near_b=self.wall(a,z,reach),self.wall(b,z,reach)
            if self.p(*near_a)[0]>=self.p(*near_b)[0]:
                continue
            low_a,low_b=self.wall(a,z-3,reach),self.wall(b,z-3,reach)
            self.poly([self.wall(a,z),self.wall(b,z),near_b,near_a],cap)
            self.poly([near_a,near_b,low_b,low_a],edge)
            self.line([near_a,near_b],cap)
            self.line([low_a,low_b],RUST if edge==CORAL else '#a39986')

    def groundwork(self):
        self.layer('Forecourt',(-99,-58,98,85),-2)
        self.extrude(self.perimeter(8),0,2,'#cbbfaa','#b9aa94')
        court=[(-43,39),(43,39),(43,69),(35,79),(-35,79),(-43,69)]
        self.extrude(court,0,2,'#d5c7ad','#b9ad98')
        for x in (-31,-15,15,31):
            self.line([(x*.35,48,2),(x,74,2)],'#b2bba9')
        self.line([(-36,68,2),(-30,74,2),(30,74,2),(36,68,2)],'#bda08c',2)
        self.layer('Shade',(-87,-44,99,78),-1)
        self.poly([(x+7,y+6,2) for x,y in self.perimeter()],(66,65,52,53))
        self.poly([(-27,45,2),(34,45,2),(32,69,2),(24,74,2),(-23,74,2),(-29,69,2)],(69,71,61,43))

    def glazing(self,left,right,lo,hi,panels):
        self.strip(left-2,right+2,lo-2,hi+2,.5,'#a99879')
        self.strip(left,right,lo,hi,1,GLASS)
        for i in range(panels):
            a=left+(right-left)*i/panels
            b=left+(right-left)*(i+1)/panels
            p1=self.wall(a+1,lo,1)
            p2=self.wall(b-1,lo,1)
            if self.p(*p1)[0]>=self.p(*p2)[0]:
                continue
            self.poly([self.wall(a+1,hi-11,1),self.wall(a+3,hi-11,1),
                       self.wall(min(b-1,a+12),hi-2,1),self.wall(min(b-3,a+8),hi-2,1)],'#aec2b4')
            self.line([self.wall(a,lo,1),self.wall(a,hi,1)],DARK,2)
            self.line([self.wall(a+.8,lo+1,1),self.wall(a+.8,hi-1,1)],BRASS)
        self.strip(left,right,lo,lo+1,1,DARK)
        self.eyebrow(left-2,right+2,lo-2,2.5,CHALK,'#c7b69d')

    def back(self):
        at=lambda x,z:(x,-44,z)
        for z in (53,94,133):
            self.line([at(-85,z),at(85,z)],'#c7b99f')
        for lo,hi in [(13,37),(63,84),(104,125)]:
            for x,r in [(-79,-55),(-12,13),(31,67)]:
                if x==-79 and lo==13: continue
                self.face(at,x-2,lo-2,r+2,hi+2,BRASS,INK)
                self.face(at,x,lo,r,hi,GLASS,DARK)
                self.line([at(x+3,lo+4),at(x+12,hi-3)],'#aec1b1',2)
                self.line([at((x+r)//2,lo),at((x+r)//2,hi)],GOLD)
                self.line([at(x-3,lo-3),at(r+3,lo-3)],CHALK,2)
        self.face(at,-46,12,-27,127,SAND,INK)
        self.face(at,-44,14,-29,125,'#a9beb1')
        for z in range(16,125,8):
            self.line([at(-43,z),at(-29,z)],'#e2ddc6')
            self.line([at(-43,z+2),at(-40,z+2)],'#cad4c1')
        for x in (-39,-34):self.line([at(x,14),at(x,125)],'#e2ddc6')
        self.face(at,-80,2,-55,44,SAND,INK)
        self.face(at,-77,3,-58,41,SEA,DARK)
        self.face(at,-73,23,-62,35,'#acbbac',BRASS)
        self.line([at(-60,14),at(-60,20)],GOLD,2)
        self.line([at(80,133),at(80,15),at(77,12),at(77,5)],'#9a9887',3)
        self.line([at(81,132),at(81,16)],'#d4cbb2')
        for z in (24,74,118):self.line([at(78,z),at(82,z)],'#858a79')

    def bulkhead(self):
        self.box((-74,-37,-43,-15),138,151,IVORY,SAND)
        self.box((-75,-38,-42,-14),150,153,CHALK,SAND)
        if self.view=='Front':
            self.face(lambda x,z:(x,-15,z),-58,138,-48,149,SEA,INK)
        elif self.view=='Back':
            self.face(lambda x,z:(x,-37,z),-68,142,-52,148,GLASS,INK)

    def main_block(self):
        self.layer('GuestWing',SHELL)
        outline=self.perimeter()
        self.extrude(outline,2,138,'#b3b6a8',IVORY)
        self.strip(149,149+ARC*.35,2,136,0,'#e4d3b6')
        self.strip(149+ARC*.35,149+ARC*.74,2,136,0,'#ddcaae')
        self.strip(149+ARC*.74,251,2,136,0,'#d6c4aa')
        if self.view=='Back':
            self.back()
        else:
            self.strip(0,251,2,7,.5,'#c6b59d')
            for lo,hi in [(14,40),(64,86),(105,127)]:
                for a,b,count in [(8,29,2),(37,58,2),(117,132,1),(141,207,5),(218,243,2)]:
                    self.glazing(a,b,lo,hi,count)
                if lo!=14:
                    self.eyebrow(4,247,hi+4,5.5,SALMON,CORAL)
            self.eyebrow(1,249,50,2.5,CHALK,'#d1c1a6')
        self.extrude(self.perimeter(1),134,139,CHALK,SAND)
        self.poly([(*q,139) for q in self.perimeter(-4)],'#b7b8ab','#a9a796')
        for x in (-35,10,50):
            self.line([(x,-37,139),(x,36,139)],'#aeb0a2')
        self.bulkhead()
        self.footprints.append(('HotelWall',outline))

    def entrance_tower(self):
        self.layer('HotelSignTower',(-23,35,23,50))
        for half_width,lo,hi in [(23,2,142),(18,142,153),(12,153,163),(6,163,171)]:
            self.box((-half_width,36,half_width,50),lo,hi,SALMON,CORAL)
            self.box((-half_width,36,half_width,50),hi-2,hi,CHALK,'#d8b99b')
        self.solid('Vestibule',(-23,43,23,50))
        def at(x,z):
            if self.view=='Side':
                return 23,43-x*.62,z
            if self.view=='Back':
                return -x,36,z
            return x,50,z
        if self.view=='Front':
            for x in (-19,19):
                self.line([at(x,50),at(x,139)],RUST,2)
                self.line([at(x+1,50),at(x+1,140)],SALMON)
        self.face(at,-10,57,10,139,GOLD,INK)
        self.face(at,-8,60,8,137,SEA,DARK)
        glyphs={'H':('1001','1001','1111','1001','1001'),'O':('0110','1001','1001','1001','0110'),
                'T':('1111','0110','0110','0110','0110'),'E':('1111','1000','1110','1000','1111'),
                'L':('1000','1000','1000','1000','1111')}
        cx,cy=self.p(*at(0,134))
        for n,letter in enumerate('HOTEL'):
            for j,row in enumerate(glyphs[letter]):
                for i,c in enumerate(row):
                    if c=='1':
                        x,y=cx-4+i*2,cy+16*n+j*2
                        self.d.rectangle((x,y,x+1,y+1),fill=CHALK)
        if self.view!='Front':return
        cx,cy=self.p(*at(0,142))
        for i in range(7):
            a=pi*i/7+.06
            b=pi*(i+1)/7-.06
            pts=[(cx,cy)]+[(cx+round(15*cos(t)),cy-round(11*sin(t))) for t in (a,(a+b)/2,b)]
            self.d.polygon(pts,fill=CHALK)
        self.d.line((cx-15,cy+1,cx+15,cy+1),fill='#a7856d')
        self.face(at,-17,2,17,44,GOLD,INK)
        for x,r in [(-14,-1),(1,14)]:
            self.face(at,x,4,r,41,'#688986',DARK)
            self.poly([at(x+1,18),at(x+4,18),at(r-1,31),at(r-1,37)],'#a5bcad')
        for x in (-3,3):self.line([at(x,15),at(x,23)],GOLD,2)

    def marquee(self):
        rect=(-32,43,32,71)
        self.layer('Marquee',rect)
        outline=[(-32,43),(32,43),(32,61),(31,66),(27,70),(22,71),
                 (-22,71),(-27,70),(-31,66),(-32,61)]
        self.extrude(outline,43,50,MINT,SEA)
        self.extrude(outline,44,46,'#d2ba86',GOLD)
        self.extrude(outline,47,50,'#b8ccbc','#8ba89b')
        self.line([(-21,68,50),(21,68,50)],'#d7dfc9')
        if self.view=='Front':
            for x in (-18,0,18):
                self.line([(x-2,69,43),(x+2,69,43)],'#e8d6a8',2)

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/deco_beach_hotel/{v.lower()}.png" id="art"]','',
               f'[node name="DecoBeachHotel{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im, INK, {DARK: (SEA, MINT, GLASS), RUST: (CORAL, SALMON)})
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
        for name,outline in self.footprints:
            pts=[self.p(*pt) for pt in outline]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            nodes.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Exterior"]',f'polygon = PackedVector2Array({coords})',''])
        (OUT/f'DecoBeachHotel{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for view in ('Front','Back','Side'):
        hotel=BeachHotel(view)
        hotel.groundwork()
        hotel.main_block()
        hotel.entrance_tower()
        hotel.marquee()
        hotel.save()
