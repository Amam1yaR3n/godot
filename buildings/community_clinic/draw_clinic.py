"""Draw the clinic and dispensing window from a shared, pixel-scale plan."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

ORIGIN = (126, 143)
WALL = (-91,-34,91,34)
COUNTER = (14,34,84,42)
AWNING = (9,33,88,49)
INK, TRIM = '#625c51', '#947f69'
MILK, IVORY, MINT = '#f2ddba','#e9cfad','#b3c4a7'
SAND = '#ccbea5'
CORAL, BLUSH, CLAY = '#ce8971','#e5aa8e','#b08873'
GREEN, JADE, GLASS, GLINT = '#46685e','#769a88','#688c87','#b1c5b6'


def corners(box):
    x,y,r,b=box
    return [(x,y),(r,y),(r,b),(x,b)]


class Clinic:
    def __init__(self,view):
        self.view=view
        self.layers=[]

    def project(self,x,y,h=0):
        if self.view=='Back':
            x,y=-x,-y
        elif self.view=='Side':
            x,y=-y,x
        # Raise the door head, cornice and canopies together above counter height.
        h += 0.22 * max(0, h - 16)
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y-.8*h)

    def layer(self,name,rect,level=0):
        image=Image.new('RGBA',(256,250))
        depth=max(self.project(*p)[1] for p in corners(rect))-ORIGIN[1]
        self.layers.append((name,image,depth,level))
        self.pen=ImageDraw.Draw(image)

    def face(self,pts,color,edge=None):
        self.pen.polygon([self.project(*p) for p in pts],color,edge)

    def line(self,pts,color,width=1):
        self.pen.line([self.project(*p) for p in pts],color,width)

    def box(self,rect,lo,hi,top,side,edge=INK):
        pts=corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.project(*a)[0]>self.project(*b)[0]:
                self.face([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],side,edge)
        self.face([(*p,hi) for p in pts],top,edge)

    def walk(self):
        pad=(-95,-42,95,65)
        self.layer('Walk',pad,-2)
        self.box(pad,0,1,'#d5c7b1','#baad98','#948774')
        for x in (-62,-22,18,58):
            self.line([(x,35,1),(x,64,1)],'#c0b29e')
        self.layer('Shade',pad,-1)
        for rect,dx,dy in [(WALL,5,4),(AWNING,2,2)]:
            self.pen.polygon([(x+dx,y+dy) for x,y in
                              [self.project(*p) for p in corners(rect)]],(77,68,55,37))

    def point_on_wall(self,u,h):
        if self.view=='Side': return (91,-u,h)
        if self.view=='Back': return (-u,-34,h)
        return (u,34,h)

    def panel(self,l,b,r,t,fill,edge=None):
        self.face([self.point_on_wall(u,h) for u,h in [(l,b),(r,b),(r,t),(l,t)]],fill,edge)

    def stroke(self,l,b,r,t,fill,width=1):
        self.line([self.point_on_wall(l,b),self.point_on_wall(r,t)],fill,width)

    def window(self,l,r,b,t,panes):
        self.panel(l,b,r,t,MILK,TRIM)
        self.panel(l+2,b+2,r-2,t-2,GLASS,GREEN)
        for i in range(panes):
            a=l+2+(r-l-4)*i//panes
            if i: self.stroke(a,b+2,a,t-2,IVORY)
            self.stroke(a+3,b+5,a+9,b+12,GLINT)
        self.panel(l-1,b-2,r+1,b,MILK,TRIM)

    def front(self):
        self.window(-86,-53,18,43,3)
        self.panel(-49,0,3,59,CORAL,TRIM)
        self.panel(-43,1,-4,48,MILK,TRIM)
        self.panel(-40,1,-7,45,GREEN,INK)
        for x in (-38,-22):
            self.panel(x,4,x+13,42,GLASS)
            self.stroke(x+2,28,x+10,38,GLINT)
            self.stroke(x+3,9,x+7,14,'#8baba0')
        for x in (-26,-22): self.stroke(x,15,x,23,MILK,2)
        self.panel(-45,43,-2,48,MILK,TRIM)
        self.panel(14,16,84,44,MILK,TRIM)
        self.panel(16,18,82,42,'#506d66',GREEN)
        # Bottles sit behind two panes flanking the open central hatch.
        for start,end in ((17,32),(65,81)):
            self.panel(start,19,end,41,GLASS,GREEN)
            for j,x in enumerate(range(start+2,end-2,5)):
                self.panel(x,22,x+3,27+j%2,IVORY if j%2 else '#c5a784')
                self.stroke(x+1,28+j%2,x+2,28+j%2,'#d6d5bd')
            self.stroke(start+1,21,end-1,21,GREEN)
        self.panel(42,19,55,21,SAND,TRIM)
        self.panel(44,21,53,28,IVORY,INK)
        self.panel(46,23,51,26,'#73928b')

    def recess(self, x, w):
        floor = ORIGIN[1] + 20
        l, top = ORIGIN[0] + x, floor - 36
        self.pen.rectangle((l-2,top-2,l+w+1,floor+1), MILK, TRIM)
        self.pen.rectangle((l,top,l+w-1,floor), '#625e52', INK)
        for shelf in (12,25):
            for dx in range(2,w-4,7):
                self.pen.rectangle((l+dx,top+shelf-6,l+dx+4,top+shelf), IVORY, TRIM)
                self.pen.line((l+dx+1,top+shelf-3,l+dx+3,top+shelf-3), JADE)
            self.pen.line((l+1,top+shelf+1,l+w-2,top+shelf+1),SAND)

    def rear(self):
        self.panel(-66,0,-44,44,MILK,TRIM)
        self.panel(-64,1,-46,42,'#839487',INK)
        for h in (31,34,37): self.stroke(-60,h,-50,h,GREEN)
        self.stroke(-53,16,-48,16,MILK,2)
        for x in (13,55): self.window(x,x+25,30,46,1)

    def tower(self):
        # A shallow stepped parapet; reverse views show its fixing brackets.
        spans=[(-49,-43,68),(-43,-38,77),(-38,-9,85),(-9,-4,77),(-4,3,68)]
        for a,b,h in spans:
            self.box((a,28,b,35),60,h,BLUSH,CORAL,TRIM)
        if self.view=='Front':
            self.panel(-46,48,0,61,MILK,TRIM)
            x,y=self.project(-35,34,55)
            glyphs={'C':'111/100/100/100/111','L':'100/100/100/100/111',
                    'I':'111/010/010/010/111','N':'1001/1101/1011/1001/1001'}
            for c in 'CLINIC':
                rows=glyphs[c].split('/')
                for j,row in enumerate(rows):
                    for i,bit in enumerate(row):
                        if bit=='1': self.pen.point((x+i,y+j-2),GREEN)
                x+=len(rows[0])+1
            cx,cy=self.project(-23,35,72)
            self.pen.rectangle((cx-3,cy-7,cx+3,cy+7),GREEN)
            self.pen.rectangle((cx-7,cy-3,cx+7,cy+3),GREEN)
            self.pen.rectangle((cx-2,cy-6,cx+2,cy+6),JADE)
            self.pen.rectangle((cx-6,cy-2,cx+6,cy+2),JADE)
        elif self.view=='Back':
            for x in (-36,-12):
                self.box((x-1,23,x+1,29),60,66,'#c1b6a0',TRIM)

    def ac_unit(self):
        self.box((51,-27,76,-10),60,62,SAND,TRIM)
        self.box((53,-25,74,-12),62,74,'#d5cfbb','#b4b1a0')
        for h in (65,68,71):
            if self.view=='Side': a,b=(74,-22,h),(74,-15,h)
            else:
                y=-25 if self.view=='Back' else -12
                a,b=(56,y,h),(71,y,h)
            self.line([a,b],INK)

    def shell(self):
        self.layer('Clinic',WALL)
        self.box(WALL,0,57,IVORY,IVORY)
        left,right=(-34,34) if self.view=='Side' else (-91,91)
        a,b={'Side':(-33,33),'Front':(4,90),'Back':(-90,-4)}[self.view]
        self.panel(a,1,b,55,MINT)
        self.panel(left+1,1,right-1,7,CLAY)
        if self.view=='Front':
            self.front()
            self.recess(-42,37)
        elif self.view=='Back':
            self.panel(-89,8,-4,53,"#b78475",TRIM)
            self.rear()
            self.recess(-65,20)
            cx,cy=ORIGIN[0]-23,ORIGIN[1]-4
            self.pen.rectangle((cx-12,cy-7,cx+12,cy+6),MILK,TRIM)
            self.pen.rectangle((cx-2,cy-5,cx+2,cy+4),GREEN)
            self.pen.rectangle((cx-5,cy-2,cx+5,cy+1),GREEN)
        else:
            self.window(-27,-3,29,44,1)
            self.window(3,27,29,44,1)
        self.box((-93,-36,93,36),54,59,MILK,JADE)
        self.box((-93,-36,93,36),59,61,MILK,IVORY)
        self.face([(*p,61) for p in corners((-90,-33,90,33))],SAND,TRIM)
        for x in (-60,0,60):
            self.line([(x,-32,61),(x,32,61)],'#c0b49d')
        self.line([(-89,0,61),(89,0,61)],'#c0b49d')
        if self.view=='Front':
            self.ac_unit()
            self.tower()
            # Nameplate and entry cornice wrap over the main roof trim.
            self.box((-46,34,0,38),44,47,MILK,IVORY)
        else:
            self.tower()
            self.ac_unit()

    def awnings(self):
        self.layer('RearCanopy',(43,-45,67,-33))
        self.box((41,-46,69,-33),43,47,IVORY,SAND)
        self.layer('DispensingCounter',COUNTER)
        self.box(COUNTER,16,20,MILK,SAND)
        self.layer('PharmacyAwning',AWNING)
        l,t,r,b=AWNING
        self.face([(l,t,58),(l,b,51),(l,b,46),(l,t,52)],CORAL,TRIM)
        for i,a in enumerate(range(l,r,8)):
            end=min(a+8,r)
            col=MILK if i%2 else BLUSH
            self.face([(a,t,58),(end,t,58),(end,b,51),(a,b,51)],col)
            self.face([(a,b,51),(end,b,51),(end,b,48),(end-1,b,46),(a+1,b,46),(a,b,48)],
                      IVORY if i%2 else CORAL)
        if self.view=='Side':
            self.face([(r,t,58),(r,b,51),(r,b,47),(r,t,52)],CORAL,TRIM)
        self.line([(l,t,58),(r,t,58)],TRIM)
        if self.view=='Front':
            x,y=self.project(49,40,61)
            self.pen.rounded_rectangle((x-11,y-6,x+11,y+6),radius=4,fill=MILK,outline=TRIM)
            for j,row in enumerate(('111100000','100010000','111100000','101001001','100100110','000000110','000001001')):
                for i,bit in enumerate(row):
                    if bit=='1': self.pen.point((x-5+i,y-3+j),'#9e6455')
        else:
            self.box((39,36,59,39),56,68,MILK,IVORY)

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]',f'[ext_resource type="Texture2D" path="res://buildings/community_clinic/{view}.png" id="art"]',
               f'[node name="CommunityClinic{self.view}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2']
        if self.view in ('Front','Back'):
            east = self.view == 'Front'
            door = 'EastClinicDoor' if east else 'WestClinicDoor'
            scene.insert(2, f'[ext_resource type="PackedScene" path="res://buildings/community_clinic/entrance/{door}.tscn" id="door"]')
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name!='Shade': ink_silhouette(image,INK)
            l,t,r,b=image.getbbox()
            assert 0<l<r<image.width and 0<t<b<image.height
            tile=image.crop((l,t,r,b))
            tiles.append((row,tile))
            scene.append(f'[node name="{name}" type="Sprite2D" parent="."]\nposition = Vector2(0,{depth})\nz_index = {level}\ncentered = false\noffset = Vector2({l-ORIGIN[0]},{t-ORIGIN[1]-depth})\ntexture = ExtResource("art")\nregion_enabled = true\nregion_rect = Rect2(0,{row},{tile.width},{tile.height})')
            row+=tile.height+2
        atlas=Image.new('RGBA',(max(tile.width for _,tile in tiles),row-2))
        for y,tile in tiles: atlas.paste(tile,(0,y))
        atlas.save(ROOT/f'{view}.png')
        if self.view in ('Front','Back'):
            x = -24 if east else -55
            scene.append(f'[node name="ClinicEntrance" parent="." instance=ExtResource("door")]\nposition = Vector2({x},22)')
        scene.append('[node name="Footprint" type="StaticBody2D" parent="."]')
        for name,rect in [('Walls',WALL),('Counter',COUNTER)]:
            coords=[self.project(*p) for p in corners(rect)]
            poly=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in coords)
            scene.append(f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]\npolygon = PackedVector2Array({poly})')
        (ROOT/f'CommunityClinic{self.view}.tscn').write_text('\n\n'.join(scene)+'\n')


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        clinic=Clinic(direction)
        clinic.walk()
        clinic.shell()
        clinic.awnings()
        clinic.save()
