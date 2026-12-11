"""Redraw the ventanita from native pixel elevations and a shared chamfered footprint."""
from math import hypot, cos, sin, radians
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette
from mounted_sign import paint_sign
from surface_wear import bakery_wall, worn_step


OUT = Path(__file__).resolve().parent
SIZE, ORIGIN = (300, 280), (150, 170)
PINK, BLUSH, BRICK = '#d99886', '#e9ac97', '#a96659'
SAND, CREAM, LIGHT = '#d9bb98', '#eed6b4', '#fae9c9'
JADE, GREEN, DEEP = '#487366', '#618878', '#354f48'
LINE, ROOF = '#6d594f', '#b5a89d'
GOLD, WHEAT = '#d4a158', '#ebc684'
PLAN = [(-99,-83),(99,-83),(99,41),(63,77),(-99,77)]
FACES = ['back','east','entry','front','west']
HEIGHT = 72


def tile_skirt(d, w):
    d.rectangle((0,55,w,71),fill=JADE)
    for x in range(0,w,12):
        d.line((x,56,x,70),fill='#527e6e')
    d.line((0,64,w,64),fill='#537e6e')
    for x in range(13,w-4,30):
        d.polygon([(x,59),(x+4,63),(x,67),(x-4,63)],fill=SAND)
        d.line((x-2,63,x,61),fill=LIGHT)
    d.rectangle((0,52,w,54),fill=CREAM)
    d.line((0,55,w,55),fill='#897d64')


def coffee_bar(d):
    # Espresso machine, paired group heads, cups, hopper and saucers behind the sill.
    d.rectangle((16,16,140,50),fill=SAND,outline=LINE)
    d.rectangle((19,19,137,48),fill='#5d5148')
    d.rectangle((20,23,136,29),fill='#725f50')
    d.rectangle((21,44,136,48),fill='#8c7058')
    d.rounded_rectangle((30,31,60,45),2,fill='#acafa2',outline='#4c514b')
    d.rectangle((32,31,58,33),fill='#d5d2ba')
    d.rectangle((33,36,57,42),fill='#5b645b')
    for x in (38,51):
        d.line((x,36,x,38),fill='#c2b89e')
        d.line((x,38,x+4,38),fill='#484a42')
        d.rectangle((x-1,40,x+2,42),fill=LIGHT)
    for x in (34,40,49):
        d.rectangle((x,28,x+3,30),fill=CREAM)
        d.point((x+4,28),fill=CREAM)
    d.line((32,44,58,44),fill='#ddcfb4')
    d.polygon([(67,29),(77,29),(76,34),(73,37),(71,37),(68,34)],fill='#967757',outline='#4c4b42')
    d.line((68,30,76,30),fill='#c8a779')
    d.rectangle((70,37,75,44),fill='#969a88',outline='#545d52')
    d.line((68,45,78,45),fill='#c4baa3')
    for x,h in [(101,8),(110,11),(121,6)]:
        d.polygon([(x,45-h),(x+6,45-h),(x+5,45),(x+1,45)],fill=CREAM)
        for y in range(45-h,45,3):
            d.line((x,y,x+6,y),fill=LIGHT)
    # Place the bread at the counter so the bakery reads from across the street.
    d.rounded_rectangle((79,34,105,46),2,fill='#af885f',outline=LINE)
    for left,top in ((80,32),(86,29),(92,31)):
        d.rounded_rectangle((left,top,left+11,top+5),2,fill=WHEAT,outline='#ad7b4c')
        d.line((left+5,top+1,left+3,top+3),fill='#b28250')
    d.line((80,42,103,42),fill='#d3a875')
    d.rectangle((18,47,138,49),fill='#779284')


