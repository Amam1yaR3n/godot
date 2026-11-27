"""Draw a single-wide home, its screened room and the shared shell drive at native scale."""
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (310, 272), (150, 154)
BODY = (-99,-32,99,32)
PORCH = (9,32,81,59)
STEPS = (53,59,78,75)
INK, DEEP, FRAME = '#645c51', '#415b57', '#789285'
CREAM, WHITE, SHADE = '#e6d8b8', '#f1e6ca', '#c7b99e'
AQUA, DARK_AQUA = '#80a69b', '#658b84'
METAL, STEEL = '#c1c4b7', '#9da69c'
WOOD, HONEY = '#a58465', '#c3a47d'
GLASS = '#587d79'


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class MobileHome:
    def __init__(self, view):
        self.view=view
        self.layers=[]

    def p(self,x,y,z=0):
        if self.view=='Back':
            x,y=-x,-y
        elif self.view=='Side':
            x,y=-y,x
        return ORIGIN[0]+round(x), ORIGIN[1]+round(.6*y-.8*z)

    def ground_depth(self,rect):
        return max(self.p(*q)[1] for q in corners(rect))-ORIGIN[1]

    def layer(self,name,rect,z=0):
        self.im=Image.new('RGBA',SIZE)
        self.d=ImageDraw.Draw(self.im)
        self.layers.append((name,self.im,self.ground_depth(rect),z))

    def poly(self,points,color,edge=None):
        self.d.polygon([self.p(*q) for q in points],fill=color,outline=edge)

    def line(self,points,color,width=1):
        self.d.line([self.p(*q) for q in points],fill=color,width=width)

    def box(self,rect,lo,hi,top,wall):
        pts=corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.p(*a)[0]>self.p(*b)[0]:
                self.poly([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],wall,INK)
        self.poly([(*p,hi) for p in pts],top,INK)

    def shadow(self):
        self.layer('CastShadow',BODY,-1)
        for rect in (BODY,PORCH):
            pts=[self.p(*q) for q in corners(rect)]
            self.d.polygon([(x+7,y+5) for x,y in pts],fill=(59,65,55,44))

    def window(self,cx,b,width,height,panes,curtains=False):
        d=self.d
        l,r=cx-width//2,cx+width//2
        t=b-height
        d.rectangle((l-1,t-1,r+1,b+1),fill=CREAM,outline=INK)
        d.rectangle((l+1,t+1,r-1,b-1),fill=GLASS,outline=DEEP)
        for i in range(panes):
            a=l+2+round(i*(width-3)/panes)
            c=l+2+round((i+1)*(width-3)/panes)
            if c-a>9:
                d.line((a+3,b-5,a+8,b-10),fill='#a2b8a7')
                d.line((a+6,b-5,a+10,b-9),fill='#81a599')
            if i:
                d.line((a,t+1,a,b-1),fill=SHADE,width=2)
        if curtains:
            for a in [l+2,r-6]:
                d.rectangle((a,t+2,a+4,b-2),fill='#dfd3b3')
                d.line((a+2,t+2,a+2,b-2),fill='#bdb59c')
        d.line((l,b+2,r,b+2),fill=SHADE)

    def body(self):
        self.layer('Residence',BODY)
        self.box((-98,-31,98,31),0,12,'#d8ccae','#c9bca0')
        self.box(BODY,12,71,CREAM,CREAM)
        if self.view=='Side':
            face=lambda u,z:(99,u,z)
            extent=32
        else:
            wy=32 if self.view=='Front' else -32
            face=lambda u,z:(u,wy,z)
            extent=99
        for h in range(16,71,8):
            self.line([face(-extent+1,h),face(extent-1,h)],'#cdbfa5')
        self.poly([face(-extent,23),face(extent,23),face(extent,28),face(-extent,28)],AQUA)
        if self.view!='Side':
            self.poly([face(-98,37),face(-64,27),face(-89,26),face(-98,30)],AQUA)
        _,base=self.p(*face(0,0))
        for u in range(-extent+7,extent-3,25):
            x,_=self.p(*face(u,0))
            self.d.line((x,base-8,x,base-2),fill='#a79e88')
            side=1 if self.view=='Front' else -1
            for dy in (4,7):
                self.d.line((x+2*side,base-dy,x+8*side,base-dy),fill='#8c8a78')
        if self.view=='Front':
            self.window(*self.p(-60,32,28),45,22,3,True)
            self.window(*self.p(-6,32,41),17,13,2)
            x,b=self.p(53,32,12)
            self.d.rectangle((x-10,b-40,x+10,b),fill=WHITE,outline=INK)
            self.d.rectangle((x-8,b-38,x+8,b-1),fill='#c29b69',outline='#84694e')
            self.d.rectangle((x-4,b-34,x+4,b-22),fill=GLASS,outline=INK)
            self.d.line((x-6,b-16,x-4,b-16),fill='#756044',width=2)
            self.d.rectangle((x+14,b-33,x+18,b-26),fill='#e8c788',outline=INK)
        elif self.view=='Back':
            for u,w in [(-61,33),(37,28)]:
                self.window(*self.p(u,-32,36),w,17,2)
            x,b=self.p(76,-32,13)
            self.d.line((x,b-17,x,b-1),fill=INK,width=3)
            self.d.line((x,b-15,x,b-2),fill=STEEL)
            self.d.rectangle((x-5,b-29,x+5,b-18),fill='#b4b5a5',outline=INK)
            self.d.ellipse((x-3,b-27,x+3,b-21),fill='#d9d6bd',outline='#86897b')
            x,b=self.p(8,-32,15)
            self.d.rectangle((x-8,b-8,x+8,b),fill=SHADE,outline='#9e927f')
        else:
            self.window(*self.p(99,0,36),31,16,2)
            x,b=self.p(99,-24,12)
            self.d.line((x,b,x,b-43),fill=INK,width=3)
            self.d.line((x,b-1,x,b-42),fill=STEEL)
            for dy in (8,32):
                self.d.line((x-2,b-dy,x+2,b-dy),fill='#818b80')
        self.roof()

    def roof(self):
        # Sections across the crown of the rolled aluminium roof.
        profile=[(-35,71),(-30,76),(-18,79),(18,79),(30,76),(35,71)]
        if self.view=='Side':
            self.poly([(101,y,h) for y,h in profile]+[(101,35,69),(101,-35,69)],METAL,INK)
        spans=list(zip(profile,profile[1:]))
        spans.sort(key=lambda s:self.p(0,(s[0][0]+s[1][0])/2)[1])
        for (a,ha),(b,hb) in spans:
            x,y=self.p(0,(a+b)/2)
            lit=x-ORIGIN[0]+y-ORIGIN[1]<0
            tone=METAL if ha==hb else ('#cdd0c2' if lit else '#aeb7ab')
            self.poly([(-101,a,ha),(101,a,ha),(101,b,hb),(-101,b,hb)],tone)
        for x in range(-92,99,18):
            self.line([(x,y,h) for y,h in profile],'#a8afa3')
        # Outline only the projected roof perimeter; keep shallow interlocking seams quiet.
        for x in (-101,101):
            self.line([(x,y,h) for y,h in profile],INK)
        for y in (-35,35):
            self.line([(-101,y,71),(101,y,71)],INK)
        if self.view!='Side':
            y=35 if self.view=='Front' else -35
            self.poly([(-101,y,71),(101,y,71),(101,y,67),(-101,y,67)],FRAME,DEEP)
        self.box((48,-13,73,5),79,82,STEEL,'#889487')
        self.box((50,-12,71,3),82,91,'#e6ddc4','#c0b9a0')
        pt=self.p(60,3,83) if self.view=='Front' else (self.p(60,-12,83) if self.view=='Back' else self.p(71,-4,83))
        x,b=pt
        self.d.rectangle((x-5,b-5,x+5,b-1),fill='#879187',outline=INK)
        self.d.line((x-3,b-3,x+3,b-3),fill='#b7bbab')
        x,y=self.p(-69,-10,80)
        self.d.rectangle((x-2,y-5,x+2,y+1),fill=STEEL,outline=INK)
        self.d.polygon([(x-5,y-4),(x-4,y-7),(x-1,y-9),(x+2,y-9),(x+5,y-6),(x+5,y-4)],fill=METAL,outline=INK)

    def canopy(self):
        self.layer('StripedAwning',(-88,32,-32,45))
        for x in (-85,-35):
            self.line([(x,32,38),(x,44,53)],DEEP,2)
        def point(x,y):
            return (x,y,60-(y-31)*.45)
        for i,x in enumerate(range(-88,-32,7)):
            self.poly([point(x,31),point(x+7,31),point(x+7,45),point(x,45)],WHITE if i%2==0 else '#d5b16f')
            self.poly([point(x,45),point(x+7,45),(x+7,45,50),(x,45,50)],CREAM if i%2==0 else '#b59462')
        self.line([point(-88,31),point(-32,31),point(-32,45),(-32,45,50),(-88,45,50),point(-88,45),point(-88,31)],INK)

    def porch(self):
        self.layer('ScreenRoom',PORCH)
        self.box(PORCH,0,10,HONEY,WOOD)
        for x in range(14,81,8):
            self.line([(x,33,10),(x,58,10)],'#ae9174')
        # Folding chair behind the insect screen.
        x,y=self.p(27,46,12)
        self.d.line((x-5,y,x+4,y-9),fill=INK,width=2)
        self.d.line((x+5,y,x-4,y-10),fill=INK,width=2)
        self.d.polygon([(x-6,y-16),(x+3,y-16),(x+5,y-9),(x-4,y-9)],fill='#ba8474',outline=INK)
        self.d.line((x-4,y-8,x+5,y-8),fill='#cc9c80',width=2)
        rects=[((9,59),(81,59))] if self.view=='Front' else [((81,59),(81,32))]
        if self.view=='Back':
            rects=[((9,32),(81,32))]
        for a,b in rects:
            l,t=self.p(*a,56)
            r,btm=self.p(*b,10)
            l,r=sorted((l,r))
            screen=Image.new('RGBA',SIZE)
            mesh=ImageDraw.Draw(screen)
            mesh.rectangle((l,t,r,btm),fill=(76,94,80,72))
            for yy in range(t+2,btm,3):
                for xx in range(l+1+(yy%2),r,4):
                    mesh.point((xx,yy),fill=(95,110,94,118))
            self.im.alpha_composite(screen)
            for xx in (l,r):
                self.d.line((xx,t,xx,btm),fill=DEEP,width=3)
                self.d.line((xx,t,xx,btm-1),fill=FRAME)
            self.d.line((l,btm-12,r,btm-12),fill=DEEP,width=2)
            self.d.line((l,btm,r,btm),fill=DEEP,width=2)
        if self.view=='Front':
            for u in (31,53,77):
                self.line([(u,59,10),(u,59,57)],DEEP,2)
            x,y=self.p(65,59,10)
            self.d.rectangle((x-11,y-35,x+11,y),outline=CREAM,width=2)
            self.d.line((x+6,y-19,x+8,y-19),fill=INK,width=2)
            self.d.line((x-9,y-2,x+8,y-17),fill='#9aab94')
        # The shed roof falls away from the home and terminates above the screen head.
        def roofpt(x,y):
            return (x,y,65-(y-29)*.18)
        self.poly([roofpt(x,y) for x,y in corners((6,29,84,61))],'#c6c6ae',INK)
        for x in range(13,82,12):
            self.line([roofpt(x,30),roofpt(x,60)],'#a5ae9d')
        self.line([roofpt(6,61),roofpt(84,61)],DEEP,3)

    def steps(self):
        self.layer('EntrySteps',STEPS)
        for i in sorted(range(3),key=lambda i:self.p(65,72-i*5)[1]):
            y=75-i*5
            self.box((53,y-5,78,y),0,(i+1)*3.3,HONEY,WOOD)

    def hitch(self):
        self.layer('TowFrame',(98,-14,124,14))
        for y in (-14,14):
            self.line([(98,y,12),(123,0,12)],INK,4)
            self.line([(98,y,13),(123,0,13)],STEEL,2)
        self.box((117,-3,122,3),0,2,STEEL,'#81877a')
        self.line([(120,0,2),(120,0,14)],INK,3)
        self.line([(120,0,3),(120,0,13)],STEEL)
        self.box((120,-2,126,2),12,15,METAL,'#919a8e')

    def save(self):
        name=self.view
        src=f'res://buildings/mobile_home/{name.lower()}.png'
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="{src}" id="art"]','',
               f'[node name="MobileHome{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for label,im,depth,z in self.layers:
            if z==0:
                ink_silhouette(im,INK,{DEEP:(FRAME,AQUA,STEEL,METAL)})
            l,t,r,b=im.getbbox()
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
            tile=im.crop((l,t,r,b))
            tiles.append((tile,row))
            nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                          'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
            row+=tile.height+2
        atlas=Image.new('RGBA',(max(im.width for im,_ in tiles),row-2))
        for im,y in tiles:
            atlas.paste(im,(0,y))
        atlas.save(OUT/(name.lower()+'.png'))
        nodes.extend(['[node name="Exterior" type="StaticBody2D" parent="."]',''])
        for label,foot in [('Home',corners(BODY)),('Porch',corners(PORCH)),('Steps',corners(STEPS)),('Drawbar',[(98,-14),(126,-2),(126,2),(98,14)])]:
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in (self.p(*q) for q in foot))
            nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Exterior"]',f'polygon = PackedVector2Array({coords})',''])
        (OUT/f'MobileHome{name}.tscn').write_text('\n'.join(nodes))


