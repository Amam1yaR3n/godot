"""Native pixel art for the marina office, lookout and covered bathhouse walk."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (330,336), (161,209)
INK, DARK = '#605e56', '#405d60'
SHELL, CREAM, SHADE = '#e4d5b9', '#f4e6c9', '#b5a58f'
SEA, FRAME, GLASS = '#5b817e', '#789d90', '#80a4aa'
WOOD, GRAIN, OAK = '#bea080', '#a4896e', '#d1b392'
CORAL, RUST = '#cc8a74', '#906958'
ROOM = (-62,-44,62,13)
DECK = (-76,-79,76,77)


def corners(rect):
    x,y,r,b=rect
    return [(x,y),(r,y),(r,b),(x,b)]


class MarinaOffice:
    def __init__(self,view):
        self.view=view
        self.elevation=0
        self.layers=[]
        self.footprints=[]

    def p(self,x,y,z=0):
        if self.view=='Back':
            x,y=-x,-y
        elif self.view=='Side':
            x,y=-y,x
        height = (z + self.elevation) * 1.21 if z else 0
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y-.8*height)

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

    def base_deck(self):
        self.layer('TimberDeck',DECK,-1)
        self.box((-115,4,-75,42),0,3,WOOD,GRAIN)
        for x in range(-113,-76,7):
            self.line([(x,5,3),(x,41,3)],GRAIN)
            for y in (8,37): self.d.point(self.p(x+2,y,3),fill='#9e846c')
        self.box(DECK,0,3,WOOD,GRAIN)
        for i,y in enumerate(range(-77,77,8)):
            self.line([(-75,y,3),(75,y,3)],GRAIN)
            for x in range(-66+(i%3)*19,72,59):
                self.line([(x,y+1,3),(x,y+7,3)],GRAIN)
                self.line([(x+2,y+3,3),(x+3,y+3,3)],'#a58d71')
        self.layer('Shade',DECK,-1)
        self.slab((-61,-43,65,21),3,(65,64,54,61))
        self.poly([(-63,13,3),(65,13,3),(68,51,3),(-58,44,3)],(72,75,66,38))
        self.slab((-52,-69,66,-44),3,(74,69,55,40))

    def bathhouse(self):
        self.layer('Bathhouse',ROOM)
        self.box(ROOM,3,80,SHELL,SHELL)
        at={'Front':lambda u,z:(u,13,z),'Back':lambda u,z:(u,-44,z),'Side':lambda u,z:(62,u,z)}[self.view]
        left,right=(-44,13) if self.view=='Side' else (-62,62)
        for z in range(9,80,8):
            self.line([at(left+1,z),at(right-1,z)],'#c5b7a1')
        for u in (left+2,right-2):
            self.line([at(u,4),at(u,78)],CREAM,3)
        self.face(at,left,3,right,8,FRAME,INK)
        if self.view=='Front':
            for x,shower in [(-48,True),(25,False)]:
                self.face(at,x-2,3,x+24,47,DARK,INK)
                self.face(at,x,4,x+22,44,SEA)
                self.face(at,x+3,7,x+19,17,'#547675','#496a68')
                self.line([at(x+2,21),at(x+6,21)],SHELL,2)
                cx,cy=self.p(*at(x+11,27))
                if shower:
                    self.d.line((cx-5,cy-3,cx-5,cy-5,cx-2,cy-6,cx,cy-4),fill=CREAM)
                    self.d.polygon([(cx-3,cy-2),(cx,cy-5),(cx+3,cy-2)],fill=CREAM)
                    for dx in (-3,0,3): self.d.line((cx+dx,cy,cx+dx-1,cy+2),fill=CREAM)
                else:
                    for dx in (-3,3):
                        self.d.rectangle((cx+dx-1,cy-5,cx+dx+1,cy-3),fill=CREAM)
                        self.d.line((cx+dx,cy-1,cx+dx,cy+3),fill=CREAM,width=3)
                        self.d.line((cx+dx-1,cy+2,cx+dx-1,cy+5),fill=CREAM)
            self.face(at,-16,15,16,38,CREAM,INK)
            self.face(at,-13,18,13,35,SEA)
            self.line([at(-10,27),at(10,27)],CREAM)
            for x in (-7,-1,5):
                self.line([at(x,23),at(x,31)],CREAM)
            self.line([at(7,23),at(10,22),at(12,24)],'#d8ab85')
        elif self.view=='Back':
            for x in (-47,4):
                self.face(at,x,33,x+24,46,FRAME,DARK)
                self.face(at,x+3,36,x+21,43,'#aabeb4')
                self.line([at(x-1,32),at(x+25,32)],SEA,2)
        else:
            self.face(at,-24,30,-3,47,FRAME,DARK)
            for z in (33,37,41,45):
                self.line([at(-21,z),at(-6,z)],'#c3cfbc',2)
        self.solid('BathhouseWall',ROOM)

    def posts(self):
        for x in (-62,62):
            rect=(x-3,51,x+3,57)
            self.layer('WestPillar' if x<0 else 'EastPillar',rect)
            self.box(rect,3,81,SHELL,SHELL)
            self.box((x-4,50,x+4,58),3,9,'#c6c9b6',FRAME)
            self.box((x-4,50,x+4,58),73,79,CREAM,'#b9ae99')
            self.solid('WestPillar' if x<0 else 'EastPillar',rect)

    def rail(self,a,b,base,top,posts=8):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        for i in range(posts+1):
            f=i/posts
            pt=(x+dx*f,y+dy*f)
            self.line([(*pt,base),(*pt,top)],'#a79e87',3)
            self.line([(*pt,base+1),(*pt,top-1)],SHELL)
        self.line([(*a,base+3),(*b,base+3)],'#b6ab94',2)
        self.line([(*a,top),(*b,top)],INK,3)
        self.line([(*a,top+1),(*b,top+1)],CREAM,2)

    def stairs(self):
        rect=(-59,-72,66,-44)
        self.layer('RearStair',rect)
        def height(x):return 4+(x+59)*76/108
        # The open underside shows the frost-glass windows behind the stair.
        for x in (18,60):
            self.box((x,-71,x+4,-67),3,height(min(x,49)),SEA,'#66857a')
        for y in (-46,-71):
            self.poly([(-59,y,3),(49,y,80),(49,y,74),(-50,y,3)],SEA,DARK)
        steps=list(range(12))
        if self.view=='Back': steps.reverse()
        for i in steps:
            x=-59+i*9
            h=10+i*6.35
            self.box((x,-71,x+9,-46),h-4,h,OAK,WOOD)
        self.box((49,-72,66,-39),75,81,OAK,SEA)
        for x in range(-57,50,12):
            z=height(x)
            self.line([(x,-71,z),(x,-71,z+17)],INK,3)
            self.line([(x,-71,z),(x,-71,z+17)],SHELL)
        self.line([(-58,-71,22),(50,-71,98)],DARK,4)
        self.line([(-58,-71,23),(50,-71,99)],FRAME,2)
        self.rail((50,-71),(65,-71),81,98,3)
        self.rail((65,-71),(65,-39),81,98,4)
        self.solid('StairFlight',rect)

    def windows(self,at,left,right,divisions):
        lo,hi=75,108
        self.face(at,left-2,lo-2,right+2,hi+1,FRAME,DARK)
        self.face(at,left,lo,right,hi,GLASS)
        # A desk radio, a monitor and stacked logbooks sit below the window reflections.
        self.face(at,left+5,lo+2,left+16,lo+7,'#607e81')
        self.line([at(left+8,lo+5),at(left+8,lo+13)],'#516e73')
        self.face(at,right-17,lo+3,right-8,lo+10,'#627f7e')
        self.face(at,right-15,lo+5,right-10,lo+8,'#90abaa')
        for j in range(divisions):
            a=left+(right-left)*j/divisions
            b=left+(right-left)*(j+1)/divisions
            self.poly([at(a+2,hi-12),at(a+4,hi-12),at(min(a+14,b-2),hi-2),at(min(a+10,b-4),hi-2)],'#a7c3bd')
            if j: self.line([at(a,lo),at(a,hi)],DARK,2)
        self.line([at(left-2,lo-3),at(right+2,lo-3)],DARK,2)

    def watch_room(self):
        floor=(-68,-46,68,60)
        self.layer('WatchRoom',floor)
        self.elevation=13
        self.box(floor,63,69,'#c9b89b',SEA)
        self.box((-58,-39,58,37),69,113,SHELL,SHELL)
        at={'Front':lambda u,z:(u,37,z),'Back':lambda u,z:(u,-39,z),'Side':lambda u,z:(58,u,z)}[self.view]
        if self.view=='Back':
            self.windows(at,-52,25,4)
            self.face(at,32,69,54,108,SEA,DARK)
            self.face(at,36,88,50,104,GLASS,DARK)
            self.line([at(35,82),at(40,82)],CREAM,2)
        else:
            l,r,n=(-52,52,5) if self.view=='Front' else (-33,31,3)
            self.windows(at,l,r,n)
        # The near section of rail can hide the sill but must leave the glass readable.
        segments=[((-66,58),(66,58),16),((-66,58),(-66,-40),12),((66,-40),(66,58),12)]
        if self.view=='Back':
            # The south and side returns belong behind the cabin in this projection.
            segments=[((-66,-40),(-66,58),12),((66,-39),(66,58),12)]
        for a,b,n in sorted(segments,key=lambda s:self.p((s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2)[1]):
            if self.view=='Side' and a[0]==b[0]==-66:continue
            self.rail(a,b,69,81,n)
        self.roof()
        self.elevation=0

    def roof(self):
        west,east=(-29,0,137),(29,0,137)
        rim=[(-66,-45,112),(66,-45,112),(66,45,112),(-66,45,112)]
        self.box((-66,-45,66,45),108,112,'#d2ab8e',SHELL)
        faces=[(rim[0],rim[1],east,west),(rim[1],rim[2],east),
               (rim[2],rim[3],west,east),(rim[3],rim[0],west)]
        for face in sorted(faces,key=lambda f:sum(self.p(*pt[:2])[1] for pt in f)/len(f)):
            a,b,*ridge=face
            cx=sum(self.p(*pt)[0] for pt in face)/len(face)
            fill=CORAL if cx<=ORIGIN[0] else '#c3826e'
            self.poly(face,fill,RUST)
            if a[1]==b[1]:
                stations=range(-57,65,13)
                for x in stations:
                    f=max(0,(abs(x)-29)/37)
                    start,end=(x,a[1],112),(x,a[1]*f,137-25*f)
                    self.line([start,end],'#ae7665')
                    self.line([(x+1,a[1],112),(x+1,end[1],end[2])],'#d89c82')
            else:
                for y in range(-36,45,12):
                    f=abs(y)/45
                    end=(a[0]*(29+37*f)/66,y,137-25*f)
                    self.line([(a[0],y,112),end],'#b47a67')
                    self.line([(a[0],y+1,112),(end[0],y+1,end[2])],'#d89c82')
        self.line([west,east],RUST,3)
        self.line([(-28,0,138),(28,0,138)],'#e5aa8c')
        self.line([(-24,0,137),(-24,0,166)],INK,3)
        self.line([(-24,0,138),(-24,0,165)],'#dbbe8c')
        self.poly([(-23,0,164),(-13,2,164),(-4,5,160),(-10,3,157),(-5,5,153),(-15,2,155),(-23,0,155)],CORAL,RUST)
        self.line([(-22,0,162),(-19,1,162),(-19,1,157)],CREAM)

    def save(self):
        v=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/marina_office/{v.lower()}.png" id="art"]','',
               f'[node name="MarinaOffice{v}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im, INK, {DARK: (SEA, FRAME, GLASS), RUST: (CORAL,)})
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
        (OUT/f'MarinaOffice{v}.tscn').write_text('\n'.join(nodes))


if __name__=='__main__':
    for view in ('Front','Back','Side'):
        office=MarinaOffice(view)
        office.base_deck()
        office.bathhouse()
        office.posts()
        office.stairs()
        office.watch_room()
        office.save()