def arch_window(d,x,w,loaves):
    # Layered round arch, clipped at its spring line above a square-bottomed light.
    for pad,top,bottom,color in [(0,12,53,LINE),(1,13,52,CREAM),(4,16,50,JADE),(5,17,49,'#496760')]:
        l,r=x+pad,x+w-pad
        cy=top+(r-l)//2
        d.pieslice((l,top,r,2*cy-top),180,360,fill=color)
        d.rectangle((l,cy,r,bottom),fill=color)
    d.line((x+3,32,x+w-3,32),fill='#b2a486')
    d.line((x+5,41,x+w-5,41),fill='#ae8a5c')
    for u in (x+8,x+25):
        d.rounded_rectangle((u,34,u+15,40),3,fill='#ab7643')
        d.rounded_rectangle((u+1,34,u+14,38),2,fill=WHEAT)
        for delta in (4,9):
            d.line((u+delta,35,u+delta-2,37),fill='#b78248')
    for u in (x+9,x+21,x+33):
        d.rectangle((u,44,u+7,48),fill='#ab7645')
        d.rectangle((u+1,44,u+6,45),fill='#edd09a')
        d.line((u+2,46,u+5,46),fill='#be7760' if loaves else '#d59a63')
    d.line((x+13,28,x+20,21),fill='#77958a')
    d.line((x+17,28,x+21,24),fill='#77958a')
    d.rectangle((x-1,52,x+w+1,54),fill=CREAM,outline='#aa8d70')


def wall(face,w):
    im=Image.new('RGBA',(w+1,HEIGHT+1),PINK)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,w,6),fill='#bd8070')
    d.line((1,7,1,51),fill=BLUSH)
    tile_skirt(d,w)
    if face=='front':
        coffee_bar(d)
    elif face=='entry':
        d.rectangle((8,11,w-8,71),fill=SAND,outline=LINE)
        d.rectangle((11,14,w-11,70),fill='#4e6356',outline=DEEP)
        d.rectangle((13,44,w-13,47),fill='#a68d6a')
        d.rectangle((16,38,22,43),fill='#cead7b')
        d.rectangle((7,69,w-7,72),fill='#c7b4a0',outline=LINE)
        d.rectangle((6,10,w-6,13),fill=CREAM,outline='#9a816e')
    elif face=='east':
        for i,x in enumerate((9,65)):
            arch_window(d,x,48,i==1)
    elif face=='back':
        d.rectangle((145,16,179,72),fill=SAND,outline=LINE)
        d.rectangle((148,19,176,69),fill='#516352',outline=DEEP)
        d.line((149,48,174,48),fill='#9a8166',width=2)
        d.rectangle((143,15,181,18),fill=CREAM,outline='#947964')
        d.rectangle((144,69,180,72),fill='#bca996',outline=LINE)
        for x in (64,101):
            d.rectangle((x,14,x+29,32),fill=CREAM,outline='#927b69')
            d.rectangle((x+3,17,x+26,29),fill=DEEP)
            for y in (18,22,26):
                d.line((x+4,y,x+25,y),fill='#939d8c')
        # Elbow and fan box at the oven outlet.
        d.rounded_rectangle((28,15,43,25),3,fill='#b6ab98',outline=LINE)
        d.rectangle((27,22,35,41),fill='#afa592',outline=LINE)
        d.line((29,24,29,38),fill=CREAM)
        d.rectangle((21,40,43,59),fill='#a69985',outline=LINE)
        for y in (44,48,52,56):
            d.line((25,y,39,y),fill='#646959')
    d.line((0,HEIGHT,w,HEIGHT),fill=DEEP)
    return im


def paint_entry_recess(body, anchor):
    # Use the moving leaf's cutout so the sloped lintel and sill keep their pixels.
    opening = Image.open(OUT / "entrance/frontdoor_opening.png").getchannel("A")
    room = Image.new("RGBA", opening.size, "#715a4e")
    d = ImageDraw.Draw(room)
    # Viewed through the bevel, the far wall and its floor joint are horizontal.
    d.rectangle((0, 27, 37, 36), fill="#4e685b")
    d.line((0, 27, 37, 27), fill="#ad9980")
    d.line((0, 36, 37, 36), fill="#473f36")
    d.rectangle((0, 37, 37, 83), fill="#a09176")
    for y in (43, 55, 67, 79):
        d.line((0, y, 37, y), fill="#91836e")
    for x in (10, 28):
        d.line((x, 37, x, 83), fill="#998b72")
    # One end of the bread display is visible to the left of the clear aisle.
    d.rectangle((0, 33, 11, 42), fill="#846a4e", outline="#55483c")
    d.rectangle((0, 32, 12, 34), fill="#b19873", outline="#665140")
    d.rounded_rectangle((4, 28, 10, 32), radius=2, fill="#c79f65", outline="#8a6747")
    d.line((7, 29, 6, 30), fill="#ead099")
    # The indoor woven mat stops short of the stone threshold.
    d.polygon([(1, 63), (23, 50), (28, 54), (6, 67)], fill="#647c69", outline="#505f51")
    d.line((5, 64, 24, 53), fill="#89947b")
    body.paste(room, anchor, opening)


