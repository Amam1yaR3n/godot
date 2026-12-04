"""Native pixel art for the bait window, roof sign and covered charter landing."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
from mounted_sign import place_sign

SIZE, ORIGIN = (300,280),(132,164)
HOUSE = (-60,-32,60,35)
PORCH = (-58,-84,60,-32)
INK, DARK = '#65584f','#384f50'
MINT, LINE, PALE = '#a1bbaa','#86a393','#bad0ba'
CREAM, TRIM = '#efdeba','#c6b69a'
TEAK, BOARD, OAK = '#94795d','#ba9975','#d4b58b'
RUST, CORAL, ROOF_EDGE = '#b87564','#cd9179','#8f5f55'


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class Shack:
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

    def docks(self):
        self.layer('Landing',(-58,-157,104,49),-1)
        for rect,step in [(PORCH,7),((61,-84,104,49),8),((-15,-157,15,-84),6)]:
            x,y,r,b=rect
            self.box(rect,0,4,BOARD,TEAK)
            for i,v in enumerate(range(y+step,b,step)):
                self.line([(x+1,v,4),(r-1,v,4)],'#a68a6e')
                if r-x>70:
                    u=x+17+(i*31)%(r-x-28)
                    self.line([(u,v,4),(u,v-step+1,4)],'#a68a6e')
                if i%3==0:
                    self.line([(x+4,v+1,4),(x+14,v+1,4)],'#c7a986')
        for i,y in enumerate((-79,-16,43)):
            x=100
            rect=(x-3,y-3,x+3,y+3)
            self.layer('WalkPile'+str(i+1),rect)
            self.box(rect,1,16,OAK,TEAK)
            self.box((x-4,y-4,x+4,y+4),10,13,'#d4b98b','#b39b79')
            self.footprints.append(('Pile'+str(i+1),rect))

    def sales_window(self):
        d=self.d
        left,t=self.p(-49,35,50)
        right,b=self.p(13,35,17)
        d.rectangle((left-2,t-2,right+2,b+1),fill=CREAM,outline=INK)
        d.rectangle((left,t,right,b),fill='#506363',outline=DARK)
        d.rectangle((left+2,t+2,right-2,t+7),fill='#405353')
        d.line((left+2,b-7,left+33,b-7),fill=TEAK,width=2)
        for i,col in enumerate(('#b0896e','#c9ad87','#9bad9a','#bf8b78')):
            a=left+4+i*6
            d.rectangle((a,b-13,a+3,b-8),fill=col)
            d.line((a,b-13,a+3,b-13),fill=CREAM)
        for u,offset,col in [(-8,1,'#d38b72'),(-1,5,'#86aca1'),(6,0,'#d1b77f')]:
            x,y=self.p(u,35,47)
            y+=offset
            d.line((x,y,x,y+6),fill=TRIM)
            d.ellipse((x-2,y+4,x+2,y+11),fill=col,outline=INK)
            d.line((x-1,y+8,x+1,y+8),fill=CREAM)
        self.box((-51,35,15,43),16,19,OAK,TEAK)
        self.box((-38,36,-24,41),19,23,'#c3c1a8','#8f9b91')
        self.box((-7,36,3,41),19,24,'#b1c3b2','#657f78')
        for u in (-48,12):
            self.line([(u,36,34),(u,48,50)],INK,3)
            self.line([(u,36,35),(u,48,51)],OAK)
        def lid(u,v):
            return u,v,54-(v-34)*.25
        self.poly([lid(u,v) for u,v in corners((-52,34,16,49))],'#d7af69',INK)
        for u in range(-48,16,10):
            self.line([lid(u,35),lid(u,48)],'#b99761')
        self.line([lid(-51,49),lid(15,49)],'#e6c382',2)
        for u in (-44,8):
            self.line([lid(u,35),lid(u+4,35)],DARK,2)
        x,b=self.p(40,35,2)
        d.rectangle((x-12,b-42,x+12,b),fill=CREAM,outline=INK)
        d.rectangle((x-9,b-40,x+9,b-1),fill=BOARD,outline=INK)
        d.rectangle((x-6,b-35,x+6,b-21),fill='#6d9190',outline=DARK)
        d.line((x,b-34,x,b-21),fill=TRIM)
        d.line((x-6,b-28,x+6,b-28),fill=TRIM)
        for dx in (-5,1,6):
            d.line((x+dx,b-17,x+dx,b-4),fill=TEAK)
        d.rectangle((x-7,b-19,x-5,b-17),fill='#ddbf7b')

    def sailfish(self):
        front = Shack("Front")
        front.layer("Sign", HOUSE)
        front._paint_sign()
        mount = (0, 0)
        place_sign(self.layers[-1][1], front.layers[-1][1], self.p(*mount), front.p(*mount))

    def _paint_sign(self):
        def pt(u,h):
            return u,0,100+(h-96)*1.32+u*.075
        for u in (-17,15):
            self.line([(u,0,78),pt(u,98)],INK,3)
            self.line([(u,0,79),pt(u,98)],TRIM)
        shape=[(-45,109),(-36,106),(-28,98),(-20,100),(-13,104),(-11,113),(-15,119),
               (-9,118),(-1,114),(8,108),(13,104),(21,103),(28,100),(48,101),(28,97),
               (17,96),(7,92),(1,89),(4,95),(-10,94),(-25,96),(-29,95),(-36,87),(-43,84),
               (-36,94),(-34,98),(-38,102)]
        self.poly([pt(u,h) for u,h in shape],'#507d80',DARK)
        self.poly([pt(u,h) for u,h in [(-26,97),(-12,98),(1,98),(14,100),(22,99),(37,100),
                                                (22,97),(9,95),(-7,95)]],'#d8caa3')
        for u,h in [(-12,113),(-7,113),(-2,110),(3,108)]:
            self.line([pt(u,h),pt(u+3,104)],'#83aaa3')
        self.d.point(self.p(*pt(20,101)),fill=DARK)

    def house(self):
        self.layer('Shade',HOUSE,-1)
        self.poly([(x+7,y+8,0) for x,y in corners(HOUSE)],(59,63,54,45))
        self.poly([(x+3,y+4,4) for x,y in corners(PORCH)],(60,66,59,39))
        self.layer('Shack',HOUSE)
        self.box(HOUSE,0,4,'#c7bca3','#ab9f87')
        self.box(HOUSE,4,59,MINT,MINT)
        if self.view=='Side':
            face=lambda u,h:(60,u,h)
            lo,hi=-32,35
            self.poly([(60,-32,59),(60,35,59),(60,0,80)],MINT,INK)
        else:
            y=35 if self.view=='Front' else -32
            face=lambda u,h:(u,y,h)
            lo,hi=-60,60
        for h in range(9,59,7):
            self.line([face(lo+1,h),face(hi-1,h)],LINE)
            self.line([face(lo+1,h+1),face(hi-1,h+1)],PALE)
        for u in (lo+2,hi-2):
            self.line([face(u,4),face(u,58)],TRIM,4)
            self.line([face(u,5),face(u,58)],CREAM,2)
        if self.view=='Front':
            self.sales_window()
        elif self.view=='Side':
            x,b=self.p(*face(0,21))
            self.d.rectangle((x-11,b-18,x+11,b+1),fill=CREAM,outline=INK)
            for j in range(4):
                self.d.rectangle((x-8,b-15+j*4,x+8,b-13+j*4),fill=TRIM)
                self.d.line((x-8,b-13+j*4,x+8,b-13+j*4),fill='#897e6c')
        else:
            x,b=self.p(*face(28,20))
            self.d.rectangle((x-11,b-15,x+11,b),fill=CREAM,outline=INK)
            self.d.rectangle((x-9,b-13,x+9,b-2),fill='#6b8c85',outline=DARK)
            self.d.line((x,b-13,x,b-2),fill=TRIM)
        slopes=[(-36,0,59,81),(0,39,81,59)]
        for a,b,ha,hb in sorted(slopes,key=lambda s:self.p(0,(s[0]+s[1])/2)[1]):
            sx,sy=self.p(0,(a+b)/2)
            lit=sx-ORIGIN[0]+sy-ORIGIN[1]<0
            self.poly([(-64,a,ha),(64,a,ha),(64,b,hb),(-64,b,hb)],CORAL if lit else '#c18570',ROOF_EDGE)
            for u in range(-55,64,14):
                self.line([(u,a,ha),(u,b,hb)],'#aa7260')
                self.line([(u+2,a,ha),(u+2,b,hb)],'#dda48b')
            for u,t in [(-44,.73),(9,.29),(41,.84)]:
                y=a+(b-a)*t
                h=ha+(hb-ha)*t
                self.line([(u,y,h),(u+4,y,h)],'#cda58a')
                self.line([(u+3,y+1,h),(u+6,y+1,h)],'#b18a73')
        if self.view=='Side':
            self.poly([(64,-36,59),(64,0,81),(64,39,59),(64,39,55),(64,0,77),(64,-36,55)],CREAM,INK)
        else:
            y=39 if self.view=='Front' else -36
            self.poly([(-64,y,59),(64,y,59),(64,y,55),(-64,y,55)],CREAM,INK)
        self.line([(-64,0,81),(64,0,81)],ROOF_EDGE,3)
        self.line([(-63,0,82),(63,0,82)],'#d59b81')
        self.sailfish()
        self.footprints.extend([('Room',HOUSE),('Counter',(-51,35,15,43))])

    def waiting_gallery(self):
        bench=(-49,-72,-14,-59)
        self.layer('WaitingBench',bench)
        for x in (-47,-18):
            self.box((x,-71,x+3,-61),4,13,BOARD,TEAK)
        self.box(bench,13,16,OAK,TEAK)
        for h in (20,26):
            self.box((-49,-61,-14,-58),h,h+4,OAK,TEAK)
        for x in (-47,-18):
            self.line([(x,-59,15),(x,-59,30)],TEAK,2)
        self.footprints.append(('Bench',bench))
        for x in (-54,54):
            rect=(x-3,-82,x+3,-76)
            self.layer('WestPost' if x<0 else 'EastPost',rect)
            self.box(rect,4,57,OAK,BOARD)
            self.box((x-4,-83,x+4,-75),4,9,'#c8beaa','#ab9c86')
            self.line([(x,-79,43),(x+(-10 if x>0 else 10),-79,56)],TEAK,3)
            if x<0:
                cx,cy=self.p(x,-83,29)
                self.d.line((cx-4,cy-5,cx,cy-13,cx+4,cy-5),fill=TEAK)
                box=(cx-7,cy-7,cx+7,cy+7)
                self.d.ellipse(box,outline=INK,width=5)
                inner=(cx-6,cy-6,cx+6,cy+6)
                self.d.ellipse(inner,outline='#c87b67',width=3)
                for ang in (30,120,210,300):
                    self.d.arc(inner,ang,ang+29,fill=CREAM,width=3)
            self.footprints.append(('Post'+str(abs(x))+('W' if x<0 else 'E'),rect))
        self.layer('WaitingRoof',(-60,-85,60,-29))
        def roof(u,v):
            return u,v,56+(v+85)*7/56
        self.poly([roof(u,v) for u,v in corners((-60,-85,60,-29))],'#a3b3a5',INK)
        for u in range(-55,60,12):
            self.line([roof(u,-84),roof(u,-30)],'#87998d')
            self.line([roof(u+2,-84),roof(u+2,-30)],'#c1c9b6')
        self.line([roof(-60,-85),roof(60,-85)],DARK,3)

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/bait_charter_shack/{v.lower()}.png" id="art"]','',
               f'[node name="BaitCharterShack{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im,INK,{DARK:('#507d80','#a3b3a5'),ROOF_EDGE:(RUST,CORAL,'#c18570')})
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
        (OUT/f'BaitCharterShack{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        shack=Shack(direction)
        shack.docks()
        shack.house()
        shack.waiting_gallery()
        shack.save()
