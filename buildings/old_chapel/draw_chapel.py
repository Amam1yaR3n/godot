"""Build the timber chapel's three native-pixel views from the same plan."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

WALL = (-46, -65, 46, 65)
ORIGIN = (141, 212)
INK, TRIM = '#625a4c', '#98856e'
SIDING, SEAM, IVORY = '#dfcdb0', '#c3b299', '#f2dfbc'
ROOF, LIGHT_ROOF, DARK_ROOF = '#81998c', '#a2b3a1', '#617e76'
GOLD, CORAL, GLASS = '#e0b575', '#cb9174', '#81a196'
BRONZE, BROWN = '#ab8657', '#896847'
STONE, STONE_TOP = '#b6a690', '#d5c5a9'
BELL_Y = 42


def corners(rect):
    x, y, r, b = rect
    return [(x,y), (r,y), (r,b), (x,b)]


class Chapel:
    def __init__(self, view):
        self.view = view
        self.layers = []

    def project(self, x, y, z=0):
        # The front steps stay on the original pavement line.
        x *= 1.22
        y = 65 + (y - 65) * 1.14
        z *= 1.24
        if self.view == 'Back':
            x, y = -x, -y
        elif self.view == 'Side':
            x, y = -y, x
        return ORIGIN[0]+round(x), ORIGIN[1]+round(.6*y-.8*z)

    def layer(self, name, rect, level):
        image = Image.new('RGBA', (284,306))
        depth = max(self.project(*p)[1] for p in corners(rect))-ORIGIN[1]
        self.layers.append((name, image, depth, level))
        self.pen = ImageDraw.Draw(image)

    def face(self, pts, color, edge=None):
        self.pen.polygon([self.project(*p) for p in pts], color, edge)

    def line(self, pts, color, width=1):
        self.pen.line([self.project(*p) for p in pts], color, width)

    def box(self, rect, low, high, top, wall):
        pts = corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.project(*a)[0] > self.project(*b)[0]:
                self.face([(*a,low),(*b,low),(*b,high),(*a,high)],wall,INK)
        self.face([(*p,high) for p in pts],top,INK)

    def ground(self):
        self.layer('Walk',(-21,65,21,101),-2)
        self.box((-21,65,21,101),0,1,'#d7c6a9',STONE)
        self.line([(-20,95,1),(20,95,1)],SEAM)
        self.layer('Shade',WALL,-1)
        self.pen.polygon([(x+4,y+4) for x,y in [self.project(*p) for p in corners(WALL)]],
                         (73,67,54,45))
        self.layer('Steps',(-20,65,20,88),-1)
        for i in range(3):
            self.box((-20+i,65,20-i,88-i*7),2*i,2*i+2,STONE_TOP,STONE)

    def wall_point(self, u, z):
        if self.view == 'Front': return (u,65,z)
        if self.view == 'Back': return (-u,-65,z)
        return (46,-u,z)

    def panel(self, pts, color, edge=None):
        self.face([self.wall_point(*p) for p in pts],color,edge)

    def stripe(self, x1, z1, x2, z2, color, width=1):
        self.line([self.wall_point(x1,z1),self.wall_point(x2,z2)],color,width)

    def window(self, u, half, base, top):
        def arch(w, b, t):
            return [(u-w,b),(u-w,t-11),(u-w+2,t-6),(u,t),
                    (u+w-2,t-6),(u+w,t-11),(u+w,b)]
        self.panel(arch(half+2,base-2,top+3),IVORY,TRIM)
        self.panel(arch(half,base,top),GLASS,INK)
        mid=(base+top)//2
        self.panel([(u,top-2),(u+half-1,top-11),(u,mid+4),(u-half+1,top-11)],CORAL)
        self.stripe(u,base+1,u,top-2,INK)
        self.panel([(u,mid+5),(u+half-1,mid),(u,mid-5),(u-half+1,mid)],GOLD,INK)
        self.stripe(u-half+1,base+6,u+half-1,base+6,INK)
        self.stripe(u-half-2,base-2,u+half+2,base-2,TRIM,2)

    def rose(self):
        x,y=self.project(0,65,64)
        self.pen.ellipse((x-11,y-10,x+11,y+10),IVORY,INK)
        self.pen.ellipse((x-8,y-8,x+8,y+8),'#a57c59',TRIM)
        # The dark lead came separates the four petals at one-pixel scale.
        for dx,dy in [(0,-1),(1,0),(0,1),(-1,0)]:
            self.pen.polygon([(x+dx*2,y+dy*2),(x+dx*4-dy*2,y+dy*4+dx*2),
                              (x+dx*7,y+dy*7),(x+dx*4+dy*2,y+dy*4-dx*2)],GOLD)
        self.pen.rectangle((x-1,y-1,x+1,y+1),'#edd8a3')

    def nave(self):
        self.layer('Chapel',WALL,0)
        self.box(WALL,0,60,SIDING,SIDING)
        half=65 if self.view=='Side' else 46
        if self.view!='Side':
            self.panel([(-46,59),(0,95),(46,59)],SIDING,TRIM)
        for h in range(12,94,7):
            if self.view=='Side' and h>=60: break
            span=half-2 if h<=60 else int(46*(95-h)/35)-2
            if span>1: self.stripe(-span,h,span,h,SEAM)
        self.panel([(-half,0),(half,0),(half,7),(-half,7)],STONE,INK)
        for x in range(-half+12,half-2,21):
            self.stripe(x,1,x,6,TRIM)
        for x in (-half+2,half-3):
            self.stripe(x,8,x,57,IVORY,2)
        if self.view=='Front':
            for u in (-31,31): self.window(u,5,16,45)
            self.panel([(-18,6),(18,6),(18,47),(-18,47)],IVORY,TRIM)
            self.panel([(-14,6),(14,6),(14,44),(-14,44)],'#b68b5f',INK)
            self.stripe(0,6,0,44,BROWN)
            for a in (-12,2):
                for lo,hi in [(10,21),(27,40)]:
                    self.panel([(a,lo),(a+9,lo),(a+9,hi),(a,hi)],'#c2976a',BROWN)
            for x in (-2,2): self.stripe(x,21,x,26,GOLD)
            self.stripe(-19,48,19,48,TRIM,3)
            self.stripe(-19,49,19,49,IVORY)
            self.rose()
        elif self.view=='Back':
            self.window(0,12,17,65)
        else:
            for u in (-43,0,43): self.window(u,8,16,48)

    def roof(self):
        # Front and rear show both pitches. The east elevation sees the near pitch last.
        for sign in (-1,1):
            edge=sign*50
            fill=LIGHT_ROOF if ((sign<0) != (self.view=='Back')) else ROOF
            self.face([(0,-68,97),(edge,-68,58),(edge,68,58),(0,68,97)],fill,DARK_ROOF)
            for y in (-50,-24,2,28,54):
                seam='#92a694' if fill==LIGHT_ROOF else '#718a7f'
                self.line([(0,y,97),(edge,y,58)],seam)
            self.line([(edge,-68,58),(edge,68,58)],DARK_ROOF,2)
        self.line([(0,-68,97),(0,68,97)],'#b4c0ad',2)
        if self.view!='Side':
            y=68 if self.view=='Front' else -68
            for dz,color in [(0,DARK_ROOF),(-2,IVORY),(-4,TRIM)]:
                self.line([(-50,y,58+dz),(0,y,97+dz),(50,y,58+dz)],color)

    def belfry(self):
        y=BELL_Y
        self.box((-13,y-13,13,y+13),88,97,IVORY,SIDING)
        self.box((-15,y-15,15,y+15),96,100,IVORY,SIDING)
        posts=[(x,y+d) for x in (-11,11) for d in (-11,11)]
        posts.sort(key=lambda p:self.project(*p)[1])
        def post(x,v):
            self.box((x-2,v-2,x+2,v+2),100,138,IVORY,SIDING)
        for p in posts[:2]: post(*p)
        cx,cy=self.project(0,y,116)
        self.pen.rectangle((cx-10,cy-8,cx+10,cy-7),BROWN)
        self.pen.line((cx,cy-8,cx,cy-4),INK,2)
        self.pen.polygon([(cx-2,cy-5),(cx+2,cy-5),(cx+4,cy-3),(cx+5,cy+3),
                          (cx+7,cy+6),(cx+7,cy+7),(cx-7,cy+7),(cx-7,cy+6),
                          (cx-5,cy+3),(cx-4,cy-3)],BRONZE,INK)
        self.pen.line((cx-3,cy-2,cx-4,cy+3),GOLD,2)
        self.pen.line((cx-5,cy+5,cx+5,cy+5),GOLD)
        self.pen.rectangle((cx-1,cy+8,cx+1,cy+9),BROWN)
        for p in posts[2:]: post(*p)
        self.box((-16,y-16,16,y+16),137,140,IVORY,STONE)
        pts=corners((-17,y-17,17,y+17))
        faces=sorted(zip(pts,pts[1:]+pts[:1]),key=lambda ab:
                     sum(self.project(*p)[1] for p in ab))
        for a,b in faces:
            mid=(self.project(*a)[0]+self.project(*b)[0])/2
            fill=LIGHT_ROOF if mid<cx else DARK_ROOF if mid>cx else ROOF
            self.face([(*a,140),(*b,140),(0,y,159)],fill,DARK_ROOF)
        x,t=self.project(0,y,159)
        self.pen.rectangle((x-1,t-13,x+1,t),IVORY,INK)
        self.pen.rectangle((x-5,t-10,x+5,t-8),IVORY,INK)
        self.pen.line((x,t-12,x,t-1),IVORY)
        self.pen.line((x-4,t-9,x+4,t-9),IVORY)

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]',f'[ext_resource type="Texture2D" path="res://buildings/old_chapel/{view}.png" id="art"]',
               f'[node name="OldChapel{self.view}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2']
        row=0
        tiles=[]
        for name,image,depth,z in self.layers:
            if name!='Shade': ink_silhouette(image,INK)
            l,t,r,b=image.getbbox()
            assert 0<l<r<image.width and 0<t<b<image.height
            crop=image.crop((l,t,r,b))
            tiles.append((crop,row))
            scene.append(f'[node name="{name}" type="Sprite2D" parent="."]\nposition = Vector2(0,{depth})\nz_index = {z}\ncentered = false\noffset = Vector2({l-ORIGIN[0]},{t-ORIGIN[1]-depth})\ntexture = ExtResource("art")\nregion_enabled = true\nregion_rect = Rect2(0,{row},{r-l},{b-t})')
            row+=b-t+2
        atlas=Image.new('RGBA',(max(tile.width for tile,_ in tiles),row-2))
        for tile,y in tiles: atlas.paste(tile,(0,y))
        atlas.save(ROOT/f'{view}.png')
        scene.append('[node name="Footprint" type="StaticBody2D" parent="."]')
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in
                         [self.project(*p) for p in corners(WALL)])
        scene.append(f'[node name="Walls" type="CollisionPolygon2D" parent="Footprint"]\npolygon = PackedVector2Array({coords})')
        (ROOT/f'OldChapel{self.view}.tscn').write_text('\n\n'.join(scene)+'\n')


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        chapel=Chapel(direction)
        chapel.ground()
        chapel.nave()
        chapel.roof()
        chapel.belfry()
        chapel.save()
