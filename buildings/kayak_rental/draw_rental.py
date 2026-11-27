"""Native pixel art for a beach kayak livery, two-tier boat rack and rental kiosk."""
from math import cos, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (310,244), (146,132)
INK, DARK = '#605b50', '#405b5a'
CREAM, BOARD, TRIM = '#eedbb8', '#dcc49c', '#c5ac88'
SEA, MINT, FOAM = '#708f83', '#93b5a3', '#bccbb4'
TIMBER, WOOD, LIGHT_WOOD = '#8d7255', '#b99166', '#d4b583'
MANGO, CORAL = '#e4b65f', '#cf866e'
BOOTH = (-89,-39,-18,30)


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class KayakRental:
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

    def groundwork(self):
        self.layer('Shade',(-94,-41,110,59),-1)
        self.slab((-87,-36,-12,36),0,(78,67,47,52))
        self.poly([(-18,-36,0),(105,-30,0),(109,27,0),(-13,22,0)],(107,86,50,37))
        self.poly([(-6,32,0),(32,24,0),(91,30,0),(100,46,0),(65,55,0),(16,52,0)],(77,70,50,49))

    def paddle(self,at,u,v,z,color):
        self.line([at(u+3,z),at(v-3,z)],DARK,3)
        self.line([at(u+4,z+1),at(v-4,z+1)],'#a8a68e')
        for end,sign in ((u,1),(v,-1)):
            outline=[(0,0),(2,3),(7,4),(12,2),(14,0),(10,-2),(4,-3),(1,-2)]
            self.poly([at(end+sign*x,z+h) for x,h in outline],color,INK)
            self.line([at(end+sign*3,z+1),at(end+sign*9,z+1)],'#ddc097')

    def counter(self):
        at=lambda u,z:(u,30,z)
        self.face(at,-83,18,-34,50,CREAM,INK)
        self.face(at,-80,20,-37,47,'#506969',DARK)
        self.line([at(-78,29),at(-46,29)],TIMBER,2)
        for x,w,h in [(-75,8,5),(-63,11,7)]:
            self.face(at,x,30,x+w,30+h,'#96a497')
        self.face(at,-77,20,-70,25,MINT,DARK)
        self.line([at(-74,24),at(-75,30)],LIGHT_WOOD)
        self.face(at,-46,20,-39,31,'#e4d4a9',TIMBER)
        self.line([at(-44,27),at(-41,27)],'#a9977d')

    def counter_fittings(self):
        self.box((-84,30,-33,39),16,20,LIGHT_WOOD,WOOD)
        self.poly([(-84,30,51),(-33,30,51),(-33,40,47),(-84,40,47)],MINT,DARK)
        self.line([(-83,40,46),(-34,40,46)],SEA,2)

    def hut(self):
        self.layer('RentalHut',BOOTH)
        if self.view!='Front': self.counter_fittings()
        self.box(BOOTH,0,59,BOARD,CREAM)
        at={'Front':lambda u,z:(u,30,z),'Back':lambda u,z:(u,-39,z),'Side':lambda u,z:(-18,u,z)}[self.view]
        left,right=(-39,30) if self.view=='Side' else (-89,-18)
        for z in range(6,59,8):
            self.line([at(left+1,z),at(right-1,z)],'#ceba97')
        self.face(at,left,0,right,5,WOOD,INK)
        for u in (left+2,right-2): self.line([at(u,4),at(u,57)],BOARD,3)
        if self.view=='Front':
            self.counter()
            self.counter_fittings()
        elif self.view=='Back':
            self.face(at,-47,1,-24,47,TRIM,INK)
            self.face(at,-45,2,-26,44,SEA,DARK)
            self.face(at,-42,25,-29,39,'#86a5a2',FOAM)
            self.line([at(-35,25),at(-35,39)],FOAM)
            self.line([at(-42,32),at(-29,32)],FOAM)
            self.line([at(-28,17),at(-32,17)],CREAM,2)
            for x in (-79,-56): self.face(at,x,12,x+3,39,WOOD,INK)
            self.paddle(at,-87,-49,32,MANGO)
            self.paddle(at,-87,-49,20,CORAL)
        else:
            self.face(at,-22,30,-3,45,SEA,DARK)
            for z in (33,37,41):self.line([at(-20,z),at(-5,z)],FOAM,2)
        for y in (-39,30):
            self.poly([(-89,y,58),(-53,y,82),(-18,y,58)],BOARD,INK)
        # The ridge follows the hut's depth. Each half sheds to its own eave.
        for a,b,za,zb in sorted([(-94,-53,58,84),(-53,-13,84,58)],key=lambda q:self.p((q[0]+q[1])/2,0)[1]):
            lit=self.p((a+b)/2,0)[0]<self.p(-53,0)[0]
            self.poly([(a,-43,za),(b,-43,zb),(b,35,zb),(a,35,za)],MINT if lit else '#84a79b',DARK)
            for j in range(1,5):
                t=j/5
                x=a+(b-a)*t
                z=za+(zb-za)*t
                self.line([(x,-42,z),(x,34,z)],'#729587')
                self.line([(x+1,-42,z+1),(x+1,34,z+1)],'#b1c5b1')
        self.line([(-53,-43,84),(-53,35,84)],DARK,3)
        self.line([(-53,-42,85),(-53,34,85)],FOAM)
        if self.view!='Side':
            y=35 if self.view=='Front' else -43
            self.line([(-94,y,58),(-53,y,84),(-13,y,58)],DARK,3)
            self.line([(-93,y,58),(-53,y,83),(-14,y,58)],FOAM)
        if self.view=='Front':
            x,y=self.p(-53,32,64)
            self.d.rounded_rectangle((x-18,y-5,x+18,y+5),radius=3,fill=CREAM,outline=TIMBER)
            chars={'K':('101','110','100','110','101'),'A':('010','101','111','101','101'),
                   'Y':('101','101','010','010','010')}
            for n,ch in enumerate('KAYAK'):
                for j,row in enumerate(chars[ch]):
                    for i,c in enumerate(row):
                        if c=='1':self.d.point((x-9+4*n+i,y-2+j),fill=DARK)
            for dx in (-15,13):self.d.line((x+dx,y,x+dx+2,y),fill=WOOD)
        self.solid('KioskWalls',BOOTH)
        self.solid('CounterLip',(-84,30,-33,39))

    def canopy(self):
        # The little sag between the tension points belongs to the canvas itself.
        north,south=-25,17
        def pt(x,y):
            across=(x+16)/120
            along=(south-y)/(south-north)
            sag=2.6*(4*across*(1-across))*(4*along*(1-along))
            return x,y,71-12*across+8*along-sag

        for name,x,y in [('Rear',99,north+2),('Front',99,south-2),
                         ('InnerRear',-15,north+2),('InnerFront',-15,south-2)]:
            rect=(x-2,y-2,x+2,y+2)
            height=pt(x,y)[2]-1
            self.layer(name+'Post',rect)
            self.box(rect,0,height,LIGHT_WOOD,WOOD)
            self.box((x-3,y-3,x+3,y+3),0,5,'#adab92','#8e9380')
            dx=-12 if x>0 else 11
            self.line([(x,y,height-13),(x+dx,y,height)],TIMBER,4)
            self.line([(x,y,height-12),(x+dx,y,height)],LIGHT_WOOD,2)
            self.solid(name+'Post',rect)

        self.layer('CanvasFly',(-16,north,104,south))
        stations=(-16,14,44,74,104)
        for a,b in zip(stations,stations[1:]):
            for y0,y1,tone in [(north,-12,'#e2c691'),(-12,5,'#dcbe82'),(5,south,'#d6b579')]:
                self.poly([pt(a,y0),pt(b,y0),pt(b,y1),pt(a,y1)],tone)
        for x in (14,74):
            self.line([pt(x,north+1),pt(x,-7),pt(x,south-1)],'#c8a970')
            self.line([pt(x+1,north+1),pt(x+1,-7),pt(x+1,south-1)],'#e7cc95')
        for y in (north,south):
            self.line([pt(-16,y),pt(104,y)],TIMBER,3)
            self.line([pt(-15,y),pt(102,y)],'#efd7a2')
            for x in (-12,14,44,74,99):
                px,py=self.p(*pt(x,y))
                self.d.line((px,py,px,py+3),fill=INK)
                self.d.point((px+1,py+2),fill=CREAM)
        self.line([pt(104,north),pt(104,south)],TIMBER,2)

    def jackets(self):
        rect=(2,-29,85,-25)
        self.layer('DryingRail',rect)
        for x in (2,82):
            self.box((x,-29,x+3,-25),0,48,LIGHT_WOOD,WOOD)
            self.solid('DryingPost'+str(x),(x,-29,x+3,-25))
        self.line([(2,-27,46),(85,-27,46)],TIMBER,3)
        self.line([(3,-27,47),(84,-27,47)],LIGHT_WOOD)
        for x,color in [(24,CORAL),(54,MINT)]:
            self.line([(x,-27,46),(x,-24,42),(x,-23,40)],INK,2)
            def vest(u,z,y=-22):
                return x+u,y,z
            outline=[(-8,18),(-9,26),(-6,31),(-5,37),(-2,39),(0,35),(3,38),
                     (6,37),(7,31),(10,26),(9,18),(4,16),(0,18),(-4,16)]
            # A shallow second face makes the armholes read when seen end-on.
            for y in (-25,-21):
                self.poly([vest(u,z,y) for u,z in outline],color,INK)
            for h in (22,28):
                self.line([vest(-7,h,-21),vest(8,h,-21)],DARK,2)
                self.line([vest(-1,h,-21),vest(2,h,-21)],CREAM)
            if self.view=='Side':
                self.poly([vest(7,36,-25),vest(7,36,-21),vest(9,19,-21),vest(9,19,-25)],color,INK)

    def kayak(self,cy,z,deck,side,edge):
        # Taper both ends, with the longer upward-swept foredeck to the east.
        outline=[(-9,0),(-2,-4),(11,-8),(31,-10),(54,-10),(72,-8),(85,-5),(96,-1),
                 (98,0),(85,5),(65,9),(42,10),(20,9),(5,6)]
        def top(x,y):
            rise=max(0,(x-70)*.11,(-x+2)*.22)
            return x,cy+y,z+rise
        def keel(x,y):
            return x,cy+y*.68,z-5+max(0,(x-70)*.14,(2-x)*.28)
        for a,b in zip(outline,outline[1:]+outline[:1]):
            if self.p(*top(*a))[0]>self.p(*top(*b))[0]:
                self.poly([top(*a),top(*b),keel(*b),keel(*a)],side,edge)
        self.poly([top(x,y) for x,y in outline],deck,edge)
        # Hatch and cockpit are drawn on the deck plane, so their orientation follows the hull.
        def oval(x,y,rx,ry,color,rim):
            self.poly([top(x+rx*cos(i*tau/20),y+ry*sin(i*tau/20)) for i in range(20)],color,rim)
        oval(9,0,5,4,'#777f72',edge)
        oval(35,0,13,6,'#9b947c',edge)
        oval(35,0,11,4.5,'#435752','#596660')
        self.line([top(31,-3),top(30,0),top(31,3)],'#849388',2)
        for a,b in [((54,-6),(68,6)),((55,6),(68,-5)),((71,-4),(83,0))]:
            self.line([top(*a),top(*b)],'#726e5b')
        self.line([top(-3,0),top(1,2)],edge,2)
        self.line([top(88,0),top(94,0)],edge)
        self.line([top(12,-6),top(24,-8)],'#efd19a')

    def boat_rack(self):
        rect=(-8,20,98,52)
        self.layer('KayakRack',rect)
        for x in (14,74):
            self.box((x-5,21,x+6,52),0,4,LIGHT_WOOD,TIMBER)
            self.box((x-2,23,x+2,28),3,38,WOOD,TIMBER)
            for cy,z in [(38,7),(30,28)]:
                self.box((x-2,cy-9,x+3,cy+9),z-2,z+1,LIGHT_WOOD,WOOD)
        self.line([(15,25,4),(74,25,24)],TIMBER,3)
        self.kayak(38,14,CORAL,'#b77860','#895e4f')
        self.kayak(30,36,MANGO,'#c7974e','#8e754b')
        self.solid('BoatRack',rect)

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/kayak_rental/{v.lower()}.png" id="art"]','',
               f'[node name="KayakRental{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im, INK, {DARK: (SEA, MINT, FOAM), TIMBER: (WOOD, LIGHT_WOOD)})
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
        (OUT/f'KayakRental{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for view in ('Front','Back','Side'):
        rental=KayakRental(view)
        rental.groundwork()
        rental.hut()
        rental.jackets()
        rental.boat_rack()
        rental.canopy()
        rental.save()
