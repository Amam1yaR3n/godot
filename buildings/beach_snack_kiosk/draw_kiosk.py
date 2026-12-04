"""Draw the three native-pixel elevations of the beach snack kiosk."""
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette
from mounted_sign import place_sign

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-43,-25,43,24)
COUNTER = (-37,24,37,35)
CANOPY = (-42,23,42,37)
INK, DARK, INTERIOR = "#645d51", "#445f56", "#485a50"
CREAM, WOOD, PEACH = "#efe1c2", "#a87e60", "#dfb190"
SEA, PALE, ORANGE = "#86aa99", "#a9bbaa", "#dd9b61"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class SnackKiosk:
    def __init__(self, view):
        self.view = view
        self.layers = []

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
            return 43, u, height
        return u, (-25 if self.view == "Back" else 24), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def shadow(self):
        self.layer("Shade", WALL, -1)
        for rect,height in [(WALL,48), (COUNTER,21), (CANOPY,52)]:
            pts = [self.project(*v) for v in corners(rect)]
            self.pen.polygon([(x+round(height*.16), y+round(height*.12)) for x,y in pts],
                             (86,70,54,47))

    def serving_window(self):
        self.panel(-37,20,36,55,WOOD,INK)
        self.panel(-34,22,33,53,INTERIOR,DARK)
        self.panel(-32,23,31,28,"#59675a")
        # Countertop equipment is drawn in whole pixels inside the opening.
        x,y = self.project(-31,24,22)
        self.pen.rectangle((x,y-12,x+25,y),fill="#acb2a0",outline=DARK)
        self.pen.rectangle((x+2,y-10,x+23,y-4),fill="#667773")
        self.pen.line((x+3,y-10,x+8,y-10),fill=CREAM)
        for left in (x+3,x+14):
            self.pen.rounded_rectangle((left,y-7,left+8,y-4),1,fill="#d9a869")
            self.pen.line((left+1,y-6,left+6,y-6),fill="#b97551")
        self.pen.rectangle((x+19,y-2,x+21,y-1),fill="#ab6e57")
        x,y = self.project(9,24,22)
        self.pen.rectangle((x,y-18,x+13,y),fill="#91a39a",outline=DARK)
        self.pen.rectangle((x+1,y-15,x+12,y-7),fill=ORANGE)
        self.pen.line((x+1,y-15,x+12,y-15),fill="#f3cc91")
        self.pen.line((x+2,y-12,x+2,y-10),fill="#efd3a0")
        self.pen.rectangle((x+6,y-6,x+8,y-3),fill=DARK)
        self.pen.line((x+8,y-6,x+10,y-6),fill=CREAM)
        for i in range(3):
            self.pen.polygon([(x+17,y-4-i*2),(x+24,y-4-i*2),(x+23,y-i*2),
                              (x+18,y-i*2)],fill=CREAM)
            self.pen.line((x+18,y-i*2,x+23,y-i*2),fill=PEACH)

    def rear(self):
        self.panel(-29,2,-3,50,PALE,DARK)
        self.panel(-26,3,-6,47,"#769387",DARK)
        self.trim((-11,19),(-7,19),CREAM,2)
        for h in (10,39):
            self.trim((-26,h),(-26,h+4),CREAM,2)
        self.vent(10,34,31,46)

    def vent(self,left,right,bottom,top):
        self.panel(left,bottom,right,top,"#c7beab",INK)
        self.panel(left+2,bottom+2,right-2,top-2,DARK)
        for z in range(bottom+4,top-1,4):
            self.trim((left+2,z),(right-2,z),"#b5b6a3")

    def menu(self):
        self.panel(-4,10,20,48,WOOD,INK)
        self.panel(-2,12,18,46,DARK)
        x,y = self.project(*self.elevation(8,42))
        self.pen.line([(x-6,y+7),(x+5,y+2)],fill="#e4b876",width=5)
        self.pen.line([(x-5,y+7),(x+5,y+3)],fill="#bd7657",width=2)
        self.pen.line([(x-4,y+6),(x-2,y+7),(x,y+4),(x+2,y+5),(x+4,y+3)],fill="#e8bf71")
        self.pen.polygon([(x-5,y+15),(x+3,y+15),(x+2,y+23),(x-3,y+23)],fill=ORANGE,outline=CREAM)
        self.pen.line([(x,y+15),(x+2,y+11),(x+5,y+11)],fill=CREAM)
        self.vent(-21,-9,30,45)

    def shell(self):
        self.layer("Kitchen", WALL)
        self.box(WALL,1,58,CREAM,PEACH)
        left,right = (-25,24) if self.view=="Side" else (-43,43)
        self.panel(left,1,right,5,"#afa28b",INK)
        for z in range(10,56,8):
            self.trim((left+1,z),(right-1,z),"#c29378")
        for u in (left+2,right-2):
            self.trim((u,6),(u,56),"#efd3ad",2)
        if self.view=="Front":
            self.serving_window()
        elif self.view=="Back":
            self.rear()
        else:
            self.menu()
        self.box((-47,-29,47,27),56,61,CREAM,"#b5aa96")
        self.face([(*v,61) for v in corners((-44,-26,44,24))],"#d7cdb7")
        self.line([(-44,24,61),(44,24,61)],"#e9dfc9")
        self.orange_sign()

    def orange_sign(self):
        front = SnackKiosk("Front")
        front.layer("Sign", WALL)
        front._paint_sign()
        mount = (0, -5)
        place_sign(self.image, front.image, self.project(*mount), front.project(*mount))

    def _paint_sign(self):
        def arc(radius,y,base):
            return [(radius*cos(i*pi/32),y,base+radius*sin(i*pi/32)) for i in range(33)]
        for x in (-12,12):
            self.box((x-3,-8,x+2,-3),61,76,"#a9ac97","#7d887d")
        front,back = arc(23,-3,75),arc(23,-7,75)
        for i in range(32):
            self.face([back[i],back[i+1],front[i+1],front[i]],"#c98c5c")
        self.face(front,ORANGE,"#93694d")
        self.face(arc(20,-3,76),"#f3d7a2")
        for i in range(5):
            start,end=(i*pi/5)+.055,((i+1)*pi/5)-.055
            angles=[start+(end-start)*j/6 for j in range(7)]
            pts=[(r*cos(a),-3,76+r*sin(a)) for r,a in
                 [(3,start)]+[(18,t) for t in angles]+[(3,end)]]
            self.face(pts,"#e5a264" if i%2 else "#dc925a")
        for i in range(1,5):
            a = i*pi/5
            self.line([(2*cos(a),-3,76+2*sin(a)),(18*cos(a),-3,76+18*sin(a))],
                      "#f6ddb0")

    def awning(self):
        self.layer("StripedAwning", CANOPY)
        for x in (-35,35):
            self.line([(x,24,39),(x,37,58)],INK,2)
        # Paint the nearer stripe last when the fabric is seen in profile.
        strips=list(range(7))
        if self.view=="Back":
            strips.reverse()
        for i in strips:
            a=-42+i*12
            b=a+12
            cloth=SEA if i%2==0 else CREAM
            hem="#749989" if i%2==0 else "#d2c7af"
            self.face([(a,37,59),(b,37,59),(b,37,57),(b-2,37,54),
                       (a+2,37,54),(a,37,57)],hem)
            self.face([(a,23,62),(b,23,62),(b,37,59),(a,37,59)],cloth)
        self.line([(-42,37,59),(42,37,59)],"#a6b6a1")
        self.line([(-42,23,62),(42,23,62)],INK)

    def counter(self):
        self.layer("ServingShelf", COUNTER)
        for x in (-31,31):
            self.line([(x,24,13),(x,33,21)],"#82694f",3)
        self.box(COUNTER,20,24,"#dbb48a",WOOD)
        self.line([(-36,34,24),(36,34,24)],"#ecd0a4")

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/beach_snack_kiosk/{view}.png" id="art"]','',
               f'[node name="BeachSnackKiosk{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{"#916a50":(ORANGE,PEACH),DARK:(SEA,PALE)})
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
        for name,rect in [("Walls",WALL),("CounterEdge",COUNTER)]:
            pts=[self.project(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            scene.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({coords})',''])
        (OUT/f"BeachSnackKiosk{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        kiosk = SnackKiosk(view)
        kiosk.shadow()
        kiosk.shell()
        kiosk.counter()
        kiosk.awning()
        kiosk.save()