def canvas():
    return Image.new('RGBA',SIZE)


class View:
    elevation = staticmethod(wall)
    stripes = ((WHEAT,GOLD),(LIGHT,"#ddc7a7"))

    def __init__(self, name):
        self.name=name

    def p(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=-y,x
        return ORIGIN[0]+round(x),ORIGIN[1]+round(.6*y)-round(.8*z)

    def poly(self,d,points,fill,edge=None):
        d.polygon([self.p(*pt) for pt in points],fill=fill,outline=edge)

    def ring(self,d,shape,z,color,edge=None):
        self.poly(d,[(x,y,z) for x,y in shape],color,edge)

    def block(self,d,shape,b,t,top,side):
        for a,c in zip(shape,shape[1:]+shape[:1]):
            if self.p(*a)[0]>self.p(*c)[0]:
                self.poly(d,[(*a,b),(*c,b),(*c,t),(*a,t)],side,LINE)
        self.ring(d,shape,t,top,LINE)

    def sign(self,image):
        front = View('Front')
        mount = (-25, 75)
        paint_sign(image, self.p(*mount), front.p(*mount), front._paint_sign)

    def _paint_sign(self,d):
        profile=[(-88,92),(-88,99),(-77,99),(-77,106),(-65,106),(-65,115),
                 (16,115),(16,106),(28,106),(28,99),(39,99),(39,92)]
        # A single inset panel lets the lettering run across the stepped crest.
        for y in (72,77):
            self.poly(d,[(x,y,z) for x,z in profile],BRICK if y==77 else '#c69a83',LINE)
        for (x,z),(x1,z1) in zip(profile,profile[1:]):
            if z==z1:
                self.poly(d,[(x,72,z),(x1,72,z),(x1,77,z),(x,77,z)],CREAM,LINE)
        x,y=self.p(-62,77,111)
        letters={'L':(8,8,8,8,15),'A':(6,9,15,9,9),'M':(17,27,21,17,17),
                 'I':(7,2,2,2,7),'G':(7,8,11,9,7)}
        cursor=x+8
        for ch in 'LA MIGA':
            if ch==' ':
                cursor+=5
                continue
            width={'I':3,'M':5}.get(ch,4)
            for row,bits in enumerate(letters[ch]):
                for col in range(width):
                    if bits & (1<<(width-col-1)):
                        a,b=cursor+col*2,y+row*2
                        d.rectangle((a,b,a+1,b+1),fill=LIGHT)
            cursor+=width*2+2
        # A slashed loaf on the left end of the stepped fascia.
        lx,ly=self.p(-74,77,102)
        d.rounded_rectangle((lx-8,ly-3,lx+7,ly+3),3,fill=WHEAT,outline='#966947')
        for dx in (-3,2):
            d.line((lx+dx,ly-2,lx+dx-2,ly),fill='#b98751')
        for a,b in [(-82,-59),(9,32)]:
            left,yy=self.p(a,77,96)
            right,_=self.p(b,77,96)
            d.line((left,yy,right,yy),fill=WHEAT)

    def hood(self,d):
        def box(x,y,w,h,b,t,top,side):
            self.block(d,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],b,t,top,side)
        box(-84,-69,41,19,85,88,'#b4aa97','#8d887a')
        box(-81,-66,20,14,88,102,'#c6beaf','#97978a')
        box(-83,-68,24,18,102,105,'#d5c8b9','#afa795')
        x,y=self.p(-71,-59,93)
        if self.name=='Front':
            y+=4
        else:
            y+=5
        for i in (-3,0,3):
            d.line((x-6,y+i,x+6,y+i),fill='#686e63')
        box(-55,-62,8,8,88,95,'#c9bdad','#a39d8e')
        box(-57,-64,12,12,95,98,'#d5c9b9','#aea694')

    def awning(self,d):
        for x in (-82,37):
            d.line([self.p(x,78,60),self.p(x,96,73)],fill=LINE,width=2)
        for i in range(13):
            x=-87+i*10
            hi,lo=self.stripes[i%2]
            self.poly(d,[(x,77,82),(x+10,77,82),(x+10,96,73),(x,96,73)],hi)
            self.poly(d,[(x,96,73),(x+10,96,73),(x+10,96,69),(x+8,96,66),(x+2,96,66),(x,96,69)],lo,LINE)
        for x in (-87,43):
            d.line([self.p(x,77,82),self.p(x,96,73),self.p(x,96,69)],fill=LINE)
        d.line([self.p(-87,77,82),self.p(43,77,82)],fill=LINE)

    def body(self):
        im=canvas()
        d=ImageDraw.Draw(im)
        if self.name=='Back':
            self.awning(d)
        for i,face in enumerate(FACES):
            a,b=PLAN[(i+1)%len(PLAN)],PLAN[i]
            x0,y0=self.p(*a)
            x1,y1=self.p(*b)
            if x1<=x0:
                continue
            w=round(hypot(a[0]-b[0],a[1]-b[1]))
            elevation=self.elevation(face,w)
            for x in range(x0,x1+1):
                t=(x-x0)/(x1-x0)
                u=round(w*t)
                im.paste(elevation.crop((u,0,u+1,HEIGHT+1)),(x,round(y0+(y1-y0)*t)-HEIGHT))
            if face == 'entry' and self.name == 'Front':
                # FrontDoor's leaf origin is (-13, -82) from its (81, 43) mount.
                paint_entry_recess(im, (ORIGIN[0] + 81 - 13, ORIGIN[1] + 43 - 82))
            d.line((x0,y0-HEIGHT,x0,y0),fill=LINE)
            d.line((x1,y1-HEIGHT,x1,y1),fill=LINE)
        self.block(d,PLAN,86,92,CREAM,SAND)
        inset=[(-94,-78),(94,-78),(94,39),(61,72),(-94,72)]
        self.ring(d,inset,92,'#9c8b80',LINE)
        self.ring(d,[(-91,-74),(92,-74),(92,37),(60,69),(-91,69)],92,ROOF)
        # Low roof details: inner flashing shadow, coping joints and hood shadow.
        roof_edge=[self.p(x,y,92) for x,y in inset]
        for a,c in zip(roof_edge,roof_edge[1:]+roof_edge[:1]):
            if c[0]>a[0] and a[1]==c[1]:
                d.line((a[0]+2,a[1]+1,c[0]-2,c[1]+1),fill='#a19183',width=2)
        for x in (-68,2,71):
            for y,delta in ((-83,4),(77,-4)):
                if y<0 or x<=60:
                    d.line([self.p(x,y,92),self.p(x,y+delta,92)],fill='#bba68e')
        for x,delta in ((-99,4),(99,-4)):
            for y in (-50,11):
                d.line([self.p(x,y,92),self.p(x+delta,y,92)],fill='#bba68e')
        hood_shadow=[self.p(x,y,88) for x,y in [(-84,-69),(-43,-69),(-43,-50),(-84,-50)]]
        d.polygon([(x+4,y+3) for x,y in hood_shadow],fill='#a29488')
        if self.name=='Back':
            self.sign(im)
        self.hood(d)
        if self.name!='Back':
            self.sign(im)
        shelf=[(-85,77),(42,77),(42,86),(-85,86)]
        if self.name!='Back':
            self.block(d,shelf,27,31,'#839783',JADE)
            self.awning(d)
        return im