def draw_drive():
    # The west end meets the street. The shallow pull-offs meet all three sets of steps.
    im=Image.new('RGBA',(304,114))
    d=ImageDraw.Draw(im)
    pts=[(0,30),(16,35),(45,36),(86,35),(115,32),(153,23),(192,14),(214,9),
         (226,7),(227,16),(251,15),(273,20),(291,30),(299,41),(301,58),(294,72),
         (278,82),(264,92),(251,96),(227,93),(211,89),(183,88),(158,90),(132,88),
         (121,91),(97,91),(90,80),(67,75),(43,72),(20,71),(0,77)]
    d.polygon(pts,fill='#ccbfaa')
    # Gentle wheel paths in the compacted shell, drawn on the same native grid as the street.
    for y in (46,61):
        d.line([(0,y),(47,y+1),(98,y),(140,y-2),(184,y-7),(218,y-10)],fill='#c4b69e',width=2)
    rng=random.Random(406)
    for _ in range(870):
        x,y=rng.randrange(1,302),rng.randrange(4,110)
        if im.getpixel((x,y))[3] and im.getpixel((x+1,y))[3]:
            w=rng.choice([0,1,1,2])
            d.line((x,y,x+w,y),fill=rng.choice(['#d6cbb7','#ddd1bc','#bcae98']))
    for a,b in zip(pts[1:],pts[2:]):
        steps=max(abs(a[0]-b[0]),abs(a[1]-b[1]))
        for k in range(0,steps,3):
            x=round(a[0]+(b[0]-a[0])*k/steps)
            y=round(a[1]+(b[1]-a[1])*k/steps)
            x+=rng.randint(-2,2)
            y+=rng.randint(-2,2)
            d.line((x,y,x+1,y),fill='#c7bba3')
    # The lowered concrete curb crosses the public sidewalk at the western lot line.
    drive=Image.new('RGBA',(320,114))
    apron=ImageDraw.Draw(drive)
    apron.polygon([(2,25),(21,32),(21,76),(2,81)],fill='#d4c7af',outline='#b8aa95')
    apron.line((4,29,4,77),fill='#e1d5bf')
    apron.line((13,32,13,75),fill='#bfb19b')
    drive.alpha_composite(im,(16,0))
    drive.save(OUT/'shell_drive.png')


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        art=MobileHome(direction)
        art.shadow()
        art.body()
        art.canopy()
        art.porch()
        art.steps()
        art.hitch()
        art.save()
    draw_drive()
