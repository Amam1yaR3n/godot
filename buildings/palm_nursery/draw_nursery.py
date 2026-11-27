"""Draw the three native-pixel elevations of a tropical plant nursery."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (240, 270)
ORIGIN = (120, 202)
SHOP = (-69,-25,-21,25)
POSTS = [(-12,-23),(68,-23),(-12,23),(68,23)]
INK, DARK, LEAF = "#675e52", "#456953", "#779569"
CREAM, PEACH, CLAY = "#ebdbbc", "#dcae98", "#c08569"
WOOD, SAGE = "#a78969", "#a5b289"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class PalmNursery:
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

    def grounds(self):
        slab=(-74,-29,74,34)
        self.layer("Yard",slab,-2)
        self.box(slab,0,1,"#c4bb9e","#a99c81")
        for y in range(-27,32,10):
            self.face([(*p,2) for p in corners((13,y,44,y+8))],"#ded2b5","#b7ac93")
        self.layer("Shade",slab,-1)
        for rect in (SHOP,(-8,-14,9,16),(47,-14,64,16)):
            pts=[self.project(*p) for p in corners(rect)]
            self.pen.polygon([(x+3,y+3) for x,y in pts],(76,73,52,44))

    def shop(self):
        self.layer("Shop",SHOP)
        self.box(SHOP,1,56,PEACH,PEACH)
        def at(u,h):
            if self.view=="Side":
                return -21,u,h
            return u,(25 if self.view=="Front" else -25),h
        def panel(l,b,r,t,col,edge=INK):
            self.face([at(l,b),at(r,b),at(r,t),at(l,t)],col,edge)
        def trim(a,h,b,z,col,w=1):
            self.line([at(a,h),at(b,z)],col,w)
        l,r=(-25,25) if self.view=="Side" else (-69,-21)
        for h in (8,17,26,35,44,53):
            trim(l+1,h,r-1,h,"#c79c84")
        if self.view=="Front":
            panel(-65,15,-25,43,CREAM)
            panel(-63,17,-27,40,"#687d6c",DARK)
            self.box((-66,25,-24,30),13,17,"#d2b48a",WOOD)
            panel(-64,41,-25,53,CREAM)
            cx,cy=self.project(*at(-44,46))
            self.pen.polygon([(cx,cy+2),(cx-6,cy-2),(cx-5,cy-4),(cx-1,cy-3)],fill=DARK)
            self.pen.polygon([(cx,cy+2),(cx+1,cy-3),(cx+6,cy-4),(cx+4,cy)],fill=LEAF)
            for u in (-57,-35):
                cx,cy=self.project(u,28,17)
                self.pen.polygon([(cx-4,cy-5),(cx+4,cy-5),(cx+3,cy),(cx-3,cy)],fill=CLAY,outline=INK)
                self.pen.ellipse((cx-5,cy-10,cx+5,cy-5),fill=DARK)
                for dx,dy in [(-3,-9),(0,-12),(3,-9)]:
                    self.pen.rectangle((cx+dx-1,cy+dy-1,cx+dx+1,cy+dy+1),fill="#d98e7a")
                    self.pen.point((cx+dx,cy+dy),fill="#edc98d")
        elif self.view=="Back":
            panel(-57,1,-33,48,CREAM)
            panel(-55,2,-35,46,"#789a8c",DARK)
            panel(-53,27,-37,43,"#5f7f77",DARK)
            trim(-52,30,-46,37,"#a3b9a7",2)
            trim(-52,19,-49,19,CREAM,2)
        else:
            panel(-12,28,10,43,CREAM)
            panel(-10,30,8,41,"#91a797",DARK)
        roof=[(-73,-28,68),(-18,-28,68),(-18,29,57),(-73,29,57)]
        for a,b in zip(roof,roof[1:]+roof[:1]):
            if self.project(*a)[0]>self.project(*b)[0]:
                self.face([a,b,(b[0],b[1],54),(a[0],a[1],54)],"#c69c80",INK)
        self.face(roof,"#d7bf99",INK)
        for x in range(-67,-18,12):
            self.line([(x,-27,68),(x,28,57)],"#b49978",2)
            self.line([(x-1,-27,68),(x-1,28,57)],"#e5cfaa")
        self.solids.append(("ShopWalls",corners(SHOP)))

    def canopy(self):
        for n,(x,y) in enumerate(POSTS,1):
            rect=(x-2,y-2,x+2,y+2)
            self.layer(f"Post{n}",rect)
            self.box(rect,1,66,"#bfaa89",WOOD)
            self.line([(x,y,53),(x+(8 if x<0 else -8),y,64)],INK,3)
            self.solids.append((f"Post{n}",corners(rect)))
        self.layer("ShadeLaths",(-17,-27,74,27))
        for y in (-25,22):
            self.box((-17,y,74,y+3),62,66,"#c0a17d",WOOD)
        # Sort slats by ground depth so their exposed edges survive the quarter turn.
        xs=sorted(range(-16,72,10),key=lambda x:self.project(x,0)[1])
        for x in xs:
            self.box((x,-27,x+3,27),66,68,SAGE,"#889778")

    def foliage(self,x,y,palm,mirror):
        cx,cy=self.project(x,y,14)
        def poly(points,col,edge=None):
            self.pen.polygon([(cx+mirror*u,cy+v) for u,v in points],fill=col,outline=edge)
        def line(points,col,w=1):
            self.pen.line([(cx+mirror*u,cy+v) for u,v in points],fill=col,width=w)
        poly([(-5,-7),(5,-7),(4,0),(-3,0)],CLAY,"#8f6552")
        poly([(-6,-9),(6,-9),(6,-6),(-6,-6)],"#d39a78","#956b57")
        if palm:
            line([(0,-9),(1,-17),(-1,-25)],"#917650",3)
            for dx,dy in [(-15,-1),(-12,7),(-5,10),(9,7),(15,2),(9,-5)]:
                tip=(-1+dx,-25+dy)
                poly([(-1,-25),(dx//2,-30+dy//2),tip,(dx//2,-24+dy//2)],LEAF,DARK)
            line([(-1,-25),(-3,-30)],"#a6af74",2)
        else:
            line([(0,-9),(1,-18)],DARK,2)
            poly([(1,-16),(-3,-24),(-8,-25),(-12,-22),(-14,-16),(-8,-20),
                  (-12,-14),(-11,-10),(-5,-14),(-5,-11),(-1,-13)],"#79996d",DARK)
            poly([(0,-17),(3,-24),(8,-25),(13,-21),(15,-17),(10,-19),
                  (15,-14),(15,-10),(10,-13),(12,-8),(6,-10),(2,-14)],"#a9b77b",DARK)
            line([(2,-17),(6,-17),(11,-12)],"#788d60")
            line([(-2,-18),(-8,-15)],"#aabc83")

    def beds(self):
        for n,x in enumerate((-8,48),1):
            rect=(x,-15,x+19,20)
            self.layer(f"PlantBench{n}",rect)
            for y in (-13,11):
                self.box((x+2,y,x+15,y+3),1,11,"#bea783","#977c61")
            self.box(rect,10,14,"#d4b48a",WOOD)
            pots=[(x+5,-9,True),(x+15,2,False),(x+4,15,n==2)]
            for px,py,palm in sorted(pots,key=lambda pot:self.project(*pot[:2])[1]):
                self.foliage(px,py,palm,1 if (py<0)==(self.view=="Front") else -1)
            self.solids.append((f"PlantBench{n}",corners(rect)))

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/palm_nursery/{view}.png" id="art"]','',
               f'[node name="PalmNursery{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{DARK:(LEAF,SAGE), "#945f50":(CLAY,)})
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
        for name,outline in self.solids:
            pts=[self.project(*pt) for pt in outline]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            scene.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({coords})',''])
        (OUT/f"PalmNursery{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        nursery=PalmNursery(view)
        nursery.grounds()
        nursery.shop()
        nursery.beds()
        nursery.canopy()
        nursery.save()
