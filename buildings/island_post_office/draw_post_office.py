"""Draw the three native-pixel elevations of a island post office."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-69,-31,69,27)
MAILBOX = (-57,44,-38,58)
INK, DARK, GLASS = "#65645a", "#49645f", "#708e89"
CREAM, STUCCO, PINK = "#f0dfc0", "#e5c8ab", "#dba98e"
TILE, GROUT, BRASS = "#64817b", "#94a99b", "#d9b677"
BLUE, BLUE_EDGE = "#667f91", "#415568"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class IslandPostOffice:
    def __init__(self, view):
        self.view = view
        self.layers = []
        self.solids = []

    def project(self, x, y, z=0):
        if self.view == "Back":
            x, y = -x, -y
        elif self.view == "Side":
            x, y = -y, x
        return ORIGIN[0] + round(x), ORIGIN[1] + round(.6*y - .8*z)

    def layer(self, name, rect, z_index=0):
        depth = max(self.project(*pt)[1] for pt in corners(rect)) - ORIGIN[1]
        self.image = Image.new("RGBA", SIZE)
        self.layers.append((name, self.image, depth, z_index))
        self.pen = ImageDraw.Draw(self.image)

    def face(self, points, color, edge=None):
        self.pen.polygon([self.project(*point) for point in points], color, edge)

    def line(self, points, color, width=1):
        self.pen.line([self.project(*point) for point in points], color, width)

    def box(self, rect, low, high, top, side):
        points = corners(rect)
        for a, b in zip(points, points[1:] + points[:1]):
            if self.project(*a)[0] > self.project(*b)[0]:
                self.face([(*a,low),(*b,low),(*b,high),(*a,high)], side, INK)
        self.face([(*p, high) for p in points], top, INK)

    def elevation(self, u, height):
        if self.view == "Side":
            return 69, u, height
        return u, (-31 if self.view == "Back" else 27), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def forecourt(self):
        pad = (-74,-36,74,63)
        self.layer("Walk",pad,-2)
        self.box(pad,0,1,"#d7cbb7","#b7a995")
        for x in (-29,28):
            self.line([(x,28,1),(x,62,1)],"#c4b8a6")
        self.box((-23,27,23,44),1,3,"#e8d9c0","#b3a58e")
        self.box((-21,27,21,36),3,5,CREAM,"#c0af97")
        self.layer("Shade",pad,-1)
        for rect,dx,dy in [(WALL,7,5),(MAILBOX,4,3)]:
            points = [self.project(*pt) for pt in corners(rect)]
            self.pen.polygon([(x+dx,y+dy) for x,y in points], (77,70,57,44))

    def windows(self,left,right):
        self.panel(left,18,right,48,CREAM,INK)
        self.panel(left+2,20,right-2,46,GLASS,DARK)
        self.trim((left+5,30),(left+13,41),"#b4c4b6",2)
        self.trim((left+2,26),(right-2,26),DARK)
        self.trim((left-1,17),(right+1,17),"#b69d80",3)
        self.trim((left-1,18),(right+1,18),CREAM)

    def front(self):
        for left,right in [(-59,-27),(27,59)]:
            self.windows(left,right)
        self.panel(-20,4,20,53,CREAM,INK)
        self.panel(-16,5,16,50,"#83a299",DARK)
        for a in (-14,2):
            self.panel(a,14,a+12,46,GLASS,DARK)
            self.trim((a+2,31),(a+8,40),"#b7c7ba",2)
        self.trim((0,5),(0,50),DARK)
        for x in (-3,3):
            self.trim((x,21),(x,26),CREAM,2)
        self.panel(-25,49,25,62,CREAM,INK)
        # Lettering at native size keeps the small fascia legible.
        letters = ("110/101/110/100/100","010/101/101/101/010",
                   "111/100/111/001/111","111/010/010/010/010")
        cx,cy = self.project(0,27,55)
        for n,glyph in enumerate(letters):
            for row,line in enumerate(glyph.split("/")):
                for col,bit in enumerate(line):
                    if bit=="1":
                        self.pen.point((cx-7+n*4+col,cy-2+row),INK)

    def rear(self):
        self.panel(-51,1,-8,49,CREAM,INK)
        self.panel(-48,2,-11,46,"#87968b",DARK)
        self.trim((-30,2),(-30,46),DARK)
        for x in (-32,-27):
            self.trim((x,17),(x,24),CREAM,2)
        for x in (-48,-11):
            for h in (11,35):
                self.trim((x,h),(x,h+4),INK,2)
        self.panel(17,22,47,46,CREAM,INK)
        self.panel(20,25,44,43,GLASS,DARK)
        for u in range(21,44):
            for h in range(26,43):
                if (u+h)%10==0 or (u-h)%10==0:
                    self.pen.point(self.project(*self.elevation(u,h)), "#99afa1")

    def side(self):
        for u in (-22,2):
            self.panel(u,26,u+18,48,CREAM,INK)
            self.panel(u+2,28,u+16,46,DARK)
            for h in (31,36,41):
                self.trim((u+3,h),(u+15,h),"#a3b5a7",2)

    def crown(self):
        # Build one continuous stepped face with a cream coping on each run.
        spans = [(-71,-34,67),(-34,-23,77),(-23,23,86),(23,34,77),(34,71,67)]
        profile = [(-71,61),(71,61)]
        for l,r,h in reversed(spans):
            profile.extend([(r,h),(l,h)])
        for y in (24,30) if self.view!="Back" else (30,24):
            self.face([(x,y,z) for x,z in profile], PINK,INK)
        for l,r,h in spans:
            self.face([(l,24,h),(r,24,h),(r,30,h),(l,30,h)],CREAM,INK)
        if self.view=="Side":
            for r,low,high in [(71,61,67),(34,67,77),(23,77,86)]:
                self.face([(r,24,low),(r,30,low),(r,30,high),(r,24,high)],PINK,INK)
        if self.view=="Front":
            def relief(points,fill):
                self.face([(u,30,h) for u,h in points],fill,"#8c7356")
            for sign in (-1,1):
                relief([(sign*u,h) for u,h in [(7,78),(22,78),(19,74),(11,74),(17,73),(14,70),(7,70)]],BRASS)
            relief([(-9,69),(9,69),(9,80),(-9,80)],"#e5c48a")
            self.line([(-9,30,80),(0,30,73),(9,30,80)],"#8c7356")

    def vent(self):
        self.box((34,-23,50,-10),63,72,"#c6c5b7","#a2a69b")
        self.box((32,-25,52,-8),72,75,"#ded8c5","#b7b9ab")
        for h in (66,69):
            if self.view=="Side":
                self.line([(50,-21,h),(50,-12,h)],INK)
            else:
                y = -23 if self.view=="Back" else -10
                self.line([(36,y,h),(48,y,h)],INK)

    def building(self):
        self.layer("PostOffice",WALL)
        self.box(WALL,1,61,STUCCO,STUCCO)
        l,r = (-31,27) if self.view=="Side" else (-69,69)
        self.panel(l,1,r,12,TILE,INK)
        for u in range(l+5,r,8):
            self.trim((u,2),(u,12),GROUT)
        self.trim((l,7),(r,7),GROUT)
        self.trim((l,13),(r,13),CREAM)
        self.box((-71,-33,71,29),56,63,CREAM,CREAM)
        self.face([(*p,63) for p in corners((-68,-30,68,26))],"#c3c2b3","#999b8e")
        if self.view=="Front":
            self.front()
            self.vent()
            self.crown()
        else:
            self.crown()
            self.vent()
            if self.view=="Back":
                self.rear()
            else:
                self.side()
        self.solids.append(("Walls",WALL))

    def collection_box(self):
        self.layer("CollectionBox",MAILBOX)
        for x in (-55,-42):
            for y in (45,54):
                self.box((x,y,x+3,y+3),1,9,BLUE,BLUE_EDGE)
        self.box(MAILBOX,7,28,BLUE,BLUE)
        # Curved barrel hood runs across the width of the box.
        hood=[(44,27),(44,30),(46,34),(49,36),(53,36),(56,34),(58,31),(58,27)]
        pairs=list(zip(hood,hood[1:]))
        if self.view=="Back":
            pairs.reverse()
        for (y,z),(ny,nz) in pairs:
            color = "#8399a6" if z>=34 and nz>=34 else BLUE
            self.face([(-57,y,z),(-38,y,z),(-38,ny,nz),(-57,ny,nz)],color)
        if self.view=="Side":
            self.face([(-38,y,z) for y,z in hood],BLUE,BLUE_EDGE)
        if self.view=="Front":
            self.line([(-55,58,29),(-41,58,29)],BLUE_EDGE,2)
            self.face([(-52,58,15),(-43,58,15),(-43,58,21),(-52,58,21)],CREAM)
            self.line([(-52,58,21),(-48,58,17),(-43,58,21)],"#9d9380")
        self.solids.append(("Mailbox",MAILBOX))

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/island_post_office/{view}.png" id="art"]','',
               f'[node name="IslandPostOffice{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{BLUE_EDGE: (BLUE,), DARK: (TILE,GLASS)})
            l,t,r,b=image.getbbox()
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1], name
            tile=image.crop((l,t,r,b))
            tiles.append((tile,row))
            scene.extend([f'[node name="{name}" type="Sprite2D" parent="."]',
                          f'position = Vector2(0, {depth})',f'z_index = {level}','centered = false',
                          f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {row}, {r-l}, {b-t})',''])
            row+=tile.height+2
        atlas=Image.new("RGBA",(max(tile.width for tile,_ in tiles),row-2))
        for tile,y in tiles:
            atlas.paste(tile,(0,y))
        atlas.save(OUT/f"{view}.png")
        scene.extend(['[node name="Footprint" type="StaticBody2D" parent="."]',''])
        for name,rect in self.solids:
            pts=[self.project(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            scene.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({coords})',''])
        (OUT/f"IslandPostOffice{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for direction in ("Front","Back","Side"):
        office = IslandPostOffice(direction)
        office.forecourt()
        office.building()
        office.collection_box()
        office.save()
