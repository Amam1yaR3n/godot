"""Build three native-pixel views of the lobster gift shop with Pillow."""
from math import cos, pi, sin
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette


OUT = Path(__file__).resolve().parent
SIZE = (312, 316)
OX, OY = 148, 194
WALL = (-103,-50,103,41)
INK = '#675f52'
CREAM = '#ecd4a8'
LIGHT = '#fff0cd'
WOOD = '#b79672'
TEAL = '#46766f'
GLASS = '#698c81'
SHELL = '#d87e60'
RIDGE = '#a65347'
GLOW = '#f1a17a'
FONT = {'G':('1111','1000','1011','1001','1111'),'I':('111','010','010','010','111'),
        'F':('1111','1000','1110','1000','1000'),'T':('111','010','010','010','010'),
        'S':('1111','1000','1111','0001','1111')}


class View:
    def __init__(self,name):
        self.name=name

    def point(self,x,y,z=0):
        if self.name=='Back':
            x,y=-x,-y
        elif self.name=='Side':
            x,y=y,-x
        return OX+x,OY+round(.6*y)-round(.8*z)

    def rect(self,plan,z=0):
        a,t=self.point(*plan[:2],z)
        r,b=self.point(*plan[2:],z)
        return min(a,r),min(t,b),max(a,r),max(t,b)

    def path(self,d,points,color,width=1):
        d.line([self.point(*pt) for pt in points],fill=color,width=width)

    def face(self,d,points,color,edge=None):
        d.polygon([self.point(*pt) for pt in points],fill=color,outline=edge)


def panel(d,box,fill,edge=INK,r=0):
    d.rounded_rectangle(box,r,fill=fill,outline=edge)


def display(d,a,t,r,b):
    panel(d,(a-2,t-2,r+2,b+2),CREAM,WOOD)
    panel(d,(a,t,r,b),GLASS,'#3e655e')
    d.rectangle((a+1,t+1,r-1,t+4),fill='#577c72')
    mid=a+34
    d.line((mid,t,mid,b),fill='#adc2a5',width=2)
    # Travel postcards: sea, a sunset, and a striped lighthouse.
    for i in range(3):
        x=a+7+i*2
        y=t+4+i*8
        panel(d,(x,y,x+16,y+8),LIGHT,'#8f8d74')
        d.rectangle((x+2,y+1,x+14,y+6),fill=('#a8c5ae','#dfaa86','#a9bcb0')[i])
        d.rectangle((x+2,y+5,x+14,y+6),fill='#749f9d')
        if i==1:
            d.ellipse((x+5,y+2,x+10,y+6),fill='#f4cf8a')
        elif i==2:
            d.line((x+11,y+1,x+11,y+5),fill=CREAM,width=2)
            d.point((x+11,y+3),fill=RIDGE)
        else:
            d.line((x+8,y+2,x+8,y+5),fill=TEAL)
            d.line((x+5,y+2,x+10,y+1),fill=TEAL)
    y=b-13
    d.rectangle((mid+2,y,r-2,y+2),fill='#c1aa84')
    x=mid+14
    d.polygon([(x-8,y-7),(x-6,y-11),(x-2,y-12),(x+2,y-13),(x+7,y-11),
               (x+8,y-7),(x+2,y-1),(x-2,y-1)],fill='#ebcba2',outline='#ba9877')
    for dx in (-4,0,4):
        d.line((x+dx,y-10,x,y-3),fill='#d4af88')
    x=r-10
    pts=[]
    for i in range(10):
        ang=-pi/2+i*pi/5
        rad=7 if i%2==0 else 3
        pts.append((x+round(rad*cos(ang)),b-8+round(rad*sin(ang))))
    d.polygon(pts,fill='#dc9276',outline='#ae715b')
    d.line((r-16,t+7,r-12,t+3),fill='#aac6b3')
    d.line((a-3,b+2,r+3,b+2),fill=LIGHT,width=2)


