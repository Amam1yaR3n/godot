"""Draw the three native-pixel elevations of a butterfly-roof island bus station."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (332, 318)
ORIGIN = (160, 203)
KIOSK = (-68,-22,-20,22)
BENCH = (4,-9,39,5)
PLATFORM = (-75,-27,139,39)
INK, DARK, STEEL = "#686457", "#506860", "#728f83"
CREAM, CORAL, BRASS = "#eee0c2", "#ce927a", "#c9a367"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class IslandBusStation:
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

    @staticmethod
    def roof_height(x):
        return 64 + round(abs(x+8)*.20)

    def platform(self):
        self.layer("Platform",PLATFORM,-2)
        self.box(PLATFORM,0,2,"#d6cbb9","#b6a994")
        for x in (-15,50):
            self.line([(x,-26,2),(x,38,2)],"#c2b7a4")
        self.line([(-73,35,2),(137,35,2)],"#e9dbb7",2)
        self.layer("Shade",PLATFORM,-1)
        canopy=corners((-74,-26,123,29))
        pts=[self.project(*p) for p in canopy]
        self.pen.polygon([(x+3,y+3) for x,y in pts],(77,74,60,26))

    def kiosk(self):
        self.layer("TicketKiosk",KIOSK)
        self.box(KIOSK,2,54,CREAM,"#e1c8a8")
        # Close the clerestory up to the sloping underside of the roof.
        q=corners(KIOSK)
        for a,b in zip(q,q[1:]+q[:1]):
            if self.project(*a)[0]>self.project(*b)[0]:
                self.face([(*a,52),(*b,52),(*b,self.roof_height(b[0])-3),
                           (*a,self.roof_height(a[0])-3)],"#d2ba9b")
        def at(u,h):
            if self.view=="Side":
                return -20,u,h
            return u,(-22 if self.view=="Back" else 22),h
        def panel(l,b,r,t,fill,edge=INK):
            self.face([at(l,b),at(r,b),at(r,t),at(l,t)],fill,edge)
        def trim(u,h,v,z,col,w=1):
            self.line([at(u,h),at(v,z)],col,w)
        if self.view=="Front":
            panel(-64,16,-23,46,CREAM)
            panel(-62,18,-25,44,"#698780",DARK)
            trim(-60,32,-53,40,"#a2b5a6",2)
            panel(-41,19,-35,25,"#dbcbaf")
            trim(-31,20,-27,20,"#bdc2af",2)
            self.box((-65,22,-22,26),14,18,BRASS,"#aa8f64")
        elif self.view=="Back":
            panel(-58,2,-34,48,CREAM)
            panel(-56,3,-36,46,STEEL,DARK)
            trim(-40,21,-37,21,CREAM,2)
            for h in (9,13,17):
                trim(-53,h,-44,h,"#61796e")
        else:
            panel(-11,18,12,47,CREAM)
            panel(-9,20,10,45,"#e4d7b9")
            panel(-8,40,9,44,STEEL,DARK)
            for h in (24,29,34):
                trim(-7,h,-4,h,"#b68468",2)
                trim(-1,h,8,h,"#829588")
        self.solids.append(("KioskWalls",q))

    def supports(self):
        for n,x in enumerate((-8,115),1):
            rect=(x-2,-13,x+2,-7)
            self.layer(f"Column{n}",rect)
            self.box(rect,2,self.roof_height(x)-2,"#9faf9e",STEEL)
            self.solids.append((f"Column{n}",corners(rect)))

    def bench(self, name, offset):
        seat = (BENCH[0]+offset, BENCH[1], BENCH[2]+offset, BENCH[3])
        self.layer(name, seat)
        for x in (8+offset,32+offset):
            self.box((x,-7,x+3,3),2,13,"#829489",STEEL)
            self.box((x,-9,x+3,-5),12,29,"#829489",STEEL)
        for y in (-6,0):
            self.box((4+offset,y,39+offset,y+5),11,14,"#c99c7a","#ae8168")
        for h in (19,25):
            self.box((4+offset,-9,39+offset,-6),h,h+5,"#d4a88b","#c29375")
        self.solids.append((name,corners(seat)))

    def canopy(self):
        self.layer("ButterflyCanopy",(-75,-28,123,31))
        for l,r in [(-75,-8),(-8,123)]:
            hl,hr=self.roof_height(l),self.roof_height(r)
            q=[(l,-28,hl),(r,-28,hr),(r,31,hr),(l,31,hl)]
            for a,b in zip(q,q[1:]+q[:1]):
                if self.project(*a)[0]>self.project(*b)[0]:
                    self.face([a,b,(b[0],b[1],b[2]-4),(a[0],a[1],a[2]-4)],CORAL,INK)
            light=(l==-75) != (self.view=="Back")
            self.face(q,"#afc3b4" if light else "#96b3a5",INK)
            self.line([(l+1,-26,hl),(r-1,-26,hr)],"#c7d4bf" if light else "#b6c9b7")
            for x in range(l+18,r-2,22):
                h=self.roof_height(x)
                self.line([(x,-26,h),(x,29,h)],"#a6bbaa" if light else "#8fa99e")

    def stop_sign(self):
        base=(106,24,114,32)
        self.layer("StopSign",base)
        self.box(base,2,5,"#c8c2b1","#aaa698")
        self.box((109,27,111,29),5,55,"#a3b4a5",STEEL)
        if self.view=="Side":
            self.box((100,26,120,30),43,65,CREAM,"#c7b79b")
        else:
            cx,cy=self.project(110,28,54)
            self.pen.rounded_rectangle((cx-10,cy-11,cx+10,cy+10),radius=3,fill=CREAM,outline=INK)
            if self.view=="Front":
                self.pen.rounded_rectangle((cx-6,cy-8,cx+6,cy+5),radius=2,fill=DARK)
                self.pen.rectangle((cx-4,cy-6,cx+4,cy-1),fill="#c1d1bb")
                for x in (cx-4,cx+4):
                    self.pen.point((x,cy+2),CREAM)
                    self.pen.line((x,cy+5,x,cy+7),fill=DARK,width=2)
            else:
                for offset in (-7,6):
                    self.pen.point((cx,cy+offset),"#ad9f87")
        self.solids.append(("SignFoot",corners(base)))

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/island_bus_station/{view}.png" id="art"]','',
               f'[node name="IslandBusStation{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{DARK:(STEEL,), "#966e60":(CORAL,)})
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
        (OUT/f"IslandBusStation{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        station=IslandBusStation(view)
        station.platform()
        station.kiosk()
        station.supports()
        station.bench("Bench", 0)
        station.bench("EastBench", 52)
        station.canopy()
        station.stop_sign()
        station.save()
