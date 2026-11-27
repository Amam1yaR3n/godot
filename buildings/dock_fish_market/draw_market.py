"""Native pixel art for a dockside fresh-fish counter and wholesale cold store."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (340, 270), (166, 149)
INK, DEEP = '#525b55', '#3e5555'
MINT, JADE, TRIM = '#a6c3ae', '#779d8e', '#e8d5b2'
IVORY, CORAL, RUST = '#f4e2be', '#cc8669', '#956753'
STEEL, SILVER, ICE = '#879996', '#bac9bf', '#d6e5dc'
HOUSE = (-101, -47, 101, 44)


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class FishMarket:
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

    def windows(self,pt,u,r,z,h):
        self.face(pt,u-2,z-2,r+2,h+2,TRIM,INK)
        self.face(pt,u,z,r,h,'#59797a',DEEP)
        mid=(u+r)//2
        for a in (u+2,mid+2):
            self.poly([pt(a,z+2),pt(a+3,z+2),pt(a+8,h-2),pt(a+5,h-2)],'#91ada8')
        self.line([pt(mid,z),pt(mid,h)],TRIM,2)
        self.line([pt(u,(z+h)//2),pt(r,(z+h)//2)],'#bcc7b3')
        self.line([pt(u-3,z-3),pt(r+3,z-3)],'#b5a68a',2)

    def front_wall(self):
        at=lambda x,z:(x,44,z)
        self.face(at,-90,16,12,52,TRIM,INK)
        self.face(at,-87,19,9,50,'#4b6261',DEEP)
        for x in (-73,-39,-6):
            self.line([at(x,51),at(x,37)],DEEP)
            self.poly([at(x-6,32),at(x-3,37),at(x+3,37),at(x+6,32)],'#a3967d',INK)
            self.line([at(x-4,31),at(x+4,31)],'#eee1b5',2)
        for x,w,h in [(-82,14,5),(-66,12,8),(-43,20,4)]:
            self.face(at,x,20,x+w,20+h,'#81938a')
            self.line([at(x+4,22),at(x+w-4,22)],'#526760')
        # Pan and dial of the counter scale.
        self.face(at,-9,20,4,24,'#c6c7b4')
        self.line([at(-3,24),at(-3,31)],TRIM,2)
        self.poly([at(-10,33),at(3,33),at(0,29),at(-7,29)],'#c0cabc',INK)
        self.face(at,18,1,44,50,TRIM,INK)
        self.face(at,21,3,41,47,'#658788',DEEP)
        self.poly([at(23,23),at(26,23),at(39,42),at(39,47)],'#9eb7ae')
        self.line([at(22,19),at(40,19)],TRIM,2)
        self.line([at(23,20),at(23,29)],'#e7d5b4',2)
        self.windows(at,58,91,30,50)
        self.box((18,45,44,52),0,2,'#a18b6d','#827662')

    def back_wall(self):
        at=lambda x,z:(x,-47,z)
        self.face(at,-40,4,37,53,'#7d8e87',INK)
        self.face(at,-37,5,34,50,'#c1c2b4',INK)
        self.face(at,-33,7,29,48,'#d0ccbd')
        self.line([at(-33,8),at(29,8)],'#b3b2a3',2)
        self.face(at,-28,18,-23,28,'#929c93',INK)
        self.line([at(-25,20),at(-25,26)],DEEP)
        self.face(at,-58,53,40,57,STEEL,INK)
        for x in (-25,23):
            self.face(at,x,50,x+4,58,'#a7afa1',INK)
        self.line([at(43,55),at(58,55),at(58,28)],'#7f8d80',3)
        self.face(at,54,17,63,29,'#c6c2ac',INK)
        self.line([at(56,25),at(60,25)],'#a49074')

    def east_wall(self):
        at=lambda y,z:(101,y,z)
        for y in (-38,6):
            self.windows(at,y,y+26,36,53)
        self.line([at(16,5),at(16,20),at(-5,20)],'#b59e7e',3)
        x,y=self.p(102,2,19)
        self.d.ellipse((x-7,y-8,x+7,y+8),fill='#638778',outline=DEEP)
        for k in (0,3):
            self.d.arc((x-6+k,y-7+k,x+5+k//2,y+6),65,294,fill='#9ab09a',width=2)
        self.d.line((x+6,y-3,x+9,y+5,x+8,y+12),fill=DEEP,width=2)
        self.d.line((x+8,y+10,x+7,y+13),fill='#c2a977',width=2)

    def crown(self):
        profile=[(-103,70),(-73,70),(-73,74),(-59,74),(-55,80),(-42,80),
                 (-39,87),(13,87),(16,80),(29,80),(34,74),(52,74),(52,70),(103,70)]
        for y,color in [(39,'#9eaa96'),(44,JADE)]:
            self.poly([(-103,y,61)]+[(x,y,z) for x,z in profile]+[(103,y,61)],color,INK)
        for a,b in zip(profile,profile[1:]):
            self.poly([(a[0],39,a[1]),(b[0],39,b[1]),(b[0],44,b[1]),(a[0],44,a[1])],TRIM)
        y=39 if self.view=='Back' else 44
        self.line([(x,y,z) for x,z in profile],INK,2)
        self.line([(x,y,z-2) for x,z in profile],IVORY,2)
        if self.view=='Front':
            # The raised tarpon has a forked tail, arched back and undercut jaw.
            x,y=self.p(-13,44,74)
            contour=[(-17,1),(-23,-3),(-21,2),(-23,7),(-16,4),(-7,3),(-2,3),
                     (-4,6),(2,4),(6,2),(13,1),(18,-3),(15,-3),(19,-5),(14,-6),
                     (7,-6),(1,-4),(-4,-6),(-6,-5),(-4,-3),(-10,-1)]
            self.d.polygon([(x+a,y+b+1) for a,b in contour],fill=DEEP)
            self.d.polygon([(x+a,y+b) for a,b in contour],fill=IVORY)
            self.d.line((x-14,y+2,x-5,y,x+3,y-1),fill='#c1c5ad')
            self.d.line((x+6,y-3,x+5,y-1,x+7,y+1),fill='#a2aa99')
            self.d.point((x+13,y-4),fill=DEEP)
            for a in (-50,15):
                for z in (68,72): self.line([(a,44,z),(a+12,44,z)],TRIM,2)

    def condenser(self):
        rect=(40,-37,88,-8)
        self.slab((43,-34,92,-3),68,'#96998c')
        for x in (44,80):
            self.box((x,-34,x+5,-11),65,68,'#abae9c','#818d80')
        for x in (32,36):
            self.line([(x,-1,65),(x,-22,65),(42,-22,72)],INK,3)
            self.line([(x,-1,66),(x,-22,66),(42,-22,73)],'#cfbba0')
        self.box(rect,68,80,'#c6cabe','#9caaa0')
        for x in (53,75):
            cx,cy=self.p(x,-22,80)
            self.d.ellipse((cx-8,cy-5,cx+8,cy+5),fill='#596d68',outline=INK)
            self.d.arc((cx-7,cy-4,cx+7,cy+4),160,340,fill='#9baea2')
            for a,b in [(-5,-2),(2,-3),(5,2),(-3,3)]:
                self.d.line((cx,cy,cx+a,cy+b),fill='#97a49a',width=2)
            self.d.rectangle((cx-1,cy-1,cx+1,cy+1),fill='#c6c9b5')
        if self.view!='Side':
            y=-8 if self.view=='Front' else -37
            for z in (71,74,77): self.line([(45,y,z),(66,y,z)],'#76867c')

    def building(self):
        self.layer('ColdStore',HOUSE)
        self.box(HOUSE,0,64,'#aaa99b',MINT)
        at={'Front':lambda u,z:(u,44,z),'Back':lambda u,z:(u,-47,z),'Side':lambda u,z:(101,u,z)}[self.view]
        span=(-47,44) if self.view=='Side' else (-101,101)
        self.face(at,span[0],0,span[1],8,JADE,INK)
        self.line([at(span[0],9),at(span[1],9)],'#c0ccaf')
        {'Front':self.front_wall,'Back':self.back_wall,'Side':self.east_wall}[self.view]()
        self.box((-103,-49,103,45),58,65,'#b9b4a3',JADE)
        self.box((-103,-49,103,45),64,68,TRIM,'#d7c3a4')
        self.slab((-98,-44,98,39),68,'#b3b1a4','#928f80')
        for x in (-66,-13,28,80):
            self.line([(x,-42,68),(x,38,68)],'#a4a397')
        self.box((-41,-21,-19,-9),68,70,'#c5c2b0','#a29f90')
        for x in range(-38,-21,4):
            self.line([(x,-18,70),(x,-12,70)],'#9da394')
        self.solid('Shop',HOUSE)
        if self.view=='Back':
            self.crown()
            self.condenser()
        else:
            self.condenser()
            self.crown()

    def awning(self):
        for i,x in enumerate((-93,47)):
            rect=(x-1,65,x+2,69)
            self.layer('AwningPost'+str(i),rect)
            self.box(rect,1,57,TRIM,'#9e947c')
            self.box((x-2,64,x+3,70),0,5,'#bdbaa4','#968c79')
            self.solid('Post'+str(i),rect)
        self.layer('StripedAwning',(-96,43,50,70))
        for i,x in enumerate(range(-96,50,12)):
            r=min(x+12,50)
            color=CORAL if i%2==0 else IVORY
            self.poly([(x,43,63),(r,43,63),(r,70,56),(x,70,56)],color)
            self.poly([(x,70,56),(r,70,56),(r,70,53),(r-2,70,50),(x+2,70,50),(x,70,53)],
                      '#b6765d' if i%2==0 else '#d9c6a2')
        self.line([(-96,43,63),(50,43,63)],RUST)
        self.line([(-96,70,56),(50,70,56)],'#c09879')
        if self.view=='Side':
            self.line([(50,43,55),(50,70,54)],'#9b8a72',2)

    def display(self):
        rect=(-86,60,12,83)
        self.layer('IceCounter',rect)
        self.box((-83,62,9,81),1,6,STEEL,'#70857b')
        self.box(rect,5,20,SILVER,'#82a099')
        if self.view=='Front':
            for x in (-79,-15):
                for z in (10,13):
                    self.line([(x,83,z),(x+14,83,z)],'#597871')
        if self.view=='Side':
            for z in (9,12,15): self.line([(12,64,z),(12,78,z)],'#647e76')
        def surface(x,y):
            return (x,y,19+(83-y)*.29)
        for i,left in enumerate((-85,-53,-21)):
            self.poly([surface(x,y) for x,y in corners((left,60,left+32,83))],SILVER,DEEP)
            self.poly([surface(x,y) for x,y in corners((left+2,62,left+30,81))],ICE)
            for j in range(13):
                x=left+3+(j*13)%25
                y=64+(j*7)%16
                self.line([surface(x,y),surface(x+2,y-1)],'#f2edda' if j%2 else '#b3cec8')
            if i<2:
                for shift,y in ((0,67),(5,75)):
                    x=left+4+shift
                    pts=[(0,-3),(5,-1),(10,-4),(16,-4),(21,-1),(18,2),
                         (12,4),(6,3),(4,1),(0,4),(1,0)]
                    self.poly([surface(x+a,y+b) for a,b in pts],'#93afad' if i==0 else '#d48d74',DEEP if i==0 else RUST)
                    self.line([surface(x+8,y+1),surface(x+16,y+1)],'#d8dcca' if i==0 else '#ecb297')
                    self.d.point(self.p(*surface(x+17,y-1)),fill=DEEP)
            else:
                for dx,dy in ((5,5),(14,4),(22,6),(9,12),(18,13),(24,16)):
                    cx,cy=self.p(*surface(left+dx,62+dy))
                    self.d.arc((cx-3,cy-2,cx+3,cy+3),150,410,fill=RUST,width=2)
                    self.d.arc((cx-2,cy-2,cx+2,cy+2),180,350,fill='#e7a484',width=2)
        self.solid('IceCase',rect)

    def receiving(self):
        rect=(-44,-76,43,-47)
        self.layer('DockPlate',rect,-1)
        self.box(rect,0,4,'#b5ad96','#8f8a78')
        for x in range(-41,38,12):
            self.slab((x,-75,x+6,-72),4,'#d1aa70')
        self.box((-35,-70,35,-49),4,5,'#a4a99d','#939c90')
        for x in (-44,40):
            post=(x,-58,x+4,-54)
            self.layer('WestGuard' if x<0 else 'EastGuard',post)
            self.box(post,3,19,'#dcc195','#c9a263')
            self.box(post,9,12,'#e0cba2','#e5cda3')
            self.solid('Guard'+str(abs(x)),post)
        rect=(-93,-75,-53,-49)
        self.layer('FishLugs',rect)
        self.box(rect,1,5,'#b59b79','#8f785c')
        for x,y,count in [(-92,-68,2),(-73,-72,1)]:
            for j in range(count):
                lo=5+j*12
                self.box((x,y,x+17,y+17),lo,lo+11,'#a9bda0','#7e9c84')
                self.box((x-1,y-1,x+18,y+18),lo+10,lo+12,'#bac5a7','#91a88d')
                self.slab((x+2,y+2,x+15,y+15),lo+12,'#5e7c6d')
                for t in range(2,16,4):
                    at={'Front':(x+t,y+17),'Back':(x+t,y),'Side':(x+17,y+t)}[self.view]
                    self.line([(*at,lo+3),(*at,lo+7)],'#506e60',2)
        self.solid('CratePallet',rect)

    def shade(self):
        self.layer('Shade',(-101,-47,108,87),-1)
        self.slab((-99,-46,108,51),0,(65,65,52,45))
        self.slab((-92,45,50,86),0,(66,72,61,32))

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/dock_fish_market/{v.lower()}.png" id="art"]','',
               f'[node name="DockFishMarket{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im, INK, {DEEP: (JADE, STEEL, ICE), RUST: (CORAL, IVORY)})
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
        (OUT/f'DockFishMarket{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for view in ('Front','Back','Side'):
        market=FishMarket(view)
        market.shade()
        market.building()
        market.receiving()
        market.display()
        market.awning()
        market.save()