def shop_wall(v,d):
    x,t,r,b=v.rect(WALL)
    panel(d,(x,b-73,r,b),'#a7bda5')
    for yy in range(b-5,b-72,-7):
        d.line((x+1,yy,r-1,yy),fill='#8eaa95')
        d.line((x+1,yy+1,r-1,yy+1),fill='#b6cab0')
    d.rectangle((x+1,b-5,r-1,b-1),fill='#829c87')
    for a in (x+1,r-4):
        d.rectangle((a,b-64,a+3,b-1),fill=CREAM)
    if v.name=='Front':
        a=x+62
        panel(d,(a-2,b-46,a+28,b),CREAM,WOOD)
        panel(d,(a,b-44,a+25,b-2),TEAL)
        panel(d,(a+3,b-41,a+22,b-18),GLASS,CREAM)
        d.line((a+7,b-27,a+16,b-37),fill='#b0c7af',width=2)
        panel(d,(a+3,b-15,a+21,b-5),'#5c8376','#4c7066',1)
        d.line((a+22,b-18,a+22,b-13),fill=LIGHT,width=2)
        display(d,x+108,b-45,r-11,b-11)
    elif v.name=='Back':
        a=x+41
        panel(d,(a-2,b-44,a+32,b),CREAM,WOOD)
        panel(d,(a,b-42,a+30,b-1),'#dfc5a0','#a48c6d')
        for j in (7,15,23):
            d.line((a+j,b-40,a+j,b-3),fill='#c8af8a')
        for yy in (b-37,b-8):
            panel(d,(a+2,yy,a+28,yy+3),CREAM,None)
        d.line((a+25,b-21,a+25,b-15),fill=INK,width=2)
        panel(d,(x+106,b-42,x+157,b-25),CREAM,WOOD)
        for yy in range(b-38,b-25,4):
            d.line((x+110,yy,x+153,yy),fill='#8c9281',width=2)
        d.line((r-17,b-63,r-17,b-16),fill=INK,width=2)
        panel(d,(r-22,b-24,r-11,b-11),'#b5af99',INK,1)
        panel(d,(r-20,b-21,r-13,b-17),CREAM,None)
    else:
        for a in (x+15,x+51):
            panel(d,(a,b-44,a+22,b-15),CREAM,WOOD)
            panel(d,(a+3,b-41,a+19,b-18),GLASS,TEAL)
            d.line((a+5,b-29,a+13,b-37),fill='#adc6af',width=2)
            d.line((a+3,b-29,a+19,b-29),fill=CREAM)
            for j in (a-6,a+23):
                panel(d,(j,b-41,j+5,b-16),CREAM,WOOD)
                for yy in range(b-37,b-17,4):
                    d.line((j+1,yy,j+4,yy),fill='#bca486')


def roof(v,d):
    # The full front slope extends over the porch; the ridge runs east-west.
    if v.name=='Side':
        v.face(d,[(-103,-50,88),(-103,-7,101),(-103,67,88)],'#aec3ac',INK)
    for y in ([73,-55] if v.name=='Back' else [-55,73]):
        color='#a3bdb1' if y==-55 else '#85aaa4'
        v.face(d,[(-109,-7,102),(109,-7,102),(109,y,88),(-109,y,88)],color,TEAL)
        for a in range(-100,108,17):
            v.path(d,[(a,-7,102),(a,y,88)],'#70968e')
            v.path(d,[(a+1,-7,102),(a+1,y,88)],'#b1c8b9')
        v.path(d,[(-109,y,88),(109,y,88)],'#547c75',4)
        v.path(d,[(-108,y,89),(108,y,89)],'#c1d4c2')
    v.path(d,[(-109,-7,102),(109,-7,102)],'#5a8179',4)
    v.path(d,[(-108,-7,104),(108,-7,104)],'#bdd1bf',2)
    # Trim visible front and rear eaves; side shows the pitch directly.
    if v.name=='Side':
        v.path(d,[(-109,-55,86),(-109,-7,100),(-109,73,86)],CREAM,4)
        v.path(d,[(-109,-55,84),(-109,-7,98),(-109,73,84)],WOOD)
    else:
        near=73 if v.name=='Front' else -55
        v.path(d,[(-109,near,84),(109,near,84)],WOOD,6)
        v.path(d,[(-109,near,86),(109,near,86)],CREAM,4)
    if v.name=='Front':
        a,y=v.point(-59,73,92)
        panel(d,(a,y,a+65,y+15),'#b57561',INK,3)
        d.rounded_rectangle((a+1,y+1,a+64,y+14),3,outline=CREAM)
        x=a+8
        for letter in 'GIFTS':
            for i,row in enumerate(FONT[letter]):
                for j,c in enumerate(row):
                    if c=='1':
                        d.rectangle((x+2*j,y+3+i*2,x+2*j+1,y+4+i*2),fill=LIGHT)
            x+=len(FONT[letter][0])*2+3


