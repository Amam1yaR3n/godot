"""Draw the three native-pixel elevations of a coastal barbershop."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette
import port_cut

SIZE = (225, 230)
ORIGIN = (112, 161)
WALL = (-56,-32,56,26)
CREAM, SAGE, GLASS = "#eddfbf", "#bcc4aa", "#617c77"
INK, DARK, BRASS = "#615e53", "#455f5c", "#c5a26c"
CLAY, CLAY_INK, FRAME_COUNT = "#c48b73", "#936c5c", 12


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class CoastalBarbershop:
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
            return 56, u, height
        return u, (-32 if self.view == "Back" else 26), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def lot(self):
        rect = (-61,-36,61,49)
        self.layer("Paving",rect,-2)
        self.box(rect,0,1,"#d8ceba","#bdb19d")
        self.box((17,26,42,35),1,2,"#d6c3a8","#b2a38f")
        self.layer("Shade",rect,-1)
        pts=[self.project(*pt) for pt in corners(WALL)]
        self.pen.polygon([(x+6,y+4) for x,y in pts],(73,69,55,42))

    def storefront(self):
        self.panel(-50,8,3,45,CREAM,INK)
        self.panel(-48,11,1,42,GLASS,DARK)
        self.trim((-51,9),(4,9),CREAM,2)
        self.panel(-50,43,3,55,CREAM,INK)
        cx,cy=self.project(*self.elevation(-23,48))
        port_cut.enamel(self.pen,cx,cy)
        # Mirror, pomade jar and shaving brush on the ledge behind the chair.
        self.panel(-15,25,-5,39,BRASS,INK)
        self.panel(-14,26,-6,38,"#8fa59a",DARK)
        self.trim((-12,31),(-8,36),"#c2cbbb")
        self.panel(-47,13,-37,16,"#b39c7d",INK)
        self.panel(-46,16,-43,20,"#ba8e77",INK)
        self.panel(-40,16,-38,20,BRASS)
        self.trim((-40,21),(-38,21),CREAM,2)
        self.trim((-46,30),(-39,40),"#a0b2a3",2)
        # Chair in profile behind the glass, from footplate to padded headrest.
        def patch(points,color,edge=None):
            self.face([self.elevation(u,z) for u,z in points],color,edge)
        self.trim((-26,12),(-26,20),CREAM,3)
        patch([(-34,12),(-31,15),(-21,15),(-17,12)],"#c4bdab",INK)
        self.line([self.elevation(u,z) for u,z in [(-18,21),(-14,15),(-8,17)]],"#d3cbb6",2)
        patch([(-34,36),(-29,37),(-25,23),(-30,22)],"#bb816c","#835f53")
        patch([(-35,40),(-28,40),(-27,36),(-34,36)],"#c69179","#835f53")
        self.panel(-30,20,-16,25,"#bd826d","#795f53")
        self.trim((-30,19),(-16,19),"#c6c3af")
        self.trim((-27,29),(-17,29),CREAM,2)
        self.trim((-18,26),(-18,29),CREAM)
        self.panel(17,1,43,51,CREAM,INK)
        self.panel(19,2,41,48,"#5c6658",DARK)
        self.panel(20,4,40,46,"#515b51")
        self.panel(21,9,39,12,"#9d876b")
        self.trim((17,1),(43,1),CREAM)

    def service_wall(self):
        for x in (3,25):
            self.panel(x,32,x+18,48,CREAM,INK)
            self.panel(x+2,34,x+16,46,"#91a79b",DARK)
            self.trim((x+3,44),(x+15,44),"#a9b7a5")
        self.panel(-41,1,-16,49,CREAM,INK)
        self.panel(-39,2,-18,47,"#7d9487",DARK)
        for h in (8,12,16):
            self.trim((-34,h),(-23,h),"#60776c")
        self.trim((-24,23),(-21,23),CREAM,2)

    def shutter(self):
        self.panel(-20,23,11,47,CREAM,INK)
        self.panel(-18,25,9,45,GLASS,DARK)
        for u in (-16,7):
            self.line([(56,u,28),(64,u,31)],DARK,2)
        self.face([(56,-21,48),(56,12,48),(64,12,29),(64,-21,29)],CREAM,INK)
        for n in (0.20,0.43,0.66,0.89):
            x=56+8*n
            h=48-19*n
            self.line([(x,-18,h),(x,9,h)],"#978e78",2)

    def roof(self):
        self.box((-60,-36,60,30),56,60,CREAM,CREAM)
        eaves=[(-61,-37,60),(61,-37,60),(61,31,60),(-61,31,60)]
        ridges=[(-31,-3,82),(31,-3,82),(31,-3,82),(-31,-3,82)]
        def mix(a,b,t):
            return tuple(p+(q-p)*t for p,q in zip(a,b))
        def depth(i):
            a,b=eaves[i],eaves[(i+1)%4]
            return self.project(*mix(a,b,.5)[:2])[1]
        for i in sorted(range(4),key=depth):
            j=(i+1)%4
            a,b,ra,rb=eaves[i],eaves[j],ridges[i],ridges[j]
            color=[CLAY,"#b77e68",CLAY,"#ce977d"][i]
            # Screen-left roof planes receive the same light after turning.
            if i in (1,3) and self.view=="Back":
                color="#ce977d" if i==1 else "#b77e68"
            if self.view=="Side":
                color=("#b67e68",CLAY,"#ce977e",CLAY)[i]
            self.face([a,b,rb,ra],color,CLAY_INK)
            for row,t in enumerate((.25,.5,.75)):
                start,end=mix(a,ra,t),mix(b,rb,t)
                self.line([start,end],"#ae7966")
                count=max(2,round((abs(end[0]-start[0])+abs(end[1]-start[1]))/15))
                for k in range(count):
                    f=(k+(.3 if row%2 else .7))/count
                    lo=mix(mix(a,ra,t-.22),mix(b,rb,t-.22),f)
                    self.line([lo,mix(start,end,f)],"#be876f")
        self.line([ridges[0],ridges[1]],CLAY_INK,3)
        self.line([ridges[0],ridges[1]],"#dfaa90")

    def shop(self):
        self.layer("Shop",WALL)
        self.box(WALL,1,60,SAGE,SAGE)
        l,r=(-32,26) if self.view=="Side" else (-56,56)
        self.trim((l,4),(r,4),"#97a38e",2)
        if self.view=="Front":
            self.storefront()
        elif self.view=="Back":
            self.service_wall()
        else:
            self.shutter()
        self.roof()
        self.solids.append(("Walls",corners(WALL)))

    def pole(self):
        if self.view=="Back":
            return
        self.layer("PoleBrackets",(6,26,14,40))
        for z in (20,43):
            self.box((8,26,12,36),z,z+3,BRASS,"#957c5a")
        cx,top=self.project(10,36,46)
        self.stripe_top=(cx,top)
        self.pen.rounded_rectangle((cx-5,top-1,cx+5,top+23),radius=2,fill=DARK)
        self.pen.ellipse((cx-5,top-11,cx+5,top-1),fill=CREAM,outline=INK)
        self.pen.line((cx-2,top-9,cx+1,top-9),fill="#fff0d0")
        for y in (top-2,top+22):
            self.pen.rounded_rectangle((cx-6,y,cx+6,y+3),radius=1,fill=BRASS,outline=INK)

    def stripes(self,phase):
        image=Image.new("RGBA",SIZE)
        pen=ImageDraw.Draw(image)
        cx,top=self.stripe_top
        colors=("#bd7a69",CREAM,"#728c9e",CREAM)
        shadow=("#a26a5b","#cdbfa7","#607787","#cdbfa7")
        for y in range(2,22):
            for x in range(-4,5):
                band=((y+x+phase)%FRAME_COUNT)//3
                pen.point((cx+x,top+y), (shadow if x>=3 else colors)[band])
        return image

    def save(self):
        view=self.view.lower()
        resources=[f'[ext_resource type="Texture2D" path="res://buildings/coastal_barbershop/{view}.png" id="art"]','']
        nodes=[f'[node name="CoastalBarbershop{self.view}" type="Node2D"]','texture_filter = 1',
               'y_sort_enabled = true','z_index = 2','']
        if self.view == "Front":
            resources.extend(['[ext_resource type="PackedScene" path="res://buildings/coastal_barbershop/entrance/PortCutDoor.tscn" id="entrance"]',''])
            nodes.extend(['[node name="PortCutEntrance" parent="." instance=ExtResource("entrance")]','position = Vector2(30, 17)',''])
        rows=[]
        cursor=0

        def pack(im,bounds):
            nonlocal cursor
            l,t,r,b=bounds
            assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
            tile=im.crop(bounds)
            rows.append((tile,cursor))
            region=f'Rect2(0, {cursor}, {r-l}, {b-t})'
            cursor+=tile.height+2
            return region

        for name,im,depth,z in self.layers:
            if name!='Shade':
                ink_silhouette(im,INK,{DARK:(GLASS,),CLAY_INK:(CLAY,)})
            bounds=im.getbbox()
            region=pack(im,bounds)
            nodes.extend([f'[node name="{name}" type="Sprite2D" parent="."]',
                          f'position = Vector2(0, {depth})',f'z_index = {z}','centered = false',
                          f'offset = Vector2({bounds[0]-ORIGIN[0]}, {bounds[1]-ORIGIN[1]-depth})',
                          'texture = ExtResource("art")','region_enabled = true',f'region_rect = {region}',''])
            if name=='PoleBrackets':
                frames=[]
                for i in range(FRAME_COUNT):
                    frame=self.stripes(i)
                    box=frame.getbbox()
                    if i==0: stripe_bounds=box
                    assert box==stripe_bounds
                    resources.extend([f'[sub_resource type="AtlasTexture" id="StripeFrame{i}"]',
                                      'atlas = ExtResource("art")',f'region = {pack(frame,box)}',''])
                    frames.append('{"duration": 1.0, "texture": SubResource("StripeFrame%d")}'%i)
                resources.extend(['[sub_resource type="SpriteFrames" id="PoleCycle"]',
                                  'animations = [{"frames": ['+', '.join(frames)+'], "loop": true, "name": &"turn", "speed": 7.0}]',''])
                nodes.extend(['[node name="Stripes" type="AnimatedSprite2D" parent="PoleBrackets"]',
                              f'position = Vector2({box[0]-ORIGIN[0]}, {box[1]-ORIGIN[1]-depth})',
                              'centered = false','sprite_frames = SubResource("PoleCycle")',
                              'animation = &"turn"','autoplay = "turn"',''])
        atlas=Image.new('RGBA',(max(tile.width for tile,_ in rows),cursor-2))
        for tile,offset in rows: atlas.paste(tile,(0,offset))
        atlas.save(OUT/f'{view}.png')
        nodes.extend(['[node name="Footprint" type="StaticBody2D" parent="."]',''])
        for name,outline in self.solids:
            coords=[self.project(*pt) for pt in outline]
            vertices=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in coords)
            nodes.extend([f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]',
                          f'polygon = PackedVector2Array({vertices})',''])
        (OUT/f'CoastalBarbershop{self.view}.tscn').write_text('\n'.join(['[gd_scene format=3]','']+resources+nodes))


if __name__ == "__main__":
    port_cut.draw_leaf()
    for direction in ("Front","Back","Side"):
        shop=CoastalBarbershop(direction)
        shop.lot()
        shop.shop()
        shop.pole()
        shop.save()
