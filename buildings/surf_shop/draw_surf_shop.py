"""Draw the three native-pixel elevations of a coastal surfboard shop."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette
from mounted_sign import place_sign

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-60,-29,60,28)
RACK = (16,42,55,55)
INK, DARK, SEA = "#656359", "#45645f", "#8eaca3"
WOOD, CREAM, CORAL, GLASS = "#ccab83", "#eee0bf", "#d09279", "#799990"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class SurfShop:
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
            return 60, u, height
        return u, (-29 if self.view == "Back" else 28), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def apron(self):
        rect=(-64,-32,65,65)
        self.layer("Forecourt",rect,-2)
        self.box(rect,0,1,"#d2c6ac","#b5a990")
        for x in (-1,15):
            self.line([(x,30,1),(x,64,1)],"#bfb29b")
        self.box((-30,29,-3,39),1,2,"#b69977","#927d66")
        self.layer("Shade",rect,-1)
        for shape,dx,dy in [(WALL,9,6),(RACK,4,3)]:
            pts=[self.project(*pt) for pt in corners(shape)]
            self.pen.polygon([(x+dx,y+dy) for x,y in pts],(75,71,57,44))

    def front(self):
        self.panel(-29,2,-3,50,CREAM,INK)
        self.panel(-26,2,-6,47,DARK)
        self.panel(-23,19,-9,43,GLASS)
        self.trim((-22,32),(-15,40),"#acc2b3",2)
        self.panel(-23,6,-9,15,SEA)
        self.trim((-9,18),(-9,25),CREAM,2)
        self.panel(2,13,54,49,CREAM,INK)
        self.panel(5,16,51,46,GLASS,DARK)
        # A framed wave print and folded towels remain visible behind the outdoor boards.
        self.panel(8,29,23,44,"#e0d5b4")
        self.face([self.elevation(u,z) for u,z in [(9,31),(12,33),(16,39),(21,39),
                                                    (18,37),(18,34),(22,31)]],SEA)
        for z,c in [(18,"#c78772"),(21,"#dec5a0"),(24,"#acbdac")]:
            self.panel(9,z,21,z+2,c)
        self.trim((40,30),(49,40),"#9bb6b0",2)
        cx,cy=self.project(-46,29,43)
        self.pen.arc((cx-1,cy-6,cx+5,cy+3),165,335,fill=INK,width=2)
        self.pen.polygon([(cx-5,cy+3),(cx-2,cy-1),(cx+2,cy-1),(cx+5,cy+3)],
                         fill=CREAM,outline=INK)

    def rear(self):
        self.panel(-40,2,-14,49,CREAM,INK)
        self.panel(-37,3,-17,46,"#a3a58e",INK)
        self.trim((-24,18),(-18,18),CREAM,2)
        for z in (10,38):
            self.trim((-37,z),(-37,z+4),"#ded3b8",2)
        self.panel(15,31,43,49,CREAM,INK)
        self.panel(18,34,40,46,DARK)
        for z in (36,40,44):
            self.trim((18,z),(40,z),"#b8c2ad",2)

    def longboard(self):
        profile=[(-25,35),(-21,39),(-13,42),(12,43),(20,41),(25,37),
                 (21,33),(14,31),(-12,29),(-21,31)]
        for y in (-13,14):
            self.box((60,y-2,64,y+1),23,34,WOOD,"#947e64")
        self.face([(64,u,z) for u,z in profile],CREAM,INK)
        self.line([(64,-22,34),(64,18,38),(64,22,38)],CORAL,2)
        self.line([(64,-16,33),(64,17,36)],CORAL)

    def h(self,x):
        return 68-.09*x

    def shop(self):
        self.layer("Shop",WALL)
        wall=corners(WALL)
        for a,b in zip(wall,wall[1:]+wall[:1]):
            if self.project(*a)[0]>self.project(*b)[0]:
                self.face([(*a,1),(*b,1),(*b,self.h(b[0])),(*a,self.h(a[0]))],SEA,INK)
        l,r=(-29,28) if self.view=="Side" else (-60,60)
        for z in range(9,61,7):
            self.trim((l+1,z),(r-1,z),"#789790")
        self.panel(l,1,r,5,"#c9bda4")
        for u in (l+1,r-2):
            self.trim((u,3),(u,61),CREAM,2)
        if self.view=="Front":
            self.front()
        elif self.view=="Back":
            self.rear()
        else:
            self.longboard()
        roof=corners((-64,-33,64,32))
        for a,b in zip(roof,roof[1:]+roof[:1]):
            if self.project(*a)[0]>self.project(*b)[0]:
                self.face([(*a,self.h(a[0])-3),(*b,self.h(b[0])-3),
                           (*b,self.h(b[0])+1),(*a,self.h(a[0])+1)],"#949b98",INK)
        self.face([(*pt,self.h(pt[0])+1) for pt in roof],"#afb7b4",INK)
        for x in range(-59,64,13):
            self.line([(x,-32,self.h(x)+1),(x,31,self.h(x)+1)],"#899b9a")
            self.line([(x+1,-32,self.h(x)+1),(x+1,31,self.h(x)+1)],"#c5ccc1")
        self.sign()
        self.solids.append(("Walls",WALL))

    def sign(self):
        front = SurfShop("Front")
        front.layer("Sign", WALL)
        front._paint_sign()
        mount = (-26, 32)
        place_sign(self.image, front.image, self.project(*mount), front.project(*mount))

    def _paint_sign(self):
        outline=[(-55,59),(-50,64),(-40,67),(-13,67),(-4,65),(2,61),
                 (-4,57),(-14,54),(-42,54),(-51,56)]
        for x in (-43,-10):
            self.line([(x,31,self.h(x)-2),(x,33,64)],INK,3)
        self.face([(x,33,h) for x,h in outline],"#e5bf85",INK)
        for x in (-48,-45,-6):
            self.line([(x,33,58),(x,33,63)],"#8ca993")
        glyphs={"S":["111","100","111","001","111"],"U":["101","101","101","101","111"],
                "R":["110","101","110","101","101"],"F":["111","100","110","100","100"]}
        x,y=self.project(-37,33,64)
        for i,char in enumerate("SURF"):
            for j,row in enumerate(glyphs[char]):
                for k,cell in enumerate(row):
                    if cell=="1":
                        px=x+i*7+k*2
                        self.pen.line((px,y+j,px+1,y+j),fill=DARK)

    def board(self,x,y,height,fill,pattern):
        def point(u,z,thick=0):
            return x+u,y-5*z/height+thick,z
        shape=[(-3,4),(-5,height*.38),(-5,height*.65),(-4,height*.84),(0,height),
               (3,height*.91),(5,height*.68),(5,height*.4),(3,4)]
        for a,b in zip(shape,shape[1:]+shape[:1]):
            self.face([point(*a,-2.5),point(*b,-2.5),point(*b),point(*a)],fill)
        self.face([point(*pt) for pt in shape],fill,INK)
        if self.view=="Side":
            return
        if pattern=="bands":
            for h in (19,27):
                self.face([point(-5,h),point(5,h+6),point(5,h+9),point(-5,h+3)],CREAM)
        elif pattern=="wave":
            self.line([point(2,9),point(0,18),point(-3,24),point(-2,29),
                       point(2,34),point(3,38)],CREAM,2)
        else:
            for h in (19,25):
                self.line([point(-5,h),point(0,h+6),point(5,h)],CREAM,2)

    def display(self):
        self.layer("BoardRack",RACK)
        self.box((17,44,54,51),1,7,WOOD,"#ad8a69")
        for x in (18,53):
            self.box((x-1,42,x+1,52),3,16,WOOD,"#a48866")
        self.box((17,43,54,45),10,14,WOOD,"#b29270")
        for x,y,h,c,pattern in [(22,46,47,"#dfb879","bands"),(35,50,54,CORAL,"wave"),
                                (48,54,45,"#acc4b0","chevrons")]:
            self.board(x,y,h,c,pattern)
        self.box((17,53,54,55),1,7,WOOD,"#ad8866")
        self.solids.append(("BoardRack",RACK))

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/surf_shop/{view}.png" id="art"]','',
               f'[node name="SurfShop{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{"#816d55":(WOOD,CORAL),DARK:(SEA,GLASS)})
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
        (OUT/f"SurfShop{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        shop=SurfShop(view)
        shop.apron()
        shop.shop()
        shop.display()
        shop.save()
