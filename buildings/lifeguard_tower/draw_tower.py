"""Draw the raised watch station in native map pixels and export its Godot scenes."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

ORIGIN = (113, 185)
CANVAS = (230, 278)
INK = "#60594f"
TIMBER, CUT, GRAIN = "#aa9277", "#dfc5a0", "#8b7562"
CREAM, BONE = "#efe2c3", "#b7aa91"
MINT, SIDING, TRIM = "#86aea0", "#6d9589", "#d0ba96"
GLASS, SASH, GLINT = "#517775", "#425f5d", "#84a39a"
ROOF, SUN, CORAL, ROOF_INK = "#cf8a72", "#e2a58a", "#bb7862", "#865f55"


def corners(rect):
    l, t, r, b = rect
    return [(l, t), (r, t), (r, b), (l, b)]


class Tower:
    def __init__(self, view):
        self.view = view
        self.layers = []
        self.colliders = []

    def p(self, x, y, z=0):
        # The lookout deck clears a standing adult, with a full-height cabin above.
        z *= 1.24
        if self.view == "Side":
            x, y = y, -x
        elif self.view == "Back":
            x, y = -x, -y
        return ORIGIN[0] + round(x), ORIGIN[1] + round(.6 * y - .8 * z)

    def depth(self, rect):
        return max(self.p(*point)[1] for point in corners(rect)) - ORIGIN[1]

    def layer(self, name, rect, level=0):
        image = Image.new("RGBA", CANVAS)
        self.layers.append((name, image, self.depth(rect), level))
        self.d = ImageDraw.Draw(image)

    def polygon(self, points, fill, outline=None):
        self.d.polygon([self.p(*p) for p in points], fill, outline)

    def line(self, points, fill, width=1):
        self.d.line([self.p(*p) for p in points], fill, width)

    def box(self, rect, base, cap, top, face):
        points = corners(rect)
        for a, b in zip(points, points[1:] + points[:1]):
            if self.p(*a)[0] > self.p(*b)[0]:
                self.polygon([(*a, base), (*b, base), (*b, cap), (*a, cap)], face, INK)
        self.polygon([(*p, cap) for p in points], top, INK)

    def beam(self, a, b, color, width):
        self.line([a, b], INK, width)
        self.line([a, b], color, width - 2)

    def shade(self):
        self.layer("Shade", (-44, -97, 49, 44), -1)
        def cast(x, y, z):
            u,v = self.p(x,y)
            return u + round(z*1.24*.23), v + round(z*1.24*.13)

        shade = (85,74,57,47)
        for x in (-31,31):
            for y in (-24,24):
                self.d.line([cast(x,y,0),cast(x,y,43)], shade, 5)
        for i in range(9):
            y = -96 + i*7
            tread = corners((-12,y,12,y+7))
            self.d.polygon([cast(*pt,5+i*5) for pt in tread],shade)
        for rect,z in [((-42,-35,42,38),44),((-41,-30,41,25),94)]:
            self.d.polygon([cast(*pt,z) for pt in corners(rect)],shade)

    def footing(self, x, y):
        name = ("West" if x < 0 else "East") + ("Rear" if y < 0 else "Front") + "Pile"
        rect = (x-3, y-3, x+3, y+3)
        self.layer(name, rect)
        self.box(rect, 0, 43, CUT, TIMBER)
        # Short knee braces support the beam while keeping the sand below open.
        self.beam((x,y,29), (x - (11 if x>0 else -11),y,42), TIMBER, 4)
        self.beam((x,y,30), (x,y - (10 if y>0 else -10),42), TIMBER, 4)
        u,v = self.p(x,y,24)
        self.d.line((u-1,v,u-1,v+7), fill=GRAIN)
        self.colliders.append((name, rect))

    def stair_rail(self, x):
        for i in (0, 4, 8):
            y = -95 + i*7
            h = 4 + i*5
            self.beam((x,y,h), (x,y,h+17), CREAM, 3)
        self.beam((x,-96,21), (x,-33,66), CREAM, 4)

    def stairs(self):
        rect = (-14,-97,14,-32)
        self.layer("BeachStair", rect)
        far, near = sorted((-13,13), key=lambda x: self.p(x,0)[1])
        self.stair_rail(far)
        for x in (-11,11):
            self.beam((x,-96,1), (x,-33,42), GRAIN, 5)
        steps = sorted(range(9), key=lambda i: self.p(0,-96+i*7)[1])
        for i in steps:
            y, h = -96+7*i, 5+5*i
            self.box((-12,y,12,y+7), h-3,h,CUT,TIMBER)
        self.stair_rail(near)
        self.colliders.append(("BeachStair",rect))

    def rail(self, a, b):
        x,y = a
        r,s = b
        for t in (0,.5,1):
            xx,yy = x+(r-x)*t,y+(s-y)*t
            self.beam((xx,yy,46), (xx,yy,67), CREAM, 4)
        self.beam((x,y,53), (r,s,53), BONE, 3)
        self.beam((x,y,66), (r,s,66), CREAM, 4)

    def buoy(self):
        # Paint an annulus over the front rail while preserving its open centre.
        x,y = self.p(0,37,58)
        if self.view == "Front":
            ring = (x-10,y-10,x+10,y+10)
            self.d.arc(ring, 0, 360, INK, 6)
            for start in range(0,360,45):
                c = "#d0876b" if (start//45)%2==0 else CREAM
                self.d.arc((x-9,y-9,x+9,y+9),start-22,start+23,c,4)
            self.d.line((x-1,y-11,x+1,y-11),fill=GRAIN)
        elif self.view == "Side":
            self.d.rounded_rectangle((x,y-9,x+3,y+9),radius=1,fill=CORAL,outline=INK)
            self.d.line((x+2,y-3,x+2,y+3),fill=CREAM)

    def cabin(self):
        self.box((-34,-23,34,15),46,91,MINT,MINT)
        if self.view == "Side":
            pt = lambda u,z: (-34,u,z)
            extent = (-23,15)
        elif self.view == "Back":
            pt = lambda u,z: (u,-23,z)
            extent = (-34,34)
        else:
            pt = lambda u,z: (u,15,z)
            extent = (-34,34)
        def panel(l,b,r,h,color,edge=None):
            self.polygon([pt(l,b),pt(r,b),pt(r,h),pt(l,h)],color,edge)
        l,r = extent
        for z in (50,56,62,69,76,83):
            self.line([pt(l+2,z),pt(r-2,z)],SIDING)
        for a,b in [(l,l+3),(r-3,r)]:
            panel(a,46,b,91,TRIM)
        if self.view == "Back":
            panel(-11,46,11,86,CREAM,INK)
            panel(-8,47,8,83,SIDING,SASH)
            panel(-6,66,6,79,GLASS,SASH)
            self.line([pt(5,58), pt(5,62)],CREAM,2)
            windows=[(-29,-15),(15,29)]
        else:
            windows=[(l+5,r-5)]
            if self.view=="Front":
                panel(l+6,59,r-6,62,CREAM)
        for a,b in windows:
            panel(a-1,66,b+1,85,SASH)
            panel(a,68,b,83,GLASS)
            self.polygon([pt(a+1,71),pt(a+4,71),pt(a+12,81),pt(a+9,81)],GLINT)
            if b-a>32:
                self.line([pt(b-12,68),pt(b-12,83)],SASH)
            self.line([pt(a,66),pt(b,66)],TRIM)

    def roof(self):
        self.box((-42,-31,42,25),90,94,SUN,CORAL)
        base = [(*xy,94) for xy in corners((-42,-31,42,25))]
        left,right=(-16,-3,107),(16,-3,107)
        faces=[[base[0],base[1],right,left],[base[1],base[2],right],
               [base[2],base[3],left,right],[base[3],base[0],left]]
        # Draw the roof from far eave to near eave. Screen-left planes catch light.
        for face in sorted(faces, key=lambda q: sum(self.p(*pt[:2])[1] for pt in q[:2])):
            x=sum(self.p(*pt)[0] for pt in face[:2])/2-ORIGIN[0]
            color=SUN if x < -4 else CORAL if x > 4 else ROOF
            self.polygon(face,color,ROOF_INK)
            a,b=face[:2]
            for t in (.28,.72):
                ridge1,ridge2=face[-1],face[2]
                start=tuple(a[i]*(1-t)+b[i]*t for i in range(3))
                end=tuple(ridge1[i]*(1-t)+ridge2[i]*t for i in range(3))
                self.line([start,end],"#c58771")
        self.line([left,right],"#e9b091",2)
        self.beam((23,-8,102),(23,-8,130),TIMBER,3)
        self.polygon([(23,-8,129),(32,2,126),(41,14,126),(35,7,121),
                      (41,14,116),(32,2,117),(23,-8,120)],"#d88a6c",ROOF_INK)

    def watch_deck(self):
        deck = (-42,-35,42,38)
        self.layer("ObservationDeck",deck)
        self.box(deck,41,46,CUT,TIMBER)
        for y in range(-31,37,7):
            self.line([(-40,y,46),(40,y,46)],"#c5aa88")
        rails=[((-40,36),(40,36)),((-40,-33),(-14,-33)),((14,-33),(40,-33)),
               ((-40,-33),(-40,36)),((40,-33),(40,36))]
        # Near rails cover the cabin; far and edge-on rails pass behind it.
        rails.sort(key=lambda pair: sum(self.p(*pt)[1]-ORIGIN[1] for pt in pair))
        for a,b in rails:
            if min(self.p(*pt)[1]-ORIGIN[1] for pt in (a,b)) <= 0:
                self.rail(a,b)
        self.cabin()
        self.roof()
        for a,b in rails:
            if min(self.p(*pt)[1]-ORIGIN[1] for pt in (a,b)) > 0:
                self.rail(a,b)
        self.buoy()

    def save(self):
        view=self.view.lower()
        lines=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/lifeguard_tower/{view}.png" id="art"]','',
               f'[node name="LifeguardTower{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        height=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{ROOF_INK:(SUN,ROOF,CORAL),SASH:(MINT,SIDING)})
            l,t,r,b=image.getbbox()
            assert 0<l<r<CANVAS[0] and 0<t<b<CANVAS[1]
            tile=image.crop((l,t,r,b))
            tiles.append((tile,height))
            lines.extend([f'[node name="{name}" type="Sprite2D" parent="."]',
                          f'position = Vector2(0, {depth})',f'z_index = {level}','centered = false',
                          f'offset = Vector2({l-ORIGIN[0]}, {t-ORIGIN[1]-depth})','texture = ExtResource("art")',
                          'region_enabled = true',f'region_rect = Rect2(0, {height}, {r-l}, {b-t})',''])
            height+=tile.height+2
        atlas=Image.new("RGBA",(max(tile.width for tile,_ in tiles),height-2))
        for tile,row in tiles:
            atlas.paste(tile,(0,row))
        atlas.save(OUT/f"{view}.png")
        lines.extend(['[node name="Footprint" type="StaticBody2D" parent="."]',''])
        for name,rect in self.colliders:
            pts=[self.p(*pt) for pt in corners(rect)]
            coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in pts)
            lines.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({coords})',''])
        (OUT/f"LifeguardTower{self.view}.tscn").write_text('\n'.join(lines))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        tower=Tower(view)
        tower.shade()
        for x in (-31,31):
            for y in (-24,24):
                tower.footing(x,y)
        tower.stairs()
        tower.watch_deck()
        tower.save()
