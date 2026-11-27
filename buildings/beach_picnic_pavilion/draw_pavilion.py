"""Draw the three native-pixel elevations of an open-sided palm-thatched beach pavilion."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (225, 210)
ORIGIN = (112, 127)
EAVES = (-54,-34,54,36)
TABLE = (-40,-18,0,18)
INK, WOOD, LIGHT_WOOD = "#695c4c", "#ae9171", "#c8ab86"
GREEN, PALE, CORAL = "#809e8b", "#a4b6a0", "#d49780"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class Pavilion:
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
            return 43, u, height
        return u, (-25 if self.view == "Back" else 24), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def beam(self, start, end, width, color):
        self.line([start,end],INK,width)
        self.line([start,end],color,width-2)

    def shadows(self):
        self.layer("Shade", EAVES, -1)
        def cast(x,y,z):
            u,v=self.project(x,y)
            return u+round(.16*z),v+round(.12*z)
        # Continuous silhouette of the overhead thatch with a shorter shade under the table.
        self.pen.polygon([cast(*pt,62) for pt in corners(EAVES)], (74,64,50,45))
        self.pen.polygon([cast(*pt,17) for pt in corners(TABLE)], (74,64,50,62))
        for x in (-42,42):
            for y in (-22,22):
                self.pen.line([cast(x,y,0),cast(x,y,62)],fill=(74,64,50,54),width=5)

    def post(self,x,y):
        name=("West" if x<0 else "East")+("North" if y<0 else "South")
        rect=(x-3,y-3,x+3,y+3)
        self.layer(name,rect)
        self.box(rect,0,62,LIGHT_WOOD,WOOD)
        self.beam((x,y,44),(x-(13 if x>0 else -13),y,59),5,WOOD)
        self.beam((x,y,44),(x,y-(12 if y>0 else -12),59),5,WOOD)
        u,v=self.project(x,y,4)
        self.pen.line((u-1,v-16,u-1,v-7),fill="#c1a183")
        self.pen.line((u,v-4,u,v-1),fill="#957d63")
        self.solids.append((name,rect))

    def screen(self):
        rect=(-40,-24,2,-20)
        self.layer("Windbreak",rect)
        self.box((-2,-24,2,-20),0,35,LIGHT_WOOD,WOOD)
        for z in (7,15,23,31):
            self.box(rect,z-4,z,PALE,GREEN)
        self.solids.append(("Windbreak",rect))

    def picnic_table(self):
        self.layer("PicnicTable",TABLE)
        # End trestles flare toward the sand. The gaps between feet stay transparent.
        feet=sorted((-33,-6),key=lambda x:self.project(x,0)[1])
        for x in feet:
            for sign in (-1,1):
                self.beam((x,sign*13,1),(x,sign*4,21),5,WOOD)
            self.box((x-2,-17,x+2,17),9,12,LIGHT_WOOD,WOOD)
        self.box((-33,-2,-6,2),6,9,LIGHT_WOOD,WOOD)
        surfaces=[(-40,-18,0,-12,14),(-40,-8,0,8,23),(-40,12,0,18,14)]
        surfaces.sort(key=lambda s:max(self.project(*pt)[1] for pt in corners(s[:4])))
        for l,t,r,b,h in surfaces:
            self.box((l,t,r,b),h-3,h,CORAL,"#ae7664")
            if h==23:
                for y in (-3,3):
                    self.line([(l+1,y,h),(r-1,y,h)],"#b5826d")
            self.line([(l+2,b-1,h),(l+10,b-1,h)],"#e1b293")
            self.line([(r-10,t+1,h),(r-6,t+1,h)],"#e1b293")
        self.solids.append(("PicnicTable",TABLE))

    def thatch(self):
        self.layer("PalmThatch",EAVES)
        for rect in [(-48,-25,48,-20),(-48,20,48,25),(-45,-28,-40,27),(40,-28,45,27)]:
            self.box(rect,54,61,LIGHT_WOOD,WOOD)
        edges=corners(EAVES)
        left,right=(-23,0,101),(23,0,101)
        ridge=[(left,right),(right,right),(right,left),(left,left)]
        faces=list(zip(edges,edges[1:]+edges[:1],ridge))
        faces.sort(key=lambda face:sum(self.project(*p)[1] for p in face[:2]))
        for a,b,(r,s) in faces:
            def surface(u,t):
                # Interpolate from a point on the ridge out to the corresponding eave.
                return tuple((r[i]*(1-u)+s[i]*u)*(1-t)+
                             ((a[i]*(1-u)+b[i]*u) if i<2 else 62)*t for i in range(3))
            screen_x=(self.project(*a)[0]+self.project(*b)[0])/2-ORIGIN[0]
            dark,base,light=("#9e825e","#c5a575","#dac08b") if screen_x<=0 else (
                             "#967956","#b69969","#c9ad7a")
            self.face([surface(0,0),surface(1,0),surface(1,1),surface(0,1)],base)
            count=12 if a[1]==b[1] else 8
            # Lay wide overlapping fans in courses, with a few uneven leaf tips at each hem.
            for course,(start,end) in enumerate(((.51,1),(.16,.64),(0,.27))):
                for j in range(count):
                    u,v=j/count,(j+1)/count
                    shift=((j+2*course)%3-1)*.023
                    mid=(u+v)/2
                    outline=[surface(u,start),surface(v,start),surface(v,end-.045),
                             surface(mid+.013,end+.035+shift),surface(mid-.013,end-.02),
                             surface(u,end+shift)]
                    leaf=(base,light,base)[(j+course)%3]
                    self.face(outline,leaf)
                    self.line(outline[2:],dark)
                    if (j+course)%3==0:
                        self.line([surface(mid,start+.07),surface(mid-.01,end-.09)],light)
        self.beam((-24,0,102),(24,0,102),5,"#c7a877")
        for x in (-18,-6,7,18):
            self.line([(x-2,-2,102),(x,0,105),(x+3,2,101)],"#967955",3)
            self.line([(x-2,-2,103),(x,0,105),(x+3,2,102)],"#dfc18d")

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/beach_picnic_pavilion/{view}.png" id="art"]','',
               f'[node name="BeachPicnicPavilion{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{"#847150":("#dac08b","#c5a575"),"#516b60":(GREEN,PALE)})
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
        (OUT/f"BeachPicnicPavilion{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for view in ("Front","Back","Side"):
        pavilion=Pavilion(view)
        pavilion.shadows()
        for x in (-42,42):
            for y in (-22,22):
                pavilion.post(x,y)
        pavilion.screen()
        pavilion.picnic_table()
        pavilion.thatch()
        pavilion.save()