def lobster(v,d):
    """Sculpture profiles in native pixels; mount points are shared across views."""
    for x in (-32,43):
        a,t=v.point(x,-7,118)
        _,b=v.point(x,-7,102)
        panel(d,(a-3,t,a+3,b),CREAM,WOOD)
        panel(d,(a-5,b-2,a+5,b+1),'#d9c09a',INK,1)
    cx,cy=v.point(0,-7,130)
    direction=-1 if v.name=='Back' else 1
    def pts(points):
        return [(cx+x*direction,cy+y) for x,y in points]
    def patch(points,color=SHELL,edge=RIDGE):
        d.polygon(pts(points),fill=color,outline=edge)
    def stroke(points,color,width=1):
        d.line(pts(points),fill=color,width=width)
    def oval(x,y,rx,ry,fill,edge=RIDGE):
        x=cx+direction*x
        d.ellipse((x-rx,cy+y-ry,x+rx,cy+y+ry),fill=fill,outline=edge)
    if v.name=='Side':
        # The foreshortened tail sits behind the head; spread claws flank its face.
        for x,y in [(-10,-42),(10,-42),(0,-45)]:
            oval(x,y,9,8,SHELL)
        for i in range(4):
            y=-33+i*7
            oval(0,y,9+i,7+i//2,'#cd755c')
            stroke([(-6,y-4),(-2,y-6),(3,y-6)],GLOW)
        for s in (-1,1):
            for i in range(3):
                stroke([(s*9,-7+i*3),(s*(16+i*2),-5+i*4),(s*(19+i*2),i*4+2)],RIDGE,3)
        oval(0,2,15,17,SHELL)
        patch([(-11,8),(-6,14),(2,16),(9,12),(13,6),(12,12),(6,17),
               (0,18),(-6,16)],'#bf6955',None)
        stroke([(-10,-5),(-6,-10),(1,-12),(5,-12)],GLOW,2)
        for s in (-1,1):
            oval(s*6,10,2,2,'#52483e','#52483e')
            stroke([(s*5,9),(s*5,9)],LIGHT)
            stroke([(s*4,2),(s*10,-7),(s*20,-10),(s*31,-6),(s*39,4)],RIDGE,3)
            stroke([(s*5,1),(s*11,-8),(s*20,-11),(s*29,-8)],GLOW)
            stroke([(s*9,10),(s*16,14),(s*22,17)],RIDGE,5)
            claw=[(16,15),(20,10),(27,9),(32,12),(35,19),(34,26),(30,31),
                  (23,34),(26,28),(26,24),(23,22),(17,24),(20,19),(15,20)]
            patch([(s*x,y) for x,y in claw])
            stroke([(s*21,13),(s*26,11),(s*30,13)],GLOW,2)
        return
    # Broad tail fan and progressively overlapping shell segments.
    patch([(57,-3),(67,-12),(78,-14),(85,-11),(86,-6),(84,-2),(87,2),
           (84,9),(78,15),(70,16),(62,13),(54,6)],'#de8567')
    patch([(62,8),(69,11),(76,11),(84,6),(81,12),(75,15),(68,14)],'#bd6956',None)
    stroke([(67,-10),(75,-12),(80,-11)],GLOW,2)
    for line in [[(60,2),(77,-8),(82,-9)],[(60,3),(79,-1),(84,0)],[(60,4),(77,8),(81,9)]]:
        stroke(line,'#b86050',2)
    for x,rx,ry in [(54,9,7),(43,12,9),(29,13,11),(13,15,13)]:
        oval(x,1,rx,ry,SHELL)
        patch([(x-rx+2,5),(x-2,ry-2),(x+4,ry-3),(x+rx-2,3),(x+rx-4,ry-4),
               (x+2,ry),(x-3,ry),(x-rx+3,ry-4)],'#c66b56',None)
        patch([(x-rx+3,-ry+6),(x-4,-ry+2),(x+1,-ry+1),(x+4,-ry+3),
               (x+1,-ry+5),(x-5,-ry+5)],GLOW,None)
    for i in range(4):
        x=-19+i*10
        path=[(x,6),(x-6,13),(x-10,20),(x-11,26-i)]
        stroke(path,RIDGE,4)
        stroke(path[:-1],SHELL,2)
    patch([(-44,-3),(-34,-12),(-24,-16),(-7,-17),(5,-15),(12,-10),(16,0),(14,9),
           (7,14),(-8,14),(-22,12),(-31,7),(-36,3)],SHELL)
    patch([(-30,5),(-20,9),(-4,10),(4,8),(13,2),(12,8),(6,13),
           (-7,13),(-22,11)],'#bd6854',None)
    patch([(-33,-8),(-23,-14),(-9,-16),(0,-14),(-3,-11),(-16,-11),(-27,-7)],GLOW,None)
    stroke([(-17,-14),(-9,-15),(-6,-15)],'#f7b58a',2)
    oval(-30,-6,2,2,'#51483c','#51483c')
    stroke([(-30,-7),(-30,-7)],LIGHT)
    # Each claw has a thumb, a hooked finger and an open notch.
    stroke([(-33,-2),(-41,-9),(-46,-13)],RIDGE,6)
    patch([(-41,-10),(-44,-21),(-51,-26),(-60,-27),(-70,-24),(-78,-18),(-82,-11),
           (-77,-12),(-67,-17),(-59,-17),(-55,-13),(-62,-10),(-70,-8),(-64,-6),
           (-54,-7),(-47,-10)],'#d27a60')
    patch([(-61,-24),(-52,-24),(-47,-21),(-45,-16),(-46,-13),(-50,-17)],'#bc6754',None)
    stroke([(-74,-20),(-65,-24),(-56,-25),(-49,-22)],GLOW,2)
    stroke([(-31,5),(-40,11),(-48,13)],RIDGE,7)
    patch([(-43,9),(-49,8),(-57,10),(-68,9),(-77,5),(-83,0),(-82,9),(-78,16),
           (-70,22),(-62,24),(-52,23),(-44,18),(-41,15),(-36,13),(-37,8),
           (-41,6),(-46,5),(-49,2),(-52,2),(-51,7)],'#e18968')
    patch([(-78,13),(-71,18),(-62,21),(-53,20),(-45,15),(-47,19),
           (-54,22),(-63,23),(-71,21)],'#be6753',None)
    stroke([(-80,5),(-75,11),(-67,14),(-59,15)],'#f4aa80',2)
    for lift in (0,4):
        path=[(-20,-11),(-32,-24-lift),(-48,-32-lift),(-62,-34-lift),
              (-76,-32-lift),(-87,-26-lift),(-94,-18-lift)]
        stroke(path,RIDGE,2)
        stroke(path[1:5],GLOW)


def board(v,d):
    # Leaning nose and two broad diagonal stripes, clipped by the curved rail.
    x,y=v.point(-77,54,0)
    if v.name=='Side':
        panel(d,(x-2,y-47,x+3,y-1),CREAM,WOOD,2)
        d.line((x-1,y-34,x+1,y-40),fill=SHELL,width=2)
        return
    board_im=Image.new('RGBA',(22,53))
    pen=ImageDraw.Draw(board_im)
    shape=[(3,50),(2,47),(2,34),(5,18),(10,5),(14,1),(17,0),(19,3),(19,15),
           (16,30),(10,47),(7,52)]
    pen.polygon(shape,fill=LIGHT,outline=WOOD)
    mask=board_im.getchannel('A')
    for offset,color in [(0,'#db8b72'),(11,'#7eaaa4')]:
        pen.polygon([(1,24+offset),(20,10+offset),(20,17+offset),(1,31+offset)],fill=color)
    board_im.putalpha(mask)
    pen.line(shape+[shape[0]],fill=INK)
    # Composite outside of the drawing context to retain each native color.
    return board_im,(x-9,y-50)


def wood_deck(v,d):
    plan=(-107,-53,107,72)
    x,t,r,b=v.rect(plan)
    panel(d,(x,t-2,r,b+2),'#bf9875',INK,1)
    panel(d,(x,t-3,r,b-1),'#dcb893',WOOD,1)
    for y in range(-48,72,9):
        v.path(d,[(-105,y,4),(105,y,4)],'#c9a27d')
    d.line((x+1,b-1,r-1,b-1),fill=CREAM)
    v.face(d,[(-49,71,1),(-5,71,1),(-5,83,1),(-49,83,1)],'#ddc2a0',WOOD)


def lot(v,d):
    x,t,r,b=v.rect((-111,71,111,154))
    panel(d,(x,t,r,b),'#c7c2ae','#a6a695',1)
    for a in (32,93):
        v.path(d,[(a,77,0),(a,150,0)],'#efe2bd',2)
    x,t,r,b=v.rect((48,76,77,82))
    panel(d,(x,t,r,b),CREAM,WOOD,1)


def shadow(v,d):
    x,t,r,b=v.rect(WALL)
    d.polygon([(x,t),(r,t),(r+14,t+10),(r+14,b+10),(x+14,b+10),(x,b)],fill=(76,65,65,45))


def build(name):
    v=View(name)
    tiles=[]
    scene=['[gd_scene format=3]','',
           f'[ext_resource type="Texture2D" path="res://buildings/souvenir_shop/{name.lower()}.png" id="atlas"]','']
    nodes=[f'[node name="SouvenirShop{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    row=0

    def save(label,image,depth,z=0):
        nonlocal row
        if z == 0:
            ink_silhouette(image, INK, {RIDGE: (SHELL, GLOW), "#46665b": (TEAL, GLASS)})
        l,t,r,b=image.getbbox()
        assert 0<l<r<SIZE[0] and 0<t<b<SIZE[1]
        tile=image.crop((l,t,r,b))
        tiles.append(tile)
        nodes.extend([f'[node name="{label}" type="Sprite2D" parent="."]',f'position = Vector2(0,{depth-OY})',
                      f'z_index = {z}','centered = false',f'offset = Vector2({l-OX},{t-depth})',
                      'texture = ExtResource("atlas")','region_enabled = true',
                      f'region_rect = Rect2(0,{row},{tile.width},{tile.height})',''])
        row+=tile.height+2

    for label,paint,z in [('Parking',lot,-2),('Platform',wood_deck,-2),('Shadow',shadow,-1)]:
        im=Image.new('RGBA',SIZE)
        paint(v,ImageDraw.Draw(im))
        save(label,im,OY,z)
    im=Image.new('RGBA',SIZE)
    shop_wall(v,ImageDraw.Draw(im))
    save('Store',im,v.rect(WALL)[3])
    if name!='Back':
        im=Image.new('RGBA',SIZE)
        result=board(v,ImageDraw.Draw(im))
        if result:
            sticker,position=result
            im.alpha_composite(sticker,position)
        save('Surfboard',im,v.point(-77,54)[1])
    shapes=[('StoreFootprint',WALL),('BoardFoot',(-83,51,-71,57))]
    for n,x in enumerate((-99,99)):
        plan=(x-3,63,x+3,69)
        l,t,r,b=v.rect(plan)
        im=Image.new('RGBA',SIZE)
        pen=ImageDraw.Draw(im)
        panel(pen,(l,t-66,r,b-2),CREAM,WOOD)
        pen.line((l+1,t-64,l+1,b-4),fill=LIGHT)
        panel(pen,(l-2,b-8,r+2,b-1),CREAM,WOOD,1)
        panel(pen,(l-1,t-65,r+1,t-61),CREAM,WOOD)
        save(f'Post{n+1}',im,b)
        shapes.append((f'Post{n+1}Foot',plan))
    im=Image.new('RGBA',SIZE)
    pen=ImageDraw.Draw(im)
    roof(v,pen)
    lobster(v,pen)
    save('RoofAndLobster',im,v.rect((-109,-55,109,73))[3])
    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,plan in shapes:
        l,t,r,b=v.rect(plan)
        scene.extend([f'[sub_resource type="RectangleShape2D" id="{label}"]',f'size = Vector2({r-l},{b-t})',''])
        nodes.extend([f'[node name="{label}" type="CollisionShape2D" parent="Walls"]',
                      f'position = Vector2({(l+r)/2-OX},{(t+b)/2-OY})',f'shape = SubResource("{label}")',''])
    atlas=Image.new('RGBA',(max(i.width for i in tiles),row))
    row=0
    for i in tiles:
        atlas.paste(i,(0,row))
        row+=i.height+2
    atlas.save(OUT/f'{name.lower()}.png')
    (OUT/f'SouvenirShop{name}.tscn').write_text('\n'.join(scene+nodes))


if __name__=='__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
