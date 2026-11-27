"""Draw the three native-pixel elevations of a seaside bicycle rental shop."""
from math import cos, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-58,-28,58,26)
RACK = (-54,46,-4,55)
INK, DARK, GLASS = "#65645a", "#49645f", "#708e89"
PALE, SEA, CREAM, CORAL = "#b7c9b8", "#8daa98", "#efe1c1", "#ce836a"
SIDING, LAP, GOLD = "#b7b2bf", "#9893a4", "#c79d67"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class BikeRental:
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
            return 58, u, height
        return u, (-28 if self.view == "Back" else 26), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def forecourt(self):
        pad = (-65,-35,65,65)
        self.layer("Paving",pad,-2)
        self.box(pad,0,1,"#d7cabb","#b6a991")
        for x in (-9,45):
            self.line([(x,27,1),(x,64,1)],"#c4b8a9")
        self.box((15,27,44,36),1,2,"#b5ac9d","#9e988e")
        self.layer("Shade",pad,-1)
        for rect, dx, dy in [(WALL,7,5),(RACK,2,2)]:
            self.pen.polygon([(x+dx,y+dy) for x,y in
                              [self.project(*p) for p in corners(rect)]], (68,64,60,48))

    def window(self,l,b,r,t):
        self.panel(l,b,r,t,CREAM,INK)
        self.panel(l+3,b+3,r-3,t-3,GLASS,DARK)
        self.trim((l+7,b+4),(l+14,min(b+13,t-4)),"#aec2b5",2)

    def door(self,l,r,glazed):
        self.panel(l,2,r,52,CREAM,INK)
        self.panel(l+3,2,r-3,49,SEA,DARK)
        if glazed:
            self.panel(l+5,15,r-5,46,GLASS,DARK)
            self.trim((l+7,30),(l+15,41),"#b2c5b9",2)
        else:
            self.panel(l+7,32,r-6,44,"#768d81",DARK)
            for h in (35,39,42):
                self.trim((l+8,h),(r-7,h),PALE)
        self.trim((r-6,20),(r-6,26),CREAM,2)

    def shop(self):
        self.layer("Shop",WALL)
        self.box(WALL,1,60,SIDING,SIDING)
        side = self.view=="Side"
        left,right=(-28,26) if side else (-58,58)
        for h in range(6,60,9):
            self.trim((left+1,h),(right-1,h),LAP)
        if self.view=="Front":
            self.window(-50,15,3,48)
            self.trim((-29,18),(-29,45),SEA,2)
            self.panel(-22,18,-16,24,CREAM)
            self.trim((-10,20),(-3,20),"#b59c7d",2)
            self.trim((-51,15),(4,15),GOLD,3)
            self.door(16,44,True)
        elif self.view=="Back":
            self.window(11,29,42,45)
            self.door(-41,-15,False)
        else:
            self.window(-20,33,6,48)
            self.panel(10,5,15,27,CORAL,INK)
            self.trim((13,26),(13,32),INK,2)
            self.trim((8,33),(18,33),"#886f51",3)
            self.trim((9,34),(17,34),GOLD)
            self.trim((7,4),(18,4),INK,3)
            self.line([self.elevation(u,z) for u,z in
                       [(10,21),(6,25),(3,24),(1,18),(1,9),(3,7),(5,8),(6,14)]],DARK,2)
            self.trim((5,13),(6,16),CREAM)
            self.panel(11,21,14,24,CREAM)
        # Near roof plane paints over the far plane at the ridge.
        ends=(33,-33) if self.view=="Back" else (-33,33)
        for y in ends:
            shade = "#ead9b4" if self.view!="Side" or y>0 else "#d4c2a2"
            self.face([(-62,0,81),(62,0,81),(62,y,60),(-62,y,60)],shade,INK)
            for x in range(-48,61,21):
                self.line([(x,0,81),(x,y,60)],"#b8a98e")
                self.line([(x-1,0,81),(x-1,y,60)],"#f3e5c7")
        if side:
            self.face([(58,-28,59),(58,26,59),(58,0,77)],SIDING,INK)
            self.trim((-10,67),(10,67),LAP)
            for y in ends:
                self.face([(62,y,60),(62,y,57),(62,0,78),(62,0,81)],CREAM,INK)
        else:
            y=ends[-1]
            self.face([(-62,y,60),(62,y,60),(62,y,56),(-62,y,56)],CREAM,INK)
        self.line([(-62,0,81),(62,0,81)],"#a19580",3)
        self.line([(-61,0,81),(61,0,81)],CREAM)
        self.solids.append(("Walls",WALL))

    def awning(self):
        rect=(-52,26,5,42)
        self.layer("HatchAwning",rect)
        for x in (-49,2):
            self.line([(x,27,34),(x,41,48)],DARK,2)
        self.face([(-52,26,55),(5,26,55),(5,42,48),(-52,42,48)],SEA,DARK)
        self.face([(-52,42,48),(5,42,48),(5,42,44),(-52,42,44)],"#719184",DARK)

    @staticmethod
    def rim(x,y,z,r):
        return [(x+r*cos(i*tau/64),y,z+r*sin(i*tau/64)) for i in range(65)]

    def sign(self):
        self.layer("WheelSign",(12,29,50,32))
        for x in (23,39):
            self.box((x-1,29,x+1,32),56,73,GOLD,"#937c5e")
        ring=self.rim(31,31,84,17)
        for i in range(0,64,8):
            self.line([(31,31,84),ring[i]],"#9e805a",2)
        self.line(ring,"#806c50",3)
        self.line(ring,GOLD)
        self.box((12,29,50,33),78,90,"#87a598",DARK)
        if self.view=="Front":
            cx,cy=self.project(31,33,84)
            glyphs=("110/101/110/101/110","111/010/010/010/111","101/110/100/110/101",
                    "111/100/110/100/111","111/100/111/001/111")
            for n,glyph in enumerate(glyphs):
                for j,row in enumerate(glyph.split("/")):
                    for i,c in enumerate(row):
                        if c=="1":
                            self.pen.point((cx-9+4*n+i,cy-2+j),CREAM)

    def display_bike(self):
        self.layer("CruiserAndStand",RACK)
        self.box((-54,46,-4,52),1,2,"#ada99a","#827f75")
        for x in (-51,-40,-29):
            hoop=[(x,48,2),(x,48,13),(x+2,48,16),(x+5,48,16),(x+7,48,13),(x+7,48,2)]
            self.line(hoop,INK,3)
            self.line(hoop,"#c6c8b7")
        # Left wheel leads. The basket, swept bars and offset hubs also read end-on.
        for x,y in [(-16,51),(-43,54)]:
            ring=self.rim(x,y,11,9)
            for i in (0,10,21,32,42,53):
                self.line([(x,y,11),ring[i]],"#a9a99a")
            self.line(ring,"#625e58",3)
            self.line(ring,CREAM)
        frame=[(-43,54,11),(-39,54,23),(-34,53,15),(-29,52,12),(-23,52,22),
               (-16,51,11),(-29,52,12)]
        self.line(frame,"#985e50",3)
        self.line(frame,CORAL)
        self.line([(-23,52,21),(-22,52,26)],INK,2)
        self.line([(-26,52,26),(-18,52,26)],"#84684f",3)
        self.line([(-39,54,22),(-40,54,28),(-38,58,30),(-35,59,30)],DARK,2)
        self.box((-49,51,-42,57),21,27,"#d6b580","#ba965f")
        self.line([(-49,57,25),(-42,57,25)],"#e4c698")
        self.solids.append(("BikeRack",RACK))

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/bike_rental/{view}.png" id="art"]','',
               f'[node name="BikeRental{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{"#985e50": (CORAL,), DARK: (SEA,GLASS), "#826b50": (GOLD,)})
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
        (OUT/f"BikeRental{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for direction in ("Front","Back","Side"):
        shop=BikeRental(direction)
        shop.forecourt()
        shop.shop()
        shop.awning()
        shop.sign()
        shop.display_bike()
        shop.save()
