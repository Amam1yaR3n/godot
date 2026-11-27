"""Draw the three native-pixel elevations of an elevated island water tank and pump house."""
from math import cos, sin, sqrt, tau
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (300, 389)
ORIGIN = (149, 305)
HOUSE = (18,-24,76,21)
FEET = [(-81,-34),(-9,-34),(-9,34),(-81,34)]
INK, DARK, STEEL = "#676358", "#506d67", "#7d9c90"
CREAM, CORAL, TILE = "#eadcbb", "#c98a73", "#a6bcb0"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class IslandWaterTower:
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

    def site(self):
        slab=(-103,-42,80,43)
        self.layer("Foundation",slab,-2)
        self.box(slab,0,1,"#d3cbb9","#b8af9d")
        for x in (8,15):
            self.line([(x,-30,1),(x,32,1)],"#bcb4a2")
        self.layer("Shade",slab,-1)
        for rect in [HOUSE]+[(x-4,y-4,x+4,y+4) for x,y in FEET]:
            pts=[self.project(*pt) for pt in corners(rect)]
            self.pen.polygon([(x+4,y+3) for x,y in pts],(74,68,55,46))

    def pump_house(self):
        self.layer("PumpHouse",HOUSE)
        self.box(HOUSE,1,49,"#dfcdb1","#e6ccaa")
        if self.view=="Side":
            def at(u,z): return (76,u,z)
        else:
            def at(u,z): return (u,-24 if self.view=="Back" else 21,z)
        def panel(l,b,r,t,col,edge=INK):
            self.face([at(l,b),at(r,b),at(r,t),at(l,t)],col,edge)
        def stroke(u,z,v,h,col,w=1):
            self.line([at(u,z),at(v,h)],col,w)
        l,r=(-24,21) if self.view=="Side" else (18,76)
        stroke(l,4,r,4,"#b5a58d",2)
        if self.view=="Front":
            panel(26,1,49,49,CREAM)
            panel(28,2,47,47,STEEL,DARK)
            stroke(43,19,43,24,CREAM,2)
            for h in (8,11,14):
                stroke(32,h,42,h,DARK)
            panel(55,21,70,37,CREAM)
            for h in (25,30,34):
                stroke(57,h,68,h,"#918c77",2)
        elif self.view=="Back":
            pipe=[at(63,1),at(63,19),at(60,22),at(32,22)]
            self.line(pipe,INK,5)
            self.line(pipe,STEEL,3)
            for u in (46,55):
                stroke(u,19,u,25,"#878576",2)
            cx,cy=self.project(*at(32,22))
            self.pen.ellipse((cx-5,cy-5,cx+5,cy+5),outline="#805f51",width=3)
            self.pen.ellipse((cx-4,cy-4,cx+4,cy+4),outline=CORAL)
            self.pen.line((cx-3,cy-3,cx+3,cy+3),fill="#9b6e59")
            self.pen.line((cx+3,cy-3,cx-3,cy+3),fill="#9b6e59")
        else:
            panel(-16,15,12,37,CREAM)
            panel(-14,17,10,35,"#7c847a")
            for h in (20,25,30):
                stroke(-12,h,8,h,"#c6c4af",2)
        # Single pitch, draining toward the street.
        l,t,r,b=15,-27,79,24
        outline=[(l,t,58),(r,t,58),(r,b,50),(l,b,50)]
        for a,e in zip(outline,outline[1:]+outline[:1]):
            if self.project(*a)[0] > self.project(*e)[0]:
                self.face([a,e,(e[0],e[1],48),(a[0],a[1],48)],"#a98870",INK)
        self.face(outline,CORAL,INK)
        for x in range(l+7,r,12):
            self.line([(x,t+1,58),(x,b-1,50)],"#a97563",2)
            self.line([(x-1,t+1,58),(x-1,b-1,50)],"#dbab8d")
        self.solids.append(("PumpHouseWalls",corners(HOUSE)))

    def frame(self):
        for i,(x,y) in enumerate(FEET):
            base=(x-5,y-5,x+5,y+5)
            self.layer(f"Pier{i+1}",base)
            self.box(base,1,6,"#cec7b5","#b0ad9b")
            self.box((x-3,y-3,x+3,y+3),6,180,TILE,STEEL)
            self.box((x-3,y-3,x+3,y+3),89,93,TILE,STEEL)
            self.solids.append((f"Footing{i+1}",corners(base)))
        for i,a in enumerate(FEET):
            b=FEET[(i+1)%4]
            rect=(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
            self.layer(f"CrossBrace{i+1}",rect)
            for low,high in [(a,b),(b,a)]:
                for foot,head in [(27,91),(91,177)]:
                    pts=[(*low,foot),(*high,head)]
                    self.line(pts,DARK,4)
                    self.line(pts,"#99aea0",2)

    def ladder(self):
        # The access ladder ends above the pedestrian passage.
        y=-54
        for x in (-49,-41):
            pts=[(x,y,47),(x,y,235),(x,-51,238),(x,-48,238)]
            self.line(pts,DARK,3)
            self.line(pts,"#b1c0af")
        for h in range(49,235,7):
            self.line([(-49,y,h),(-41,y,h)],DARK,2)

    def tank(self):
        self.layer("Tank",(-98,-54,8,54))
        if self.view=="Front":
            self.ladder()
        # Axially symmetric steel plates. Build each ring in camera coordinates
        # so the light stays on the same side as the assembly turns.
        cx,cy=self.project(-45,0,0)
        def rim(r,h,angle):
            return (cx+round(r*cos(angle)),cy+round(.6*r*sin(angle)-.8*h))
        n=64
        order=sorted(range(n),key=lambda i:sin(tau*(i+.5)/n))
        def shell(r1,h1,r2,h2,palette,front_only=False):
            for i in order:
                a,b=tau*i/n,tau*(i+1)/n
                if front_only and i>=n//2:
                    continue
                normal=cos((a+b)/2)
                ink=palette[0 if normal<-.63 else 2 if normal>.69 else 1]
                self.pen.polygon([rim(r1,h1,a),rim(r1,h1,b),rim(r2,h2,b),rim(r2,h2,a)],fill=ink)
        def seam(r,h,ink):
            self.pen.line([rim(r,h,tau*i/n) for i in range(n//2+1)],fill=ink)
        shell(9,146,53,178,("#94a99c","#819f93","#739082"))
        shell(53,178,53,235,("#b6c9b9",TILE,"#8eaa9f"))
        shell(53,193,53,217,("#f0e4c8",CREAM,"#d3c8ac"),front_only=True)
        seam(53,178,DARK)
        if self.view=="Front":
            wave=[(-7,0),(-4,3),(-2,7),(1,9),(5,9),(7,6),(4,7),(2,6),(2,3),(5,1),(8,1),(7,-1),(-7,-1)]
            for mid in (-25,0,25):
                pts=[]
                for dx,dz in wave:
                    x=mid+dx
                    pts.append((cx+x,cy+round(.6*sqrt(53**2-x*x)-.8*(199+dz))))
                self.pen.polygon(pts,fill="#638d82")
        shell(53,235,5,253,("#a9c2b3","#91afa2","#7f9e92"))
        seam(53,235,"#6d8d82")
        shell(5,252,5,257,("#e3d6b7","#cbbca3","#b1a895"))
        self.pen.ellipse((cx-6,cy-208,cx+6,cy-203),fill=CREAM,outline=INK)
        if self.view!="Front":
            self.ladder()

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/island_water_tower/{view}.png" id="art"]','',
               f'[node name="IslandWaterTower{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{DARK:(STEEL,TILE), "#966e60":(CORAL,)})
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
        (OUT/f"IslandWaterTower{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for direction in ("Front","Back","Side"):
        tower=IslandWaterTower(direction)
        tower.site()
        tower.frame()
        tower.pump_house()
        tower.tank()
        tower.save()
