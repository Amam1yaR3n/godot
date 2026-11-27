"""Draw the three native-pixel elevations of the Rio single-screen cinema."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

SIZE = (354, 334)
ORIGIN = (175, 229)
WALL = (-68,-33,68,27)
BOOTH = [(-14,27),(14,27),(14,39),(9,45),(-9,45),(-14,39)]
INK, DARK, GLASS = "#65645a", "#49645f", "#708e89"
CREAM, SALMON, CORAL = "#f3e2be", "#d9ae9a", "#ca8c78"
TILE, TEAL, GOLD = "#678781", "#54817c", "#d0b275"


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


class RioCinema:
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
        return u, (-33 if self.view == "Back" else 27), height

    def panel(self, left, bottom, right, top, color, edge=None):
        self.face([self.elevation(u,h) for u,h in
                   [(left,bottom),(right,bottom),(right,top),(left,top)]], color, edge)

    def trim(self, a, b, color, width=1):
        self.line([self.elevation(*a),self.elevation(*b)], color, width)

    def prism(self, outline, low, high, top, wall):
        for a,b in zip(outline,outline[1:]+outline[:1]):
            if self.project(*a)[0] > self.project(*b)[0]:
                self.face([(*a,low),(*b,low),(*b,high),(*a,high)],wall,INK)
        self.face([(*p,high) for p in outline],top,INK)

    def pavement(self):
        rect=(-73,-38,73,61)
        self.layer("Terrazzo",rect,-2)
        self.box(rect,0,1,"#d9cabb","#b1a393")
        for y in (47,52):
            self.line([(-70,y,1),(70,y,1)],"#b9a390")
        self.layer("Shade",rect,-1)
        for outline,dx,dy in [(corners(WALL),6,5),(BOOTH,3,2)]:
            pts=[self.project(*pt) for pt in outline]
            self.pen.polygon([(x+dx,y+dy) for x,y in pts],(78,67,58,44))

    def entrance(self,c):
        self.panel(c-14,1,c+14,50,DARK,INK)
        for x in (c-12,c+1):
            self.panel(x,3,x+11,47,GOLD)
            self.panel(x+1,5,x+10,45,"#587770",DARK)
            self.trim((x+2,31),(x+7,38),"#98afa1",2)
            self.trim((x+2,21),(x+9,21),GOLD,2)
        self.trim((c-14,1),(c+14,1),CREAM)

    def exits(self):
        self.panel(-50,1,-7,50,"#858e82",DARK)
        self.trim((-29,1),(-29,49),DARK)
        for x in (-47,-26):
            self.trim((x,21),(x+15,21),DARK,3)
            self.trim((x,22),(x+15,22),GOLD)
        self.panel(-34,55,-23,61,CREAM,INK)
        self.panel(17,26,40,47,CREAM,INK)
        self.panel(19,28,38,45,DARK)
        for h in (31,36,41):
            self.trim((20,h),(37,h),"#a5b2a3",2)

    def posters(self):
        for left in (-26,0):
            self.panel(left,13,left+22,55,CREAM,INK)
            self.panel(left+2,16,left+20,52,"#e1a288" if left==0 else "#e4c38d")
        # The two small one-sheets are composed directly in screen pixels.
        x,y=self.project(*self.elevation(20,52))
        self.pen.ellipse((x+2,y+7,x+11,y+16),fill="#f4d390")
        self.pen.polygon([(x,y+25),(x+5,y+20),(x+11,y+18),(x+18,y+12),
                          (x+18,y+28),(x,y+28)],fill=TEAL)
        self.pen.line([(x+2,y+25),(x+10,y+25)],"#bed0b2")
        x,y=self.project(*self.elevation(-6,52))
        self.pen.polygon([(x,y+28),(x+8,y+23),(x+18,y+21),(x+18,y+28)],fill=TEAL)
        self.pen.line([(x+11,y+25),(x+10,y+17),(x+7,y+11)],DARK,2)
        for dx,dy in [(-6,1),(-5,-3),(0,-5),(5,-4),(8,-1),(5,4)]:
            self.pen.polygon([(x+7,y+11),(x+7+dx//2,y+8+dy//2),(x+7+dx,y+11+dy)],fill=DARK)

    def roof(self):
        self.box((-70,-35,70,29),76,81,CREAM,CREAM)
        self.face([(*p,81) for p in corners((-67,-32,67,26))],"#c1bfb0","#a9a797")
        self.box((9,-18,28,-4),81,92,"#d5d0bc","#a4a99c")
        self.box((8,-19,29,-3),91,94,"#e1dac4","#bdbba8")
        for h in (84,87):
            if self.view=="Side":
                self.line([(28,-16,h),(28,-6,h)],INK)
            else:
                y=-18 if self.view=="Back" else -4
                self.line([(11,y,h),(26,y,h)],INK)

    def hall(self):
        self.layer("Auditorium",WALL)
        self.box(WALL,1,78,SALMON,SALMON)
        l,r=(-33,27) if self.view=="Side" else (-68,68)
        self.panel(l,1,r,12,TILE,INK)
        for u in range(l+6,r,9):
            self.trim((u,2),(u,11),"#94aa9d")
        self.trim((l,13),(r,13),CREAM)
        for h in (64,68):
            self.trim((l+1,h),(r-1,h),"#c2927f")
        if self.view=="Front":
            self.entrance(-37)
            self.entrance(37)
        elif self.view=="Back":
            self.exits()
        else:
            self.posters()
        self.roof()
        self.solids.append(("Walls",corners(WALL)))

    def screening_room(self):
        rect = (-94, -128, 77, -33)
        self.layer("ScreeningRoom", rect)
        self.box(rect, 0, 113, SALMON, SALMON)
        if self.view == "Back":
            for center in (-59, 59):
                def at(u, h):
                    return (center + u, rect[1], h)
                self.face([at(-17,0),at(17,0),at(17,49),at(-17,49)], TEAL, DARK)
                self.line([at(0,1),at(0,49)], DARK)
                for x in (-13,3):
                    self.line([at(x,20),at(x+10,20)], GOLD, 2)
        for x in (-90,-49,-9,32,73):
            self.box((x-2,-128,x+2,-125), 0, 109, CREAM, CORAL)
        self.box((-96,-130,79,-31), 109, 114, CREAM, CREAM)
        self.face([(*p,114) for p in corners((-92,-126,75,-35))], "#c1bfb0", "#a9a797")
        for x in (-59,-18,23,64):
            self.line([(x,-124,114),(x,-37,114)], "#b2b2a3")
        for x in (-54,41):
            self.box((x,-99,x+21,-82), 114, 121, "#d5d0bc", "#a4a99c")
        self.solids.append(("ScreeningRoomWalls", corners(rect)))

    def booth(self):
        self.layer("TicketBooth",(-14,27,14,45))
        self.prism(BOOTH,1,16,"#b6b0a0",TILE)
        self.prism(BOOTH,16,20,CREAM,"#d6c7ad")
        self.prism(BOOTH,20,43,GLASS,GLASS)
        self.prism(BOOTH,43,48,CREAM,"#d2c0a3")
        if self.view=="Front":
            cx,cy=self.project(0,45,20)
            self.pen.arc((cx-4,cy-5,cx+4,cy+4),180,360,GOLD,2)
            self.line([(-8,45,28),(-4,45,36)],"#adc0b1",2)
        self.solids.append(("TicketBooth",BOOTH))

    def marquee(self):
        edges=[(-60,27),(60,27),(60,48),(50,53),(17,53),(0,59),
               (-17,53),(-50,53),(-60,48)]
        self.layer("Marquee",(-60,27,60,59))
        self.prism(edges,55,73,CORAL,CREAM)
        for a,b in zip(edges,edges[1:]+edges[:1]):
            if self.project(*a)[0] <= self.project(*b)[0]:
                continue
            for h,color,width in [(55,"#9c795c",3),(62,"#c9bca1",1),(70,"#927454",3)]:
                self.line([(*a,h),(*b,h)],color,width)
            length=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
            for i in range(2,length,6):
                t=i/length
                point=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
                for h in (55,70):
                    self.pen.point(self.project(*point,h),"#f6dc9d")
        if self.view=="Front":
            # Film title on the two flat sections of the interchangeable letterboard.
            for x,title in [(-34,"BLUE"),(34,"TIDE")]:
                cx,cy=self.project(x,53,62)
                self.letters(cx,cy,title,INK)

    def letters(self,cx,cy,word,color):
        glyphs={"I":["111","010","010","010","111"],
                "B":["110","101","110","101","110"],
                "L":["100","100","100","100","111"], "U":["101","101","101","101","111"],
                "E":["111","100","110","100","111"], "T":["111","010","010","010","010"],
                "D":["110","101","101","101","110"]}
        left=cx-(len(word)*4-1)//2
        top=cy-2
        for n,letter in enumerate(word):
            for row,bits in enumerate(glyphs[letter]):
                for col,bit in enumerate(bits):
                    if bit=="1":
                        self.pen.point((left+n*4+col,top+row),fill=color)

    def sign(self):
        rect=(-55,28,-34,34)
        self.layer("RioSign",rect)
        self.box(rect,72,140,"#dc9c83",CORAL)
        if self.view!="Side":
            y=34 if self.view=="Front" else 28
            self.face([(-53,y,74),(-36,y,74),(-36,y,136),(-53,y,136)],TEAL,DARK)
            if self.view=="Front":
                sign_letters = [("1110","1001","1110","1010","1001","1001"),
                                ("1111","0110","0110","0110","0110","1111"),
                                ("0110","1001","1001","1001","1001","0110")]
                for h,rows in zip((125,106,87),sign_letters):
                    cx,cy=self.project(-44,y,h)
                    for row,bits in enumerate(rows):
                        for col,bit in enumerate(bits):
                            if bit=="1":
                                px,py=cx-4+col*2,cy-6+row*2
                                self.pen.rectangle((px,py,px+1,py+1),fill=CREAM)
            else:
                for x in (-51,-38):
                    for h in (77,132):
                        self.pen.point(self.project(x,y,h),GOLD)

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]', '',
               f'[ext_resource type="Texture2D" path="res://buildings/rio_cinema/{view}.png" id="art"]','',
               f'[node name="RioCinema{self.view}" type="Node2D"]',
               'texture_filter = 1','y_sort_enabled = true','z_index = 2','']
        tiles=[]
        row=0
        for name,image,depth,level in self.layers:
            if name != "Shade":
                ink_silhouette(image,INK,{DARK: (TEAL,TILE,GLASS), "#94695b": (SALMON,CORAL)})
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
        (OUT/f"RioCinema{self.view}.tscn").write_text('\n'.join(scene))


if __name__ == "__main__":
    for direction in ("Front","Back","Side"):
        cinema=RioCinema(direction)
        cinema.pavement()
        cinema.screening_room()
        cinema.hall()
        cinema.booth()
        cinema.sign()
        cinema.marquee()
        cinema.save()