def scene(name, view=None, model="CubanBakery", prefix=""):
    view=view or View(name)
    footprint=[view.p(*p) for p in PLAN]
    mask=Image.new('1',SIZE)
    ImageDraw.Draw(mask).polygon(footprint,fill=1)
    ground=canvas()
    d=ImageDraw.Draw(ground)
    apron=[(-102,-85),(103,-85),(103,44),(65,83),(-102,83)]
    view.ring(d,apron,0,'#c6b49d','#998979')
    view.ring(d,[(55,78),(99,34),(107,42),(63,86)],1,SAND,LINE)
    shadow=canvas()
    sd=ImageDraw.Draw(shadow)
    for n in range(12):
        sd.polygon([(x+n,y+round(n*.65)) for x,y in footprint],fill=(65,55,50,45))
    body=view.body()
    ink_silhouette(body, LINE, {DEEP: (JADE, GREEN), "#87574d": (BRICK, BLUSH, PINK)})
    if model == "CubanBakery" and name == "Front":
        bakery_wall(body, ORIGIN)
        worn_step(ground, ORIGIN, 73, 40)
    l,t,r,b=body.getbbox()
    tiles=[]
    nodes=['[gd_scene format=3]','',f'[ext_resource type="Texture2D" path="res://buildings/cuban_bakery/{prefix}{name.lower()}.png" id="atlas"]','',
           f'[node name="{model}{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']

    if name in ('Front','Back'):
        resource=f'res://buildings/cuban_bakery/entrance/{name}Door.tscn'
        nodes[4:4]=[f'[ext_resource type="PackedScene" path="{resource}" id="door"]','']
        interior = {
            "CubanBakery": "res://buildings/cuban_bakery/interior/LaMigaInterior.tscn",
            "ConchaBakery": "res://buildings/concha_bakery/interior/ConchaInterior.tscn",
        }[model]
        anchor=(81,43) if name=='Front' else (63,51)
        nodes.extend(['[node name="Entrance" parent="." instance=ExtResource("door")]',
                      f'interior_scene = "{interior}"',
                      f'position = Vector2({anchor[0]}, {anchor[1]})',''])

    def sprite(label,bounds,level,depth,region):
        x,y,right,bottom=bounds
        u,v=region
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',
                      f'position = Vector2(0, {depth-ORIGIN[1]})',f'z_index = {level}','centered = false',
                      f'offset = Vector2({x-ORIGIN[0]}, {y-depth})','texture = ExtResource("atlas")','region_enabled = true',
                      f'region_rect = Rect2({u}, {v}, {right-x}, {bottom-y})',''])
    row=0
    for label,im,level in [('Threshold',ground,-2),('Shadow',shadow,-1)]:
        bounds=im.getbbox()
        sprite(label,bounds,level,ORIGIN[1],(0,row))
        tile=im.crop(bounds)
        tiles.append((tile,row))
        row+=tile.height+2

    def baseline(x):
        x=max(min(p[0] for p in footprint),min(x,max(p[0] for p in footprint)))
        return mask.crop((x,0,x+1,SIZE[1])).getbbox()[3]-1
    start=l
    depth=baseline(l)
    for x in range(l+1,r+1):
        if x==r or abs(baseline(x)-depth)>2:
            trimmed=body.crop((start,t,x,b)).getbbox()
            if trimmed:
                a,y,c,z=trimmed
                sprite('Facade'+str(start-l+1),(start+a,t+y,start+c,t+z),0,depth,(start-l+a,row+y))
            start=x
            depth=baseline(x)
    tiles.append((body.crop((l,t,r,b)),row))
    atlas=Image.new('RGBA',(max(im.width for im,_ in tiles),row+b-t))
    for im,y in tiles:
        atlas.paste(im,(0,y))
    atlas.save(OUT/(prefix+name.lower()+'.png'))
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,points in [('Footprint',PLAN),('Counter',[(-85,76),(42,76),(42,86),(-85,86)])]:
        points=[view.p(*pt) for pt in points]
        coords=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]}' for x,y in points)
        nodes.extend([f'[node name="{label}" type="CollisionPolygon2D" parent="Walls"]',f'polygon = PackedVector2Array({coords})',''])
    (OUT/f'{model}{name}.tscn').write_text('\n'.join(nodes))


