"""Draw the three canal house exteriors from one plan in native game pixels."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette

SIZE, ORIGIN = (450, 420), (190, 220)
TIMBER, WOOD, END, INK = '#ba9a76', '#94785d', '#d1b18a', '#5e524b'
AQUA, LAP, LIGHT = '#a3c9bd', '#85ada5', '#bdd7c8'
CREAM, TRIM, EDGE = '#efdfbf', '#d1c7af', '#716c61'
GLASS, GLEAM = '#527779', '#93b1a6'
ROOF, SEAM, FLASH = '#d79781', '#b97767', '#ebae94'
HOUSE = (-78, -52, 78, 52)
LANDING = (12, 50, 111, 72)
BALCONY = (-55, -77, 55, -50)
PIERS = [(x, y) for x in (-68, -26, 68) for y in (-44, 44)]
MOORINGS = [(-34, -216), (34, -216)]


def corners(rect):
    x, y, r, b = rect
    return [(x, y), (r, y), (r, b), (x, b)]


class Exterior:
    def __init__(self, view):
        self.view = view
        self.layers = []
        self.solids = []

    def project(self, x, y, z=0):
        if self.view == 'Side':
            x, y = -y, x
        elif self.view == 'Back':
            x, y = -x, -y
        return ORIGIN[0] + round(x), ORIGIN[1] + round(.6*y - .8*z)

    def depth(self, rect):
        return max(self.project(*pt)[1] for pt in corners(rect)) - ORIGIN[1]

    def layer(self, label, depth, z=0):
        im = Image.new('RGBA', SIZE)
        self.layers.append((label, im, depth, z))
        self.d = ImageDraw.Draw(im)

    def poly(self, points, color, edge=INK):
        self.d.polygon([self.project(*q) for q in points], fill=color, outline=edge)

    def line(self, points, color, width=1):
        self.d.line([self.project(*q) for q in points], fill=color, width=width)

    def box(self, rect, lo, hi, top, side):
        pts = corners(rect)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if self.project(*a)[0] > self.project(*b)[0]:
                self.poly([(*a, lo), (*b, lo), (*b, hi), (*a, hi)], side)
        self.poly([(*a, hi) for a in pts], top)

    def planks(self, rect, lo, hi, across_y):
        x, y, r, b = rect
        self.box(rect, lo, hi, TIMBER, WOOD)
        axis = range(y+7, b, 7) if across_y else range(x+7, r, 7)
        for n, a in enumerate(axis):
            u, v = ((x+1, a, hi), (r-1, a, hi)) if across_y else ((a, y+1, hi), (a, b-1, hi))
            self.line([u, v], '#a18769')
            if n % 3 == 1:
                self.line([u, tuple((2*i+j)/3 for i, j in zip(u, v))], END)

    def dock(self):
        self.layer('PrivatePier', 0, -1)
        self.planks((-13, -197, 13, -49), 0, 5, True)
        self.planks((-44, -220, 44, -197), 0, 5, False)
        # Swim ladder returns over the dock lip and drops below deck level.
        for x in (6, 17):
            self.line([(x,-216,5),(x,-217,13),(x,-223,13),(x,-224,-4)], '#646f69', 3)
            self.line([(x,-217,12),(x,-222,12),(x,-223,-3)], '#c4c5aa')
        self.line([(6,-224,0),(17,-224,0)], '#8a9b93', 2)
        for i, (x, y) in enumerate(MOORINGS):
            rect = (x-3,y-3,x+3,y+3)
            self.layer('Mooring'+str(i+1), self.depth(rect))
            self.box(rect, 2, 17, END, WOOD)
            for z in (9, 12):
                self.box((x-4,y-4,x+4,y+4), z, z+2, '#d5b879', '#ab915f')
            self.solids.append(('Bollard'+str(i+1), rect))

    def supports(self):
        self.layer('HouseShadow', 0, -2)
        self.poly([(x+8, y+9, 0) for x,y in corners((-78,-52,78,52))], (55,63,58,48), None)
        for i, (x, y) in enumerate(PIERS):
            rect = (x-4,y-4,x+4,y+4)
            self.layer('TimberPier'+str(i+1), self.depth(rect))
            self.box(rect, 0, 76, END, WOOD)
            self.box((x-5,y-5,x+5,y+5), 0, 4, '#c0b7a0', '#a09a86')
            xx, yy = self.project(x,y,0)
            self.d.line((xx-2,yy-45,xx-2,yy-5), fill=TIMBER)
            for dx in (-1, 1):
                # Front and gable bracing share one mortise at the pile head.
                if x+18*dx in range(-78,79):
                    self.line([(x,y,52),(x+18*dx,y,74)], INK, 5)
                    self.line([(x,y,54),(x+18*dx,y,76)], TIMBER, 3)
            dy = -1 if y>0 else 1
            self.line([(x,y,52),(x,y+18*dy,74)], WOOD, 4)
            self.d.point(self.project(x,y,55), fill=INK)
            self.solids.append(('Pile'+str(i+1), rect))

    def window(self, cx, base, width, height, slider=False):
        d = self.d
        l, r = cx-width//2, cx+width//2
        t, b = base-height, base
        d.rectangle((l,t,r,b), fill=CREAM, outline=EDGE)
        d.rectangle((l+3,t+3,r-3,b-3),fill=GLASS,outline='#486867')
        for a in (l+5,cx+2):
            d.line((a,t+11,a+6,t+5),fill=GLEAM)
            d.line((a+1,t+14,a+6,t+9),fill='#779d94')
        if slider:
            d.line((cx,t+2,cx,b-2),fill=TRIM,width=2)
            d.line((cx+4,b-17,cx+4,b-12),fill=CREAM)
        else:
            d.line((l+2,t+height//2,r-2,t+height//2),fill=CREAM,width=2)
            d.line((cx,t+3,cx,t+height//2-1),fill=TRIM)
        d.rectangle((l-1,b,r+1,b+2),fill=TRIM,outline=EDGE)

    def house(self):
        self.layer('UpperFloor', self.depth(HOUSE)+2)
        self.box((-79,-53,79,53), 70, 78, END, WOOD)
        self.box(HOUSE, 78, 149, AQUA, AQUA)
        if self.view == 'Side':
            face = lambda u,z: (78,u,z)
            extent = 52
        else:
            wall_y = 52 if self.view == 'Front' else -52
            face = lambda u,z: (u,wall_y,z)
            extent = 78
        for h in range(84,150,8):
            self.line([face(-extent,h),face(extent,h)], LAP)
            self.line([face(-extent,h+1),face(extent,h+1)], LIGHT)
        for u in (-extent+2,extent-2):
            self.line([face(u,79),face(u,149)], TRIM, 4)
            self.line([face(u,79),face(u,149)], CREAM, 2)
        if self.view == 'Side':
            self.poly([(78,-52,149),(78,52,149),(78,0,174)], AQUA)
            for h in (155,163):
                reach=round((174-h)*52/25)
                self.line([face(-reach,h),face(reach,h)], LAP)
            x,y=self.project(*face(0,157))
            self.d.rectangle((x-7,y-5,x+7,y+2),fill=CREAM,outline=EDGE)
            for offset in (-3,0):
                self.d.line((x-4,y+offset,x+4,y+offset),fill='#809b8f')
        openings = {'Front':[-49,-6], 'Back':[-54,54], 'Side':[-23,23]}
        for u in openings[self.view]:
            x,y=self.project(*face(u,98))
            if self.view == 'Front':
                for left in (x-20,x+14):
                    self.d.rectangle((left,y-25,left+5,y),fill='#7c9c91',outline='#637c73')
                    for row in range(y-21,y-2,4):
                        self.d.line((left+1,row,left+4,row),fill='#aac2af')
            self.window(x,y,26,26)
        if self.view == 'Back':
            x,y=self.project(*face(0,79))
            self.window(x,y,43,44,True)
        if self.view == 'Front':
            x,y=self.project(*face(54,79))
            d=self.d
            d.rectangle((x-13,y-47,x+13,y),fill=CREAM,outline=EDGE)
            d.rectangle((x-10,y-44,x+10,y-1),fill='#c2975c',outline='#81694f')
            d.rectangle((x-6,y-40,x+6,y-25),fill=GLASS,outline='#806b55')
            d.line((x-5,y-31,x,y-36),fill=GLEAM)
            d.line((x,y-39,x,y-26),fill=TRIM)
            for a in (x-7,x+1):
                d.rectangle((a,y-19,a+5,y-6),outline='#ad7f50')
            d.rectangle((x+6,y-22,x+8,y-20),fill='#685a46')
            d.rectangle((x-21,y-36,x-17,y-27),fill='#675d51')
            d.rectangle((x-20,y-34,x-18,y-30),fill='#f2d594')
        # The hidden roof slope is painted first. Screen-left planes catch the sun.
        for side in sorted((-1,1),key=lambda s:self.project(0,s*57)[1]):
            y=side*57
            color = (ROOF if self.view!='Side' else (FLASH if side==1 else ROOF))
            self.poly([(-83,0,177),(83,0,177),(83,y,149),(-83,y,149)], color)
            for x in range(-78,83,15):
                self.line([(x,0,177),(x,y,149)],SEAM)
                # A full screen pixel of separation keeps the raised seam readable on the gable view.
                step = 2 if self.view == 'Side' else 1
                self.line([(x+step,0,177),(x+step,y,149)],FLASH)
            self.line([(-83,y,149),(83,y,149)],'#975f55',2)
        if self.view=='Side':
            self.poly([(83,-57,149),(83,0,177),(83,57,149),(83,57,145),(83,0,173),(83,-57,145)], CREAM)
        else:
            near=57 if self.view=='Front' else -57
            self.poly([(-83,near,149),(83,near,149),(83,near,145),(-83,near,145)], TRIM)
            self.line([(-82,near,147),(82,near,147)], CREAM)
        self.line([(-83,0,177),(83,0,177)],'#a66c61',2)

    def rail(self, a, b, spacing=10):
        def interp(t):
            return tuple(u+(v-u)*t for u,v in zip(a,b))
        spans=max(1,round((abs(b[0]-a[0])+abs(b[1]-a[1]))/spacing))
        for i in range(spans+1):
            x,y,z=interp(i/spans)
            thick=4 if i in (0,spans) else 2
            self.line([(x,y,z),(x,y,z+19)], EDGE, thick+1)
            self.line([(x,y,z+1),(x,y,z+19)], CREAM, thick-1)
        for dz in (4,19):
            points=[(x,y,z+dz) for x,y,z in (a,b)]
            self.line(points, EDGE, 3)
            self.line(points, CREAM if dz==19 else TRIM)

    def porch(self, rect, label, rails):
        self.layer(label, self.depth(rect)+1)
        self.planks(rect,73,78, False)
        if label == 'EntryLanding':
            x,y=self.project(22,60,78)
            d=self.d
            d.polygon([(x-5,y-8),(x+5,y-8),(x+3,y),(x-3,y)],fill='#b4775e',outline=INK)
            d.rectangle((x-5,y-9,x+5,y-7),fill=ROOF,outline=INK)
            for dx,dy in ((-7,-14),(-3,-19),(2,-17),(7,-15)):
                d.polygon([(x,y-9),(x+dx//2-1,y-15),(x+dx,y+dy),(x+dx//2+1,y-12)],fill='#708b70')
        for a,b in sorted(rails,key=lambda ab:sum(self.project(*pt)[1] for pt in ab)):
            self.rail((*a,78),(*b,78))
        if label == 'WaterfrontGallery' and self.view != 'Front':
            # A rescue ring hangs at the water-facing corner. Underlying rail shows through.
            x,y=self.project(54,-74,89)
            ring=(x-6,y-7,x+6,y+7)
            self.d.ellipse(ring,outline=INK,width=4)
            inset=(x-5,y-6,x+5,y+6)
            self.d.ellipse(inset,outline='#cf8066',width=2)
            for angle in (35,125,215,305):
                self.d.arc(inset,angle,angle+27,fill=CREAM,width=2)

    def stairs(self):
        rect=(83,72,110,150)
        self.layer('ExteriorStair', self.depth(rect)+1)
        xs=sorted((83,110),key=lambda x:self.project(x,110)[1])
        self.rail((xs[0],73,78),(xs[0],149,5),14)
        for x in (84,109):
            self.poly([(x,72,78),(x,150,6),(x,150,0),(x,72,69)],WOOD)
        steps=list(range(13))
        steps.sort(key=lambda i:self.project(96,147-6*i)[1])
        for i in steps:
            far=144-6*i
            self.box((83,far,110,far+6),6*i,6*i+6,END,WOOD)
        self.rail((xs[1],73,78),(xs[1],149,5),14)
        self.solids.append(('StairFootprint',rect))

    def save(self):
        view=self.view
        nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/canal_stilt_house/{view.lower()}.png" id="art"]','',
               f'[node name="CanalStiltHouse{view}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        rows=[]
        offset=0
        for name,im,depth,z in self.layers:
            if name!='HouseShadow':
                ink_silhouette(im, INK, {EDGE:(CREAM,TRIM), '#915e53':(ROOF,SEAM,FLASH)})
            l,t,r,b=im.getbbox()
            assert l>0 and t>0 and r<SIZE[0] and b<SIZE[1]
            tile=im.crop((l,t,r,b))
            rows.append((tile,offset))
            nodes.extend([f'[node name="{name}" type="Sprite2D" parent="."]',f'position = Vector2(0, {depth})',f'z_index = {z}',
                          'centered = false',f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {offset}, {tile.width}, {tile.height})',''])
            offset+=tile.height+2
        atlas=Image.new('RGBA',(max(tile.width for tile,_ in rows),offset-2))
        for tile,y in rows:
            atlas.paste(tile,(0,y))
        atlas.save(OUT/f'{view.lower()}.png')
        nodes.extend(['[node name="Supports" type="StaticBody2D" parent="."]',''])
        for label,rect in self.solids:
            pts=[self.project(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Supports"]',f'polygon = PackedVector2Array({coords})',''])
        (OUT/f'CanalStiltHouse{view}.tscn').write_text('\n'.join(nodes))


def build(view):
    art=Exterior(view)
    art.dock()
    art.supports()
    art.house()
    art.porch(BALCONY, 'WaterfrontGallery', [((-55,-51),(-55,-76)),((-55,-76),(55,-76)),((55,-76),(55,-51))])
    art.porch(LANDING, 'EntryLanding', [((13,52),(13,71)),((13,71),(82,71)),((110,51),(110,72))])
    art.stairs()
    art.save()


if __name__=='__main__':
    for orientation in ('Front','Back','Side'):
        build(orientation)
