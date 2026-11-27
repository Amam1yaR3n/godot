"""Draw the three native-pixel elevations of the beach restroom and changing pavilion."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (225, 210)
ORIGIN = (112, 127)
WALL = (-62, -29, 62, 24)
RETURN = (60, 24, 64, 60)
SCREEN = (32, 59, 64, 64)
INK, DARK_TEAL = "#686052", "#3e5d5a"
CREAM, SHADE, LIGHT = "#eddfc2", "#d7c7ab", "#f5ead2"
TILE, GROUT = "#71998e", "#adc1ab"
TEAL, PALE = "#537d76", "#9ab6a6"
PINK, CORAL, CLAY = "#dda48d", "#ca8d77", "#8e675b"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class Bathhouse:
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

    def paving(self):
        rect = (-67, -34, 69, 70)
        self.layer("Apron", rect, -2)
        self.box(rect, 0, 1.5, "#d6cbb4", "#b8aa95")
        for x in (-7, 22):
            self.line([(x,28,1.5),(x,69,1.5)], "#c1b69f")
        self.line([(-65,43,1.5),(59,43,1.5)], "#c1b69f")
        drain = [(18,49),(24,49),(24,55),(18,55)]
        self.face([(*pt,1.5) for pt in drain], "#92938a", "#777c73")
        for x in (20,22):
            self.line([(x,50,1.5),(x,54,1.5)], "#c1bdae")
        self.layer("Shade", rect, -1)
        for shape, dx, dy in [(WALL,9,6),(SCREEN,5,3),(RETURN,5,3)]:
            pts = [self.project(*point) for point in corners(shape)]
            self.pen.polygon([(x+dx,y+dy) for x,y in pts], (80,75,61,47))

    def elevation(self, u, height):
        if self.view == "Side":
            return 62, u, height
        return u, (-29 if self.view == "Back" else 24), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def door(self, center, kind):
        frame = "#899a86" if kind == "service" else PALE
        fill = "#83958a" if kind == "service" else TEAL
        self.panel(center-14,2,center+14,48,frame,INK)
        self.panel(center-11,2,center+11,45,fill,DARK_TEAL)
        self.trim((center-10,43),(center+10,43),"#78988a")
        self.trim((center-10,3),(center+10,3),"#73877a")
        self.trim((center-9,18),(center-5,18),LIGHT,2)
        self.trim((center-9,15),(center-9,18),"#b5b9a5")
        cx, cy = self.project(*self.elevation(center,34))
        if kind == "wc":
            # Explicit native glyphs keep the letters distinct at gameplay zoom.
            rows = ["10001001110","10001010001","10001010000",
                    "10101010000","10101010000","10101010001","01010001110"]
            for y,row in enumerate(rows):
                for x,cell in enumerate(row):
                    if cell == "1":
                        self.pen.point((cx-5+x,cy+y),fill=LIGHT)
        elif kind == "changing":
            self.pen.line([(cx-1,cy),(cx,cy-2),(cx+2,cy-2),(cx+2,cy),(cx,cy+2),
                           (cx,cy+3),(cx+7,cy+7),(cx-7,cy+7),(cx,cy+3)],fill=LIGHT)

    def louver(self, left, right):
        self.panel(left,36,right,50,PALE,INK)
        self.panel(left+2,38,right-2,48,DARK_TEAL)
        for z in (40,44,48):
            self.trim((left+2,z),(right-2,z),"#a6bca8")

    def shell(self):
        self.layer("Bathhouse", WALL)
        self.box(WALL,1,55,CREAM,CREAM)
        left,right = (-29,24) if self.view == "Side" else (-62,62)
        self.panel(left,2,right,12,TILE)
        self.trim((left,12),(right,12),LIGHT)
        self.trim((left,7),(right,7),GROUT)
        for u in range(left+3,right,6):
            self.trim((u,2),(u,11),GROUT)
        self.trim((left+1,2),(left+1,54),SHADE)
        self.trim((right-1,2),(right-1,54),SHADE)
        if self.view == "Front":
            self.door(-34,"wc")
            self.door(32,"changing")
        elif self.view == "Back":
            self.louver(-55,-21)
            self.louver(27,54)
            self.door(9,"service")
            self.trim((0,56),(-9,48),DARK_TEAL,4)
            self.trim((-9,48),(-9,3),DARK_TEAL,4)
            self.trim((-9,48),(-9,3),PALE,2)
            for h in (14,40):
                self.trim((-12,h),(-7,h),"#72887e",2)
        else:
            self.panel(-22,36,15,51,PALE,INK)
            self.panel(-19,39,12,48,"#648782",DARK_TEAL)
            for u in (-15,1):
                self.trim((u,41),(u+5,47),"#a8bdb1",2)
            self.trim((-3,39),(-3,48),DARK_TEAL)
        self.roof()

    @staticmethod
    def roof_height(x):
        return 57 + 11*abs(x)/68

    def roof(self):
        # Close the wedge between the constant-height lintel and raised wing tips.
        h = self.roof_height
        for a,b in [(-62,0),(0,62)]:
            for y in (-29,24):
                self.face([(a,y,55),(b,y,55),(b,y,h(b)),(a,y,h(a))],SHADE)
        for x in (-62,62):
            self.face([(x,-29,55),(x,24,55),(x,24,h(x)),(x,-29,h(x))],SHADE)
        planes = [(-68,0),(0,68)]
        if self.view == "Back":
            planes.reverse()
        for a,b in planes:
            quad = corners((a,-34,b,34))
            side = "#648980"
            for pt,end in zip(quad,quad[1:]+quad[:1]):
                if self.project(*pt)[0] > self.project(*end)[0]:
                    self.face([(*pt,h(pt[0])-4),(*end,h(end[0])-4),
                               (*end,h(end[0])),(*pt,h(pt[0]))],side,DARK_TEAL)
            fill = "#a6bead" if a<0 else "#8eaea0"
            self.face([(*pt,h(pt[0])) for pt in quad],fill,DARK_TEAL)
            for x in range(a+9,b-2,12):
                self.line([(x,-33,h(x)),(x,33,h(x))],"#829e90")
                self.line([(x+1,-33,h(x+1)),(x+1,33,h(x+1))],
                          "#c2d1ba" if a<0 else "#adc4b0")
        self.line([(0,-33,h(0)),(0,33,h(0))],"#74968a")

    def breeze_wall(self, name, rect, along_x):
        self.layer(name,rect)
        self.box(rect,1.5,32,PINK,CORAL)
        l,t,r,b = rect
        # Cut openings into this independent layer so players and masonry show through.
        if along_x and self.view != "Side":
            at = lambda u,h:(u,t if self.view=="Back" else b,h)
            centers = [36,44,52,60]
        elif not along_x and self.view == "Side":
            at = lambda u,h:(r,u,h)
            centers = [29,37,45,53]
        else:
            centers = []
        for u in centers:
            for z in (10,21):
                cx,cy = self.project(*at(u,z))
                pts = [(cx-2,cy-2),(cx,cy-1),(cx+2,cy-2),
                       (cx+1,cy),(cx+2,cy+2),(cx,cy+1),(cx-2,cy+2),(cx-1,cy)]
                self.pen.polygon(pts,fill=(0,0,0,0))
                self.pen.line((cx-2,cy-3,cx,cy-2),fill=CLAY)
                self.pen.line((cx,cy+2,cx+2,cy+3),fill="#efb99b")
        self.box(rect,30,33,"#ecb59a","#dba088")

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/beach_bathhouse/{view}.png" id="art"]','',
               f'[node name="BeachBathhouse{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{CLAY:(PINK,CORAL,"#ecb59a","#dba088"),
                                          DARK_TEAL:(TEAL,PALE,TILE)})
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
        for name,rect in [("Walls",WALL),("ScreenReturn",RETURN),("PrivacyScreen",SCREEN)]:
            pts=[self.project(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            scene.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({coords})',''])
        (OUT/f"BeachBathhouse{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        bathhouse = Bathhouse(view)
        bathhouse.paving()
        bathhouse.shell()
        bathhouse.breeze_wall("EastReturn",RETURN,False)
        bathhouse.breeze_wall("PrivacyScreen",SCREEN,True)
        bathhouse.save()
