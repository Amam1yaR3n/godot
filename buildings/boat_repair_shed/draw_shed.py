"""Native pixel art for a waterfront repair shed, workboat and marine railway."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (440,360),(201,190)
INK, METAL_EDGE, WOOD_EDGE, SEA_EDGE = '#4d514d','#526369','#695340','#405957'
ZINC, METAL_LIGHT = '#9badad','#c3cfca'
HONEY, TIMBER = '#d9ae70','#b28b59'
TEAL, CREAM = '#538783','#eadbb5'


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class Shed:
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

    def slipway(self):
        self.layer('Slipway',(-84,-76,84,174),-2)
        self.box((-82,-76,82,81),0,2,'#c4bba7','#a39986')
        for x in (-65,-39,39,65):
            self.line([(x,-74,2),(x,80,2)],'#ada694')
        for y in (-42,19,62):
            self.line([(-81,y,2),(81,y,2)],'#b1a996')
        for y0,y1,fill in [(-70,88,'#bcb19a'),(89,103,'#969987'),(104,126,(116,141,128,236)),
                           (127,149,(104,144,136,197)),(150,175,(113,154,144,149))]:
            self.slab((-37,y0,37,y1),1,fill)
            for x in (-35,35):
                self.line([(x,y0,1),(x,y1,1)],'#b6a995' if y1<104 else (142,166,148,171),2)
        for k,y in enumerate(range(-55,176,17)):
            dry=y<89
            deep=y>=145
            self.slab((-28,y-2,28,y+2),2,'#91836c' if dry else (96,115,101,203 if not deep else 146))
            self.line([(-26,y-2,2),(27,y-2,2)],'#b6a68b' if dry else (145,157,131,185))
            if dry:
                self.line([(-35,y+5,1),(-31,y+5,1),(-28,y+8,1)],'#a39780')
        for x in (-18,18):
            for y0,y1,s,h in [(-65,87,'#746454','#c6ae8b'),(88,119,'#7e7765','#bcaf8c'),
                               (120,146,(80,105,94,227),(165,163,128,205)),
                               (147,173,(84,119,109,189),(155,170,140,160))]:
                self.line([(x,y0,3),(x,y1,3)],s,3)
                self.line([(x-1,y0,4),(x-1,y1,4)],h)
        for x,y,w in [(-34,93,9),(-21,90,8),(4,92,13),(25,94,10),(-27,128,7),(19,146,9),(-7,168,6)]:
            self.line([(x,y,2),(x+w//2,y,2),(x+w//2+2,y-2,2),(x+w,y-2,2)],(210,218,183,198))
        self.layer('Shade',(-67,-69,66,69),-1)
        self.slab((-64,-69,64,63),2,(43,49,49,133))
        self.poly([(-62,-68,2),(62,-68,2),(62,13,2),(-62,55,2)],(52,58,54,113))

    def siding(self,name,rect,axis,low,high,coordinate,outside):
        self.layer(name,rect)
        self.box(rect,2,92,'#a6ac97','#90998a' if outside else '#58685e')
        def at(u,z):
            return (u,coordinate,z) if axis=='x' else (coordinate,u,z)
        for u in range(low+3,high,6):
            self.line([at(u,4),at(u,89)],'#798577' if outside else '#536059')
            self.line([at(u+1,5),at(u+1,89)],'#acb09a' if outside else '#69776b')
        self.line([at(low,9),at(high,9)],'#717769',2)
        self.solid(name,rect)
        return at

    def walls(self):
        rear=self.siding('RearWall',(-65,-70,65,-66),'x',-65,65,-70,self.view=='Back')
        if self.view=='Back':
            def panel(x,z,r,h,c,e=INK):
                self.poly([rear(x,z),rear(r,z),rear(r,h),rear(x,h)],c,e)
            panel(-50,2,-20,54,'#bda785')
            panel(-47,3,-23,50,'#92836d')
            panel(-43,28,-40,31,'#e0cd9f')
            panel(-10,33,18,55,'#c9b899')
            panel(-7,36,15,52,'#638385')
            self.line([rear(-6,38),rear(1,49)],'#9eb2aa',2)
            self.line([rear(3,36),rear(3,52)],'#c0ae91',2)
            self.line([rear(-6,44),rear(15,44)],'#c0ae91',2)
            panel(37,14,58,30,'#ae8064','#826b58')
            for u in (39,55):
                self.line([rear(u,26),rear(u,29)],'#d1ae87')
        self.siding('WestWall',(-66,-67,-62,64),'y',-67,64,-62,False)
        east=self.siding('EastWall',(62,-67,66,17),'y',-67,17,66,self.view=='Side')
        if self.view=='Side':
            for y,z,w,h in [(-55,24,15,10),(-5,43,17,15)]:
                self.poly([east(y,z),east(y+w,z),east(y+w,z+h),east(y,z+h)],'#b58668','#88745e')
                self.line([east(y+2,z+h-2),east(y+w-2,z+h-2)],'#caa484')
        for i,x in enumerate((-62,62)):
            rect=(x-3,62,x+3,68)
            self.layer('PortalPost'+str(i),rect)
            self.box(rect,2,93,HONEY,TIMBER)
            self.box(rect,9,29,'#c8a26c','#d2a451')
            self.line([(x-1,65,33),(x-1,65,82)],'#d2ab74')
            self.box((x-5,60,x+5,70),1,10,'#c7bfaa','#a49a86')
            self.solid('PortalPost'+str(i),(x-4,61,x+4,69))
            if i==1 and self.view=='Front':
                cx,cy=self.p(x,68,51)
                self.d.line((cx-2,cy-8,cx+3,cy-8),fill=INK,width=2)
                self.d.ellipse((cx-5,cy-7,cx+5,cy+6),outline=WOOD_EDGE,width=3)
                self.d.ellipse((cx-4,cy-6,cx+4,cy+5),outline='#c4875f',width=2)
                self.d.line((cx+4,cy+1,cx+5,cy+10,cx+8,cy+12),fill='#996747',width=2)

    def bench(self):
        # Tools stay along the closed wall, clear of the railway and side entrance.
        rect=(-58,-24,-39,27)
        self.layer('RepairBench',rect)
        for x in (-56,-42):
            for y in (-21,22):
                self.box((x,y,x+2,y+3),2,23,HONEY,'#83745a')
        self.box(rect,21,25,'#baa17c','#8f795d')
        self.box((-53,-11,-43,0),25,33,'#98a9a0','#788a80')
        self.line([(-50,-5,33),(-50,-5,36),(-46,-5,36),(-46,-5,33)],INK)
        self.box((-54,11,-45,19),25,29,'#a9b5ad','#7b8882')
        self.box((-55,12,-51,19),29,33,'#90a19d','#627775')
        self.box((-48,12,-45,19),29,33,'#90a19d','#627775')
        self.line([(-46,17,26),(-40,17,26),(-40,17,31)],'#58655f')
        self.solid('Bench',rect)

    def workboat(self):
        # One cradle travels with the hull. Blocks sit beneath the chine.
        self.layer('Cradle',(-25,-33,25,62))
        for y in (-25,50,80):
            self.box((-26,y-3,26,y+3),4,10,'#bf9e73','#88745e')
            for x in (-23,19):
                self.box((x,y-2,x+4,y+2),9,18,'#cbb38b','#967750')
        self.layer('Workboat',(-25,-35,25,64))
        ring=[(-22,-35),(22,-35),(25,55),(19,85),(10,105),(0,118),(-10,105),(-19,85),(-25,55)]
        def section(pt,f):
            x,y=pt
            sheer=max(0,y-79)*.18
            return (x*(.54+.46*f),y-(1-f)*max(0,y+35)*.070,9+f*(20+sheer))
        # Draw each visible strake back-to-front, keeping the bow stem a shared edge.
        sides=list(zip(ring,ring[1:]+ring[:1]))
        for a,b in sorted(sides,key=lambda pair:sum(self.p(*pt)[1] for pt in pair)):
            if self.p(*a)[0]<=self.p(*b)[0]:
                continue
            lit=self.p(*a)[0]+self.p(*b)[0]<2*ORIGIN[0]
            for lo,hi,color in [(0,.24,'#b37660'),(.24,.32,'#785f52'),(.32,.84,TEAL if lit else '#477770'),(.84,1,CREAM)]:
                self.poly([section(a,lo),section(b,lo),section(b,hi),section(a,hi)],color)
            self.line([section(a,0),section(b,0)],SEA_EDGE)
        self.poly([section(pt,1) for pt in ring],'#c4ac84',SEA_EDGE)
        self.line([section(pt,1) for pt in ring+[ring[0]]],CREAM,2)
        for x in (-13,-6,6,13):
            self.line([(x,66,30),(x*.62,96,32)],'#ab9576')
        self.box((-8,72,8,85),30,33,'#a6b5ac','#817f70')
        self.box((-15,17,15,57),28,48,CREAM,'#d7c7a4')
        if self.view!='Side':
            y=57 if self.view=='Front' else 17
            for x in (-12,1):
                rect=[(x,y,35),(x+10,y,35),(x+10,y,46),(x,y,46)]
                self.poly(rect,'#6e9192',SEA_EDGE)
                self.line([(x+2,y,38),(x+6,y,44)],'#abc2ba')
        else:
            for y in (21,40):
                self.poly([(15,y,35),(15,y+13,35),(15,y+13,45),(15,y,45)],'#76999a',SEA_EDGE)
        self.box((-17,14,17,59),48,51,'#eee0bb','#b2a78b')
        for x in (-13,13):
            self.line([(x,20,51),(x,49,51)],'#c9bda1')
        self.line([(-10,51,52),(10,51,52)],'#b9b198',2)
        self.box((-7,22,3,31),51,54,'#c6c9b3','#8da09a')
        self.line([(-5,77,33),(4,77,33)],'#d1d6c1')
        for x in (-16,16):
            self.line([(x,82,33),(x,82,39),(x*.56,102,40),(0,113,40)],'#8f9482')
        for x in (-10,10):
            self.line([(x,98,34),(x,98,38)],SEA_EDGE,2)
        self.footprints.append(('Hull',ring))

    def roof(self):
        self.layer('TrussedRoof',(-73,-73,73,73))
        y=-70 if self.view=='Back' else 67
        def end(x,z):
            return x,y,z
        def timber(a,b,w=5):
            self.line([end(*a),end(*b)],WOOD_EDGE,w+2)
            self.line([end(*a),end(*b)],HONEY,w)
        if self.view!='Side':
            self.poly([end(-68,91),end(0,126),end(68,91)],'#57625a' if self.view=='Front' else '#979f90',INK)
            if self.view=='Back':
                for x in range(-55,61,6):
                    self.line([end(x,92),end(x,122-abs(x)*.47)],'#7b897c')
                self.poly([end(-10,100),end(0,115),end(10,100)],'#53645b',WOOD_EDGE)
                for z,w in [(103,6),(106,4),(109,2)]:
                    self.line([end(-w,z),end(w,z)],'#8c9b89')
            else:
                for a,b in [((-61,91),(-61,70)),((61,91),(61,70)),((-61,70),(-43,91)),((61,70),(43,91)),
                            ((-33,106),(-12,91)),((33,106),(12,91)),((0,92),(0,122))]:
                    timber(a,b,4)
            timber((-65,91),(65,91))
            if self.view=='Front':
                self.poly([end(-5,94),end(4,94),end(3,87),end(-3,87)],'#78817a',INK)
                for z in range(63,85,4):
                    self.line([end(0,z),end(1,z+2)],'#b7a179',2)
                self.line([end(0,63),end(-2,60),end(0,57),end(4,58),end(4,61)],'#d7ac5f',2)
        def roofz(x):
            return 129-37*abs(x)/73
        for a,b in sorted([(-73,0),(0,73)],key=lambda s:self.p(sum(s)/2,0)[1]):
            lit=self.p((a+b)/2,0)[0]<ORIGIN[0] or (self.view=='Side' and a<0)
            def pt(x,y):
                return x,y,roofz(x)
            self.poly([pt(a,-75),pt(b,-75),pt(b,73),pt(a,73)],ZINC if lit else '#8e9fa1',METAL_EDGE)
            for y0 in range(-71,73,9):
                self.line([pt(a,y0),pt(b,y0)],'#819394' if lit else '#76898c')
                self.line([pt(a,y0+2),pt(b,y0+2)],'#b6c4bf' if lit else '#a8b8b4')
            # Small oxidized fasteners and weathering break up the long sheet runs.
            for xfrac,y0 in ((.31,-52),(.77,-28),(.21,22),(.69,56)):
                x=a+(b-a)*xfrac
                self.line([pt(x,y0),pt(x+3,y0)],'#a1917a')
                self.line([pt(x+1,y0+2),pt(x+4,y0+2)],'#a4a595')
            for f in (.44,.82):
                x=a+(b-a)*f
                self.line([pt(x,-73),pt(x,72)],'#839596')
                self.line([pt(x+1,-73),pt(x+1,72)],'#b8c5be')
        self.line([(0,-75,130),(0,73,130)],METAL_EDGE,4)
        self.line([(0,-74,131),(0,72,131)],METAL_LIGHT,2)
        if self.view=='Side':
            self.poly([(73,-75,92),(73,73,92),(73,73,87),(73,-75,87)],'#7d8e8e',METAL_EDGE)
            self.line([(73,-73,92),(73,72,92)],METAL_LIGHT)
        else:
            y=73 if self.view=='Front' else -75
            self.poly([(-73,y,92),(0,y,130),(73,y,92),(73,y,87),(0,y,124),(-73,y,87)],'#b2bdb8',METAL_EDGE)
            self.line([(-70,y,92),(0,y,128),(70,y,92)],'#d0d6c9')

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/boat_repair_shed/{v.lower()}.png" id="art"]','',
               f'[node name="BoatRepairShed{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name not in ('Slipway','Shade'):
                ink_silhouette(im, INK, {METAL_EDGE: (ZINC, METAL_LIGHT), WOOD_EDGE: (HONEY, TIMBER), SEA_EDGE: (TEAL, CREAM)})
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
        (OUT/f'BoatRepairShed{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        shed=Shed(direction)
        shed.slipway()
        shed.walls()
        shed.bench()
        shed.workboat()
        shed.roof()
        shed.save()