def leaf(side):
    beveled=side=='Front'
    sheet=Image.new('RGBA',(38*7,84))
    for frame in range(7):
        im=Image.new('RGBA',(38,84))
        pen=ImageDraw.Draw(im)
        # The public entrance is cut at 45 degrees into the street corner.
        angle=radians(45+frame*7 if beveled else frame*13)
        w,h=(27,54) if beveled else (26,48)
        def pt(x,y):
            return 3+round(x*cos(angle)),24+y-round(.6*x*sin(angle))
        def panel(l,t,r,b,fill,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],fill,edge)
        panel(0,0,w,h,GREEN,DEEP)
        panel(3,3,w-3,h-12,'#64877b',JADE)
        pen.line([pt(5,20),pt(13,6)],'#aac5ac',2)
        if beveled:
            panel(5,27,w-5,31,'#c5b18b','#92876c')
            pen.line([pt(9,29),pt(16,29)],'#a47e53')
        panel(3,h-10,w-3,h-3,GREEN,'#4d7362')
        pen.line([pt(w-4,25),pt(w-4,33)],WHEAT,2)
        sheet.paste(im,(frame*38,0))
    sheet.save(OUT/'entrance'/f'{side.lower()}_leaf.png')


if __name__=='__main__':
    for direction in ('Front','Back'):
        leaf(direction)
    for direction in ('Front','Back','Side'):
        scene(direction)
