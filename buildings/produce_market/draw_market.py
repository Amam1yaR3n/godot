"""Native pixel source for the enclosed grocery and its walk-through fruit stand."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
from mounted_sign import paint_sign
from surface_wear import market_wall, worn_step
from swing_door import swing_sheet

SIZE, O = (300, 280), (150, 152)
INK, TIMBER, HONEY = '#625449', '#a77e58', '#dfb684'
WALL, SAND, IVORY = '#e4c99e', '#cbb18c', '#f8e6c4'
JADE, GLASS, DARK = '#78988a', '#527674', '#395c56'
RED, TILE = '#ae6d57', '#ce8d72'
CREAM_CAP = '#dacba8'
SHOP = (-124,-52,0,52)
RACKS = [(8,-3,51,44),(75,-3,116,44)]
POSTS = [(x,y,x+4,y+4) for x in (1,118) for y in (-27,56)]


def canvas():
    return Image.new('RGBA',SIZE)


def plan(box):
    x,y,r,b=box
    return [(x,y),(r,y),(r,b),(x,b)]


def panel(d,box,fill,edge=INK):
    d.rectangle(box,fill=fill,outline=edge)


def louver(d,x,y,w,h):
    panel(d,(x,y,x+w,y+h),SAND)
    panel(d,(x+2,y+2,x+w-2,y+h-2),DARK)
    for k in range(y+4,y+h-2,3):
        d.line((x+3,k,x+w-3,k),fill='#9da794')


def storefront(d,x,b):
    panel(d,(x+7,b-48,x+78,b-9),JADE,DARK)
    panel(d,(x+10,b-45,x+75,b-13),'#637772',DARK)
    d.line((x+11,b-29,x+73,b-29),fill=HONEY,width=2)
    for i,color in enumerate(('#d2b074','#bb7a61','#c9c18f','#cb9a60','#b6c0a4')):
        a=x+15+11*i
        d.rectangle((a+1,b-39,a+5,b-37),fill=CREAM_CAP)
        panel(d,(a,b-36,a+6,b-30),color,'#706859')
        d.line((a+2,b-33,a+4,b-33),fill=IVORY)
    for i,color in enumerate((TILE,'#a6ac69',HONEY)):
        a=x+13+i*20
        for dx,dy in ((3,0),(9,-3),(13,0)):
            d.ellipse((a+dx-3,b-20+dy,a+dx+3,b-14+dy),fill=color,outline='#887652')
        panel(d,(a,b-17,a+17,b-13),TIMBER)
    d.line((x+41,b-44,x+41,b-13),fill=JADE,width=2)
    d.line((x+13,b-32,x+21,b-40),fill='#b2c4ad')
    panel(d,(x+87,b-49,x+114,b),JADE,DARK)
    panel(d,(x+90,b-46,x+111,b-14),GLASS,DARK)
    d.line((x+94,b-30,x+105,b-41),fill='#aec2b0')
    d.line((x+99,b-31,x+106,b-38),fill='#8fae9e')
    panel(d,(x+91,b-11,x+110,b-3),'#5c8074',DARK)
    d.rectangle((x+108,b-27,x+109,b-19),fill=IVORY)
    d.line((x+86,b,x+115,b),fill=INK)


def fruit(d,x,y,kind,variant):
    if kind=='melon':
        d.ellipse((x-5,y-5,x+5,y+4),fill='#8d9b57',outline='#516745')
        d.arc((x-3,y-5,x+2,y+4),100,270,fill='#627c4c')
        d.line((x+2,y-3,x+3,y+1),fill='#acb376')
    elif kind=='slice':
        d.pieslice((x-7,y-6,x+7,y+6),0,180,fill='#a1ab75',outline='#566942')
        d.pieslice((x-6,y-5,x+6,y+4),0,180,fill='#e39173')
        d.point((x-2,y+1),fill='#775344')
        d.point((x+2,y),fill='#775344')
    elif kind=='banana':
        for dx,dy in ((0,0),(-1,-2)):
            p=[(x-5+dx,y-2+dy),(x-2+dx,y+dy),(x+2+dx,y-1+dy),(x+5+dx,y-4+dy),
               (x+4+dx,y+dy),(x+1+dx,y+3+dy),(x-3+dx,y+3+dy)]
            d.polygon(p,fill='#e4bd65',outline='#96783e')
            d.line((x-2+dx,y+1+dy,x+1+dx,y+1+dy),fill='#f3d483')
    elif kind=='mango':
        d.ellipse((x-4,y-4,x+4,y+4),fill='#d5ab60',outline='#96784a')
        d.arc((x-4,y-4,x+4,y+4),170,302,fill='#c27f58',width=2)
        d.point((x-1,y-2),fill='#e8c37d')
    else:
        d.ellipse((x-4,y-4,x+4,y+4),fill='#e5a254',outline='#a26f3d')
        d.line((x-2,y-1,x-1,y-2),fill='#f4c77f')
        if variant==0:
            d.point((x+1,y-3),fill='#79865a')


class View:
    def __init__(self,name):
        self.name=name

    def p(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=-y,x
        return O[0]+round(x),O[1]+round(.6*y-.8*z)

    def depth(self,box):
        return max(self.p(x,y)[1] for x,y in plan(box))-O[1]

    def poly(self,d,pts,fill,edge=None):
        d.polygon([self.p(*pt) for pt in pts],fill=fill,outline=edge)

    def line(self,d,pts,color,width=1):
        d.line([self.p(*pt) for pt in pts],fill=color,width=width)

    def slab(self,d,box,low,high,top,side,edge=INK):
        corners=plan(box)
        for a,c in zip(corners,corners[1:]+corners[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,low),(*c,low),(*c,high),(*a,high)],side,edge)
        self.poly(d,[(*pt,high) for pt in corners],top,edge)

    def sign(self,image):
        front = View('Front')
        mount = (-62, 50)
        paint_sign(image, self.p(*mount), front.p(*mount), front._paint_sign)

    def _paint_sign(self,d):
        profile=[(-101,92),(-101,97),(-87,97),(-87,103),(-74,103),(-74,109),
                 (-49,109),(-49,103),(-36,103),(-36,97),(-23,97),(-23,92)]
        for y in (48,52):
            self.poly(d,[(x,y,z) for x,z in profile],WALL,INK)
        for (x,h),(r,k) in zip(profile,profile[1:]):
            if h==k:
                self.poly(d,[(x,48,h),(r,48,h),(r,52,h),(x,52,h)],IVORY,INK)
        x,y=self.p(-63,53,93)
        d.ellipse((x-10,y-10,x+9,y+9),fill='#e7a15e',outline=INK)
        d.arc((x-8,y-8,x+7,y+7),165,248,fill='#f5c781',width=2)
        d.line((x+1,y-9,x+3,y-14),fill='#665f43',width=2)
        d.polygon([(x+3,y-12),(x+7,y-14),(x+12,y-13),(x+16,y-7),(x+9,y-7)],fill='#7d935e',outline='#526545')


    def awning(self,d):
        self.poly(d,[(x,y,z) for x,y,z in [(-122,52,74),(-2,52,74),(-2,62,68),(-122,62,68)]],JADE,DARK)
        for x in range(-115,-3,18):
            self.line(d,[(x,53,74),(x,61,68)],'#acbeaa')
        self.poly(d,[(-122,62,68),(-2,62,68),(-2,62,64),(-122,62,64)],GLASS,DARK)

    def shop(self):
        im=canvas()
        d=ImageDraw.Draw(im)
        if self.name=='Back':
            self.awning(d)
            self.sign(im)
        self.slab(d,SHOP,0,92,'#7e857a',WALL)
        left=min(self.p(*pt)[0] for pt in plan(SHOP))
        base=O[1]+self.depth(SHOP)
        w=104 if self.name=='Side' else 124
        for y in range(base-62,base-8,8):
            d.line((left+1,y,left+w-1,y),fill='#cfb38f')
        panel(d,(left,base-7,left+w,base),'#b67d68')
        for i in range(11,w,21):
            d.line((left+i,base-6,left+i,base-1),fill='#936958')
        if self.name=='Front':
            storefront(d,left,base)
        elif self.name=='Back':
            x=left+15
            panel(d,(x,base-47,x+26,base),JADE,DARK)
            panel(d,(x+2,base-45,x+24,base-1),"#506658",DARK)
            d.line((x+4,base-15,x+22,base-15),fill=TIMBER,width=2)
            panel(d,(left+49,base-45,left+87,base-9),JADE,DARK)
            panel(d,(left+51,base-43,left+85,base-12),"#90a097",DARK)
            for i,color in enumerate((WALL,TILE,"#bcc09a",HONEY,TILE)):
                a=left+53+i*6
                panel(d,(a,base-37,a+4,base-27),color,INK)
                d.line((a+1,base-35,a+3,base-35),fill=IVORY)
                panel(d,(a,base-21,a+4,base-14),CREAM_CAP if i%2 else HONEY,INK)
            d.line((left+51,base-26,left+85,base-26),fill=TIMBER,width=2)
            d.line((left+69,base-42,left+69,base-13),fill=DARK)
            d.rounded_rectangle((left+7,base-68,left+89,base-50),3,fill=DARK,outline=INK)
            fruit(d,left+17,base-59,"orange",0)
            letters=((3,4,5,5,3),(6,5,6,5,5),(2,5,5,5,2),(5,5,5,5,2),(7,4,6,4,7))
            for i,rows in enumerate(letters):
                for j,row in enumerate(rows):
                    for k in range(3):
                        if row & (4>>k):
                            px,py=left+29+i*10+k*2,base-64+j*2
                            d.rectangle((px,py,px+1,py+1),fill="#f1dfac")
            x=left+97
            d.line((x,base-65,x,base-9),fill=INK,width=3)
            panel(d,(x-5,base-35,x+5,base-21),'#b6b6a4')
            d.ellipse((x-3,base-33,x+3,base-27),fill='#86988a',outline=INK)
        else:
            louver(d,left+82,base-49,16,24)
        self.slab(d,(-125,-53,1,53),85,92,IVORY,SAND)
        self.poly(d,[(x,y,92) for x,y in plan((-120,-48,-4,48))],'#80887e',INK)
        for rect,h in [((-105,-39,-82,-22),105),((-33,6,-20,17),99)]:
            x,y,r,b=rect
            self.poly(d,[(a+3,c+4,92) for a,c in plan(rect)],'#6e776d')
            self.slab(d,rect,92,h,'#cdcab7','#a6aa98')
            a=min(self.p(*pt)[0] for pt in plan(rect))
            c=max(self.p(*pt)[0] for pt in plan(rect))
            n=max(self.p(*pt,h)[1] for pt in plan(rect))
            for off in (2,4):
                d.line((a+2,n+off,c-2,n+off),fill='#71796e')
            if h==105:
                cx,cy=self.p((x+r)//2,(y+b)//2,h)
                d.ellipse((cx-5,cy-2,cx+5,cy+2),fill='#9da490',outline='#7c8779')
        if self.name!='Back':
            self.sign(im)
            self.awning(d)
        return im

    def rack(self,box,second):
        x,y,r,b=box
        im=canvas()
        d=ImageDraw.Draw(im)
        def height(yy):
            return 32-(yy-y)*14/(b-y)
        for a,c in sorted(plan((x+2,y+2,r-4,b-4)),key=lambda a:self.p(*a)[1]):
            self.slab(d,(a,c,a+3,c+3),0,14,HONEY,TIMBER)
        corners=plan(box)
        top=[(*pt,height(pt[1])) for pt in corners]
        self.poly(d,top,'#92704e',INK)
        fruits=[]
        for i in range(2):
            for j in range(4):
                for k in range(2):
                    a=x+6+i*21+k*8+(j%2)*2
                    c=y+5+11*j+(k%2)*2
                    kind=(('melon' if i==0 else 'banana') if second else ('orange' if i==0 else 'mango'))
                    if second and i==0 and j==2 and k==1:
                        kind='slice'
                    fruits.append((self.p(a,c)[1],self.p(a,c,height(c)+3),kind,(j+k)%3))
        for _,pt,kind,variant in sorted(fruits):
            fruit(d,*pt,kind,variant)
        mid=x+(r-x)//2
        self.line(d,[(mid,y,height(y)+2),(mid,b,height(b)+2)],HONEY,2)
        for a,c in zip(corners,corners[1:]+corners[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,6),(*c,6),(*c,height(c[1])+1),(*a,height(a[1])+1)],TIMBER,INK)
                self.line(d,[(*a,height(a[1])-2),(*c,height(c[1])-2)],HONEY,2)
                self.line(d,[(*a,10),(*c,10)],'#926e50')
                for u in (.1,.9):
                    px=a[0]+(c[0]-a[0])*u
                    py=a[1]+(c[1]-a[1])*u
                    self.line(d,[(px,py,7),(px,py,height(py)-2)],'#bf946c',2)
                    d.point(self.p(px,py,height(py)-3),fill=INK)
        return im

    def post(self,rect):
        im=canvas()
        d=ImageDraw.Draw(im)
        x,y,r,b=rect
        h=72 if y<0 else 65
        self.slab(d,rect,0,h,IVORY,WALL)
        self.slab(d,(x-1,y-1,r+1,b+1),0,5,CREAM_CAP,SAND)
        step=10 if x<5 else -10
        self.line(d,[(x+2,y+2,h-12),(x+step,y+2,h-1)],INK,3)
        self.line(d,[(x+2,y+2,h-11),(x+step,y+2,h)],WALL,2)
        return im

    def canopy(self):
        im=canvas()
        d=ImageDraw.Draw(im)
        top=[(0,-30,78),(124,-30,78),(124,62,70),(0,62,70)]
        for a,c in zip(top,top[1:]+top[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[a,c,(c[0],c[1],c[2]-6),(a[0],a[1],a[2]-6)],WALL,INK)
        self.poly(d,top,RED,INK)
        for x in range(4,124,10):
            self.line(d,[(x,-29,78),(x,61,70)],'#965e4e',2)
            self.line(d,[(x-1,-29,78),(x-1,61,70)],TILE)
            d.point(self.p(x,58,70),fill=IVORY)
        return im


def build(name):
    v=View(name)
    layers=[]
    floor=canvas()
    v.poly(ImageDraw.Draw(floor),[(x,y,0) for x,y in plan((-127,-55,127,76))],'#c5b6a0','#a18e78')
    layers.append(('Apron',floor,-2,0))
    shade=canvas()
    sd=ImageDraw.Draw(shade)
    for dx in range(10):
        for rect in [SHOP,(0,-30,124,62)]:
            pts=[v.p(*a) for a in plan(rect)]
            sd.polygon([(x+dx,y+round(dx*.6)) for x,y in pts],fill=(66,56,48,44))
    layers.append(('Shadow',shade,-1,0))
    layers.append(('Grocery',v.shop(),0,v.depth(SHOP)))
    for i,rect in enumerate(POSTS):
        layers.append((f'Post{i+1}',v.post(rect),0,v.depth(rect)))
    for i,rect in enumerate(RACKS):
        layers.append((f'Rack{i+1}',v.rack(rect,i==1),0,v.depth(rect)))
    layers.append(('MetalRoof',v.canopy(),0,v.depth((0,-30,124,62))+1))
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/produce_market/{name.lower()}.png" id="art"]','',
           f'[node name="ProduceMarket{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    tiles=[]
    row=0
    for label,im,z,depth in layers:
        if z==0:
            ink_silhouette(im,INK,{DARK:(JADE,GLASS),'#815c4b':(RED,TILE)})
        if name == 'Back' and label == 'Grocery':
            market_wall(im, O)
        if name == 'Back' and label == 'Apron':
            worn_step(im, O, 20, 30)
        l,t,r,b=im.getbbox()
        assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
        tile=im.crop((l,t,r,b))
        tiles.append((tile,row))
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                      'centered = false',f'offset = Vector2({l-O[0]}, {t-O[1]-depth})','texture = ExtResource("art")',
                      'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
        row+=tile.height+2
    atlas=Image.new('RGBA',(max(im.width for im,_ in tiles),row-2))
    for tile,y in tiles:
        atlas.paste(tile,(0,y))
    atlas.save(OUT/f'{name.lower()}.png')
    if name=='Back':
        nodes.insert(3,'[ext_resource type="PackedScene" path="res://buildings/produce_market/entrance/GroveDoor.tscn" id="door"]')
        nodes.extend(['[node name="GroveEntrance" parent="." instance=ExtResource("door")]','position = Vector2(28,32)',''])
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,box in [('Shop',SHOP)]+[(f'Stall{i+1}',b) for i,b in enumerate(RACKS)]+[(f'Pier{i+1}',b) for i,b in enumerate(POSTS)]:
        points=[v.p(*pt) for pt in plan(box)]
        coords=', '.join(f'{x-O[0]}, {y-O[1]}' for x,y in points)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'ProduceMarket{name}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    def leaf(s):
        s.panel(0,0,21,43,JADE,DARK)
        s.panel(2,3,19,28,GLASS,DARK)
        s.line([(3,16),(12,5)],"#aec2b0",2)
        s.panel(4,17,14,23,IVORY,INK)
        s.line([(6,20),(12,20)],RED)
        s.panel(3,32,18,39,"#779783",DARK)
        s.line([(17,25),(17,31)],HONEY,2)
    swing_sheet((29,59),(3,11),leaf).save(OUT/"entrance/grove_leaf.png")
    for direction in ('Front','Back','Side'):
        build(direction)
