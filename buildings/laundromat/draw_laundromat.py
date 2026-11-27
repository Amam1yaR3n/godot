"""Draw the three native-pixel elevations of a coastal coin laundry."""
from math import cos, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-68,-32,68,28)
CANOPY = (-67,28,67,43)
INK, DARK, GLASS = "#65645a", "#49645f", "#708e89"
PALE, SEA, CREAM, CORAL = "#b0c3b4", "#8ea99c", "#ecdfc3", "#cc8d77"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class Laundromat:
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
            return 68, u, height
        return u, (-32 if self.view == "Back" else 28), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def apron(self):
        rect=(-74,-37,74,62)
        self.layer("Forecourt",rect,-2)
        self.box(rect,0,1,"#d7cbb4","#b4a68f")
        for x in (-13,26):
            self.line([(x,29,1),(x,61,1)],"#c3b8a0")
        self.box((-57,29,-29,39),1,2,"#b8ab92","#a59881")
        self.layer("Shade",rect,-1)
        for shape,dx,dy in [(WALL,8,6),(CANOPY,7,5)]:
            pts=[self.project(*pt) for pt in corners(shape)]
            self.pen.polygon([(x+dx,y+dy) for x,y in pts],(83,78,65,42))

    def storefront(self):
        self.panel(-57,2,-29,51,PALE,INK)
        self.panel(-54,3,-32,48,GLASS,DARK)
        self.panel(-52,5,-34,14,SEA)
        self.trim((-52,33),(-45,43),"#a4bbae",2)
        self.trim((-35,17),(-35,27),CREAM,2)
        self.panel(-23,10,61,50,PALE,INK)
        self.panel(-20,13,58,47,GLASS,DARK)
        for center in (-7,17,41):
            self.washer(center)
        self.trim((-22,10),(60,10),CREAM,2)

    def washer(self,c):
        self.panel(c-10,14,c+10,42,CREAM,INK)
        self.panel(c-9,37,c+9,41,"#d5cbb4")
        self.trim((c-9,36),(c+9,36),"#b4b3a2")
        for u in (c+3,c+7):
            self.trim((u,39),(u+1,39),DARK,2)
        u,v=self.project(*self.elevation(c,25))
        self.pen.ellipse((u-7,v-7,u+7,v+7),fill=SEA,outline=DARK)
        self.pen.ellipse((u-5,v-5,u+5,v+5),fill=GLASS,outline="#597570")
        self.pen.arc((u-5,v-5,u+5,v+5),15,115,fill="#b1c5b6",width=2)
        self.pen.line((u-3,v-1,u,v-4),fill=CREAM,width=2)

    def service_wall(self):
        self.panel(-48,2,-17,50,"#dfd0b4",INK)
        self.panel(-45,2,-20,47,"#819c93",DARK)
        self.trim((-27,19),(-21,19),CREAM,2)
        for h in (11,39):
            self.trim((-45,h),(-45,h+4),"#ccc6af",2)
        self.panel(17,34,48,48,PALE,INK)
        self.panel(20,37,45,45,GLASS,DARK)
        self.trim((24,38),(30,44),"#b0c4b5",2)
        self.trim((16,33),(49,33),"#c9b99c",2)

    def vents(self):
        self.line([(68,-25,59),(68,-25,43),(68,-22,40),(68,23,40)],INK,3)
        self.line([(68,-25,59),(68,-25,43),(68,-22,40),(68,23,40)],"#b9beb2")
        for y in (-13,10):
            self.face([(68,y-6,39),(68,y+6,39),(74,y+7,32),(74,y-7,32)],
                      "#c9cbbf",INK)
            self.face([(74,y-7,32),(74,y+7,32),(74,y+7,27),(74,y-7,27)],DARK,INK)
            self.line([(74,y-6,29),(74,y+6,29)],"#a3aca3")

    def shop(self):
        self.layer("Washroom",WALL)
        self.box(WALL,1,62,CREAM,CREAM)
        left,right=(-32,28) if self.view=="Side" else (-68,68)
        self.panel(left,2,right,13,SEA)
        self.trim((left,13),(right,13),PALE)
        self.trim((left,7),(right,7),PALE)
        for u in range(left+3,right,7):
            self.trim((u,2),(u,12),PALE)
        if self.view=="Front":
            self.storefront()
        elif self.view=="Back":
            self.service_wall()
        else:
            self.vents()
        self.box((-70,-34,70,32),61,65,"#e2dcc9","#a6aca2")
        self.face([(*pt,65) for pt in corners((-67,-31,67,29))],"#bfc0b4","#aaa99b")
        self.box((-37,-21,-9,-3),65,67,"#c3c4b8","#959c93")
        self.box((-34,-19,-12,-5),67,75,"#dcdbcd","#a6afa5")
        if self.view=="Side":
            at=lambda u,z:(-12,u,z)
            a,b=-17,-7
        else:
            at=lambda u,z:(u,-19 if self.view=="Back" else -5,z)
            a,b=-32,-14
        for h in (69,72):
            self.line([at(a,h),at(b,h)],"#6c7e76")
        self.solids.append(("Walls",WALL))

    def canopy(self):
        self.layer("CoralCanopy",CANOPY)
        self.box(CANOPY,52,57,"#e5ac92",CORAL)
        self.line([(-65,42,56),(65,42,56)],"#efbea2")

    def drum_sign(self):
        self.layer("DrumSign",(-60,30,-26,36))
        for x in (-51,-35):
            self.box((x-1,31,x+1,35),57,71,CREAM,"#928f7d")
        def ring(y):
            return [(-43+17*cos(i*tau/48),y,78+17*sin(i*tau/48)) for i in range(48)]
        front,back=ring(36),ring(32)
        for i in range(48):
            j=(i+1)%48
            self.face([front[i],front[j],back[j],back[i]],"#ad7968")
        if self.view=="Side":
            return
        self.face(back if self.view=="Back" else front,CORAL,INK)
        if self.view=="Back":
            for x in (-51,-35):
                self.line([(x,32,62),(x,32,72)],"#baab91",3)
            return
        cx,cy=self.project(-43,36,78)
        letters=("1000100110011101001","1000101001010001001","1010101111011001111",
                 "1010101001000101001","0101001001011001001")
        for j,row in enumerate(letters):
            for i,c in enumerate(row):
                if c=="1":
                    self.pen.point((cx-9+i,cy-2+j),fill="#fff1ce")
        self.pen.ellipse((cx+2,cy-9,cx+5,cy-6),outline=CREAM)
        self.pen.ellipse((cx+7,cy-7,cx+9,cy-5),outline=CREAM)
        self.pen.line([(cx-9,cy+6),(cx-5,cy+5),(cx-1,cy+7),(cx+3,cy+5),(cx+8,cy+6)],fill=CREAM)

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/laundromat/{view}.png" id="art"]','',
               f'[node name="Laundromat{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{"#936a59":(CORAL,"#e5ac92"),DARK:(SEA,GLASS)})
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
        (OUT/f"Laundromat{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        laundry=Laundromat(view)
        laundry.apron()
        laundry.shop()
        laundry.canopy()
        laundry.drum_sign()
        laundry.save()
