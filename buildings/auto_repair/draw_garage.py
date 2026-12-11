"""Draw the repair shop on the native pixel grid, then build the three Godot scenes."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette
import hue_auto
from surface_wear import workshop_wall, office_wall


ROOT = Path(__file__).resolve().parent
ORIGIN = (260, 265)
SIZE = (460, 420)
SHOP = (-82,-88,150,42)
OFFICE = (-153,-30,-82,42)
APR = (-157,-99,155,149)
BOOTH = (50,-187,128,-76)
MAIN_FLOOR = (-81,-85,149,42)
BOOTH_FLOOR = (51,-185,127,-85)
BAYS = [(-70,32),(44,137)]
EAVE = 110
RIDGE = 134
EDGE = '#635e53'
WALL = '#ebd5ad'
LIGHT = '#fff0ca'
BLUE = '#79959a'
DARK = '#465c60'
GLASS = '#789d9d'
SILL = '#bca68a'


class View:
    def __init__(self, name):
        self.name = name

    def point(self,x,y,z=0):
        if self.name in ('Side','West'):
            x,y=(y if self.name=='Side' else -y),-x
        elif self.name=='Back':
            x,y=-x,-y
        return ORIGIN[0]+x,ORIGIN[1]+round(y*.6)-round(z*.8)

    def rect(self,plan):
        x,y=self.point(*plan[:2])
        r,b=self.point(*plan[2:])
        return min(x,r),min(y,b),max(x,r),max(y,b)

    def polygon(self,d,points,color,edge=None):
        d.polygon([self.point(*p) for p in points],fill=color,outline=edge)

    def line(self,d,points,color,width=1):
        d.line([self.point(*p) for p in points],fill=color,width=width)


def panel(d,box,fill,outline=EDGE,radius=0):
    d.rounded_rectangle(box,radius,fill=fill,outline=outline)


def glazing(d,x,y,w,h,panes):
    panel(d,(x-1,y-1,x+w+1,y+h+2),WALL,SILL)
    panel(d,(x,y,x+w,y+h),GLASS,DARK)
    for i in range(panes):
        a=x+round(i*w/panes)
        if i:
            d.line((a,y+1,a,y+h-1),fill=DARK)
        d.line((a+3,y+h-4,a+10,y+h-11),fill='#b2c9b7',width=2)
    d.line((x-1,y+h+2,x+w+1,y+h+2),fill=LIGHT)


def masonry(d,x,t,r,b):
    panel(d,(x,t,r,b),WALL)
    for i,y in enumerate(range(b-13,t,-10)):
        d.line((x+1,y,r-1,y),fill='#dfc9a4')
        for a in range(x+12+(i%2)*14,r-1,29):
            d.line((a,y-8,a,y-1),fill='#dfc9a4')
    d.rectangle((x+1,b-11,r-1,b-1),fill=BLUE)
    d.line((x+1,b-12,r-1,b-12),fill='#adbaaa')


def office(v,d):
    x,t,r,b=v.rect(OFFICE)
    masonry(d,x,b-51,r,b)
    if v.name=='Front':
        glazing(d,x+5,b-37,37,23,2)
        hue_auto.counter(d,x+8,b)
        hue_auto.jamb(d,r-13,b)
    elif v.name in ('Side','West'):
        glazing(d,x+26,b-35,14,20,1)
        hue_auto.jamb(d,x+54,b)
        panel(d,(x+6,b-34,x+24,b-20),'#ccbc9f',EDGE,2)
        d.ellipse((x+8,b-32,x+18,b-22),fill='#938c7b')
        for yy in range(b-30,b-22,2):
            d.line((x+10,yy,x+16,yy),fill='#77766b')
        d.line((x+8,b-19,x+8,b-14,x+4,b-14),fill=EDGE)
    a,t,c,b=v.rect((-156,-33,-81,45))
    panel(d,(a,t-55,c,b-48),'#dbc6a4',EDGE,2)
    panel(d,(a+1,t-54,c-1,b-52),LIGHT,None,2)
    panel(d,(a+4,t-52,c-4,b-55),'#dfcbae',SILL,1)
    if v.name in ('Side','West'):
        # The sign hangs outside the metal eave, clear of the opening door.
        hue_auto.sign(d,(a+c)//2,b-52)


def roof(v,d):
    ridge=-23
    # Orient ridge, hems, seams and the two slopes as a single roof.
    ends=[-94,48] if v.name!='Back' else [48,-94]
    colors=('#afbaa4','#a3ae98')
    for y,col in zip(ends,colors):
        v.polygon(d,[(-87,y,EAVE),(155,y,EAVE),(155,ridge,RIDGE),(-87,ridge,RIDGE)],col,EDGE)
        # Small desaturated worn patches sit on the metal rather than the seams.
        for px,ratio in [(-51,.33),(76,.70)]:
            py=round(ridge+(y-ridge)*ratio)
            pz=round(RIDGE+(EAVE-RIDGE)*ratio)
            v.polygon(d,[(px,py,pz),(px+4,py,pz),(px+6,py+3,pz),(px+1,py+3,pz)],
                      '#bbbba1')
        for x in range(-79,154,12):
            v.line(d,[(x,y,EAVE),(x,ridge,RIDGE)],'#899785')
            v.line(d,[(x+1,y,EAVE),(x+1,ridge,RIDGE)],'#bac3ab')
        v.line(d,[(-87,y,EAVE),(155,y,EAVE)],'#606f64',3)
        v.line(d,[(-87,y,EAVE+2),(155,y,EAVE+2)],'#c7cdb3')
    v.line(d,[(-87,ridge,RIDGE),(155,ridge,RIDGE)],'#68776b',5)
    v.line(d,[(-87,ridge,RIDGE+2),(155,ridge,RIDGE+2)],'#c5ccb2',2)


def slab_outline(v, main, extension):
    left,back,right,front=main
    wing_left,wing_back,wing_right=extension
    points=[(left,back),(wing_left,back),(wing_left,wing_back),(wing_right,wing_back),
            (wing_right,back),(right,back),(right,front),(left,front)]
    # Keep the screen-space perimeter clockwise after mirroring the west storefront.
    if v.name=='West':
        points.reverse()
    return [v.point(x,y) for x,y in points]


def paint_floor(v,d):
    outline=slab_outline(v,MAIN_FLOOR,BOOTH_FLOOR[:3])
    d.polygon(outline,fill='#91887a',outline='#5d6057')
    for left,right,back in [(-70,32,-62),(53,125,-179)]:
        for side in (left+5,right-5):
            v.line(d,[(side,back),(side,34)],'#c7bda0',2)
        for y in range(back+12,30,31):
            v.line(d,[(left+9,y),(left+13,y)],'#7f7a6e')

    # Shallow wall caps at the open edges leave the full parked silhouette in view.
    for wall in [((51,-184),(51,-86)),((127,-184),(127,-86)),((-80,-85),(-80,42)),((149,-85),(149,42))]:
        v.line(d,[(*wall[0],3),(*wall[1],3)],'#59645e',3)
        v.line(d,[(*wall[0],5),(*wall[1],5)],'#b0af98')
    x,t,r,b=v.rect((32,-63,44,38))
    panel(d,(x,t,r,b),'#777b6f','#575d53',1)


def cutaway_wall(v,d,bounds,box,cans):
    wall_y=v.rect(bounds)[1]
    outline=slab_outline(v,MAIN_FLOOR,BOOTH_FLOOR[:3])
    # On a clockwise outline, only rightward horizontal edges have floor to their south.
    for (left,y),(right,end_y) in zip(outline,outline[1:]+outline[:1]):
        if y!=wall_y or y!=end_y or right<=left:
            continue
        wall_h=42
        panel(d,(left,y-wall_h,right,y),'#888d80','#555e57',1)
        d.rectangle((left+1,y-12,right-1,y-2),fill='#63716a')
        d.line((left+1,y-13,right-1,y-13),fill='#afae91')
        d.line((left+1,y-wall_h+2,right-1,y-wall_h+2),fill='#c3c5af')
        for post in range(left+4,right-2,32):
            d.line((post,y-wall_h+5,post,y-2),fill='#788173')
        for vent in range(left+9,right-20,50):
            panel(d,(vent,y-31,vent+17,y-22),'#6b7972','#515c55',1)
            for yy in (y-28,y-25):
                d.line((vent+3,yy,vent+14,yy),fill='#a6ad9c')
    x,t,r,b=v.rect(box)
    panel(d,(x,t-6,r,b),'#a88d71','#615c50',1)
    d.line((x+2,t-4,r-2,t-4),fill='#ccb394')
    left,right,depth=cans
    for x in range(left+5,right-4,14):
        cx,cy=v.point(x,depth,6)
        panel(d,(cx-2,cy-5,cx+2,cy),'#92a59a','#5c6d65',1)


def main_wall(v,d):
    cutaway_wall(v,d,MAIN_FLOOR,(-76,-86,41,-65),(-73,30,-72))


def booth_wall(v,d):
    cutaway_wall(v,d,BOOTH_FLOOR,(52,-184,126,-175),(56,117,-179))


def booth_roof(v,d):
    x,t,r,b=v.rect(BOOTH)
    # A low folded-metal extension joins the main roof over the rear of the booth.
    masonry(d,x,b-47,r,b)
    panel(d,(x-2,t-49,r+2,b-44),'#a6b09b','#677767',1)
    d.line((x-1,t-48,r+1,t-48),fill='#c7cbb2')
    for j in range(x+6,r,11):
        d.line((j,t-46,j,b-46),fill='#899782')
    d.line((x-1,b-44,r+1,b-44),fill='#607363',width=2)


def interior(v,d):
    if v.name!='Front':
        return
    _,_,_,b=v.rect(SHOP)
    for i,(left,right) in enumerate(BAYS):
        a,r=ORIGIN[0]+left,ORIGIN[0]+right
        d.rectangle((a,b-60,r,b),fill='#444949')
        d.rectangle((a+2,b-52,r-2,b-23),fill='#555855')
        d.rectangle((a,b-22,r,b),fill='#8a8174')
        d.rectangle((a,b-22,r,b-14),fill='#746e64')
        for j in (a+10,r-10):
            d.line((j,b-14,j,b-1),fill='#bcaf92',width=2)
        if i==0:
            panel(d,(a+26,b-49,a+61,b-34),'#545854','#3e4544')
            for j in (a+31,a+38,a+45,a+52):
                d.line((j,b-46,j,b-38),fill='#b1a58a')
                d.line((j-1,b-46,j+1,b-46),fill='#b1a58a')
            panel(d,(a+29,b-31,a+72,b-26),'#b89975',EDGE)
            for j in (a+31,a+69):
                d.line((j,b-25,j,b-17),fill='#3d4b49',width=2)
            for j in (a+11,a+26):
                d.ellipse((j,b-18,j+3,b-15),fill='#354345')
            panel(d,(a+8,b-34,a+30,b-18),'#b66954','#6d5147',1)
            for yy in (b-30,b-26,b-22):
                d.line((a+11,yy,a+27,yy),fill='#dfa57e')
            for j in (a+4,r-8):
                panel(d,(j,b-54,j+5,b-7),'#64899a','#3c5663')
                d.line((j+1,b-50,j+1,b-9),fill='#84a4ac')
                panel(d,(j-1,b-9,j+7,b-6),'#5c7480',DARK)
        else:
            panel(d,(a+12,b-44,r-12,b-34),'#697c73','#414c47')
            for j in (a+17,a+25,r-26,r-18):
                d.rectangle((j,b-48,j+5,b-41),fill='#a89c81')
            for j in (a+8,r-25):
                for yy in (b-25,b-20,b-15):
                    panel(d,(j,yy,j+15,yy+5),'#4c5251','#3d4544',2)


def shop(v,d):
    x,t,r,b=v.rect(SHOP)
    masonry(d,x,b-88,r,b)
    if v.name=='Front':
        for l,h in BAYS:
            a,c=ORIGIN[0]+l,ORIGIN[0]+h
            d.rectangle((a,b-58,c,b),fill=(0,0,0,0))
            for j in (a-2,c+1):
                d.line((j,b-57,j,b),fill=SILL,width=2)
            panel(d,(a-4,b-61,c+4,b-57),LIGHT,SILL,1)
        hue_auto.sign(d,(x+r)//2,b-70)
    elif v.name=='Back':
        for j in (x+20,r-68):
            glazing(d,j,b-66,47,14,2)
        q=x+96
        panel(d,(q,b-40,q+27,b-1),'#758e89',DARK)
        d.line((q+2,b-39,q+25,b-39),fill='#afbbac')
        d.line((q+20,b-18,q+24,b-18),fill=LIGHT,width=2)
        panel(d,(q-4,b-47,q+31,b-40),WALL,SILL,2)
        panel(d,(q+40,b-32,q+53,b-17),'#b9b7a2',EDGE,2)
        d.rectangle((q+43,b-29,q+50,b-26),fill=LIGHT)
        d.line((q+44,b-16,q+44,b-1),fill=EDGE,width=2)
        d.line((x+8,b-86,x+8,b-4,x+5,b-1),fill=EDGE,width=4)
        d.line((x+7,b-85,x+7,b-4),fill='#b8bdac')
    else:
        u,y=v.point(-82,-23,RIDGE)
        d.polygon([(x,b-87),(u,y),(r,b-87)],fill=WALL,outline=EDGE)
        panel(d,(u-11,b-83,u+11,b-72),WALL,SILL)
        for yy in (b-81,b-78,b-75):
            d.line((u-8,yy,u+8,yy),fill='#939783')
        glazing(d,x+31,b-63,54,16,3)
    roof(v,d)


def apron(v,d):
    x,t,r,b=v.rect(APR)
    if v.name=='West':
        # On both highway lots the eastern curb is 237 px west of the shop origin.
        curb=ORIGIN[0]-237
        top,bottom=ORIGIN[1]-82,ORIGIN[1]-26
        d.polygon([(curb,top-8),(curb+16,top),(x+6,top),(x+6,bottom),
                   (curb+16,bottom),(curb,bottom+8)],fill='#c4baa7',outline='#a69c89')
        for seam in range(curb+25,x,32):
            d.line((seam,top+1,seam,bottom-1),fill='#b3a997')
    left,back,right,_=BOOTH
    footing=slab_outline(v,APR,(left-6,back-7,right+6))
    d.polygon(footing,fill='#d1c6b1',outline='#a89e8e')
    for sx in (-81,38,150):
        v.line(d,[(sx,48),(sx,146)],'#b8af9e')
    for l,r in BAYS:
        for j in (l+7,r-7):
            v.line(d,[(j,48),(j,85)],'#eee0b4',2)
    # Slotted floor drain across the service apron.
    x,t,r,b=v.rect((-55,112,10,117))
    panel(d,(x,t,r,b),'#8b9084','#97998b')
    for a in range(x+2,r,4):
        d.line((a,t+1,a,b-1),fill='#68756d')


def shadow(v,d):
    for box,dx,dy in [(SHOP,18,12),(BOOTH,9,6),(OFFICE,11,8)]:
        x,t,r,b=v.rect(box)
        d.polygon([(x,t),(r,t),(r+dx,t+dy),(r+dx,b+dy),(x+dx,b+dy),(x,b)],fill=(73,64,65,43))


def shutter():
    im=Image.new('RGBA',(94,58))
    d=ImageDraw.Draw(im)
    panel(d,(0,0,93,57),'#9ba9a8',DARK)
    for y in range(1,55,5):
        d.line((1,y,92,y),fill='#c1c9bc')
        d.line((1,y+3,92,y+3),fill='#7c8e91')
    d.rectangle((1,54,92,56),fill='#77898a')
    panel(d,(41,49,53,53),'#d4c6a6',DARK,1)
    # A replaced slat and two bent ribs remain attached to the moving door.
    d.rectangle((1,36,92,39),fill='#aab3ae')
    d.line((1,36,92,36),fill='#c5cabf')
    for y in (44,49):
        d.rectangle((14,y-1,35,y+1),fill='#9ba9a8')
        d.line([(13,y),(19,y),(23,y+2),(29,y+2),(34,y),(38,y)],fill='#7c8e91')
        d.line([(17,y-1),(22,y+1),(29,y+1),(33,y-1)],fill='#c1c9bc')
    d.line([(2,55),(9,55),(12,54),(14,54)],fill='#9c7c67')
    d.line((7,56,12,56), fill='#88715f')
    im.save(ROOT/'shutter.png')


def build(name):
    v=View(name)
    resources=['[gd_scene format=3]','',
               f'[ext_resource type="Texture2D" path="res://buildings/auto_repair/{name.lower()}.png" id="atlas"]',
               '[ext_resource type="Script" path="res://buildings/auto_repair/paint_bay.gd" id="roller"]']
    if name in ('Front','Side','West'):
        resources.append('[ext_resource type="PackedScene" path="res://buildings/auto_repair/entrance/HueDoor.tscn" id="entry"]')
    if name=='Front':
        resources.append('[ext_resource type="Texture2D" path="res://buildings/auto_repair/shutter.png" id="slats"]')
    if name=='Front':
        resources.append('[ext_resource type="Texture2D" path="res://vegetation/bougainvillea/lintel.png" id="vine"]')
    resources.append('')
    nodes=[f'[node name="AutoRepair{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    pieces=[('Apron',apron,0,-2),('Shadow',shadow,0,-1),('Workshop',shop,v.rect(SHOP)[3]-ORIGIN[1],0),
            ('Office',office,v.rect(OFFICE)[3]-ORIGIN[1],0)]
    if name=='Front':
        pieces.insert(2,('Interior',interior,v.rect(SHOP)[1]-ORIGIN[1],0))
    # Keep the slab beneath the vehicle shadows. Each cutaway wall sorts at its own foot.
    main_depth=v.rect(MAIN_FLOOR)[1]-ORIGIN[1]
    booth_depth=v.rect(BOOTH_FLOOR)[1]-ORIGIN[1]
    pieces += [('BayFloor',paint_floor,min(main_depth,booth_depth),-1),
               ('BayWall',main_wall,main_depth,0),('BoothWall',booth_wall,booth_depth,0),
               ('BoothRoof',booth_roof,v.rect(BOOTH)[3]-ORIGIN[1],0)]
    strips=[]
    row=0
    for label,paint,depth,z in pieces:
        im=Image.new('RGBA',SIZE)
        paint(v,ImageDraw.Draw(im))
        if label in ("Workshop", "Office"):
            ink_silhouette(im, EDGE, {DARK: (BLUE, GLASS)})
        if name == "Front" and label == "Workshop":
            workshop_wall(im, ORIGIN)
        if name == "Front" and label == "Office":
            office_wall(im, ORIGIN)
        crop=im.getbbox()
        assert crop and 0<crop[0]<crop[2]<SIZE[0] and 0<crop[1]<crop[3]<SIZE[1]
        tile=im.crop(crop)
        strips.append(tile)
        nodes.append(f'[node name="{label}" type="Sprite2D" parent="."]')
        if label in ('BayWall','BoothWall'):
            nodes.append('visible = false')
        nodes += [f'position = Vector2(0,{depth})',
                  f'z_index = {z}','centered = false',f'offset = Vector2({crop[0]-ORIGIN[0]},{crop[1]-ORIGIN[1]-depth})',
                  'texture = ExtResource("atlas")','region_enabled = true',f'region_rect = Rect2(0,{row},{tile.width},{tile.height})','']
        row+=tile.height+2
    atlas=Image.new('RGBA',(max(tile.width for tile in strips),row))
    row=0
    for tile in strips:
        atlas.paste(tile,(0,row))
        row+=tile.height+2
    atlas.save(ROOT/f'{name.lower()}.png')

    def shape(label,plan,parent,origin,kind='CollisionShape2D'):
        x,t,r,b=v.rect(plan)
        resources.extend([f'[sub_resource type="RectangleShape2D" id="{label}"]',f'size = Vector2({r-x},{b-t})',''])
        nodes.extend([f'[node name="{label}" type="{kind}" parent="{parent}"]',
                      f'position = Vector2({(x+r)/2-origin[0]},{(t+b)/2-origin[1]})',f'shape = SubResource("{label}")',''])

    nodes.extend(['[node name="Walls" type="StaticBody2D" parent="."]',''])
    for label,box in [('OfficeWall',OFFICE),('RearBench',(-82,-88,51,-63)),('BoothBack',(51,-187,129,-180)),
                      ('BoothLeft',(48,-180,53,-63)),('BoothRight',(125,-180,131,-63)),
                      ('RearCorner',(125,-88,150,-63)),('WestWall',(-82,-63,-70,42)),
                      ('Divider',(32,-63,44,42)),('EastWall',(137,-63,150,42)),
                      ('LeftLift',(-67,4,-61,11)),('RightLift',(24,4,30,11))]:
        shape(label,box,'Walls',ORIGIN)
    if name in ('Front','Side','West'):
        door_x,door_y={'Front':(-95,26),'Side':(24,93),'West':(12,93)}[name]
        nodes.extend(['[node name="HueEntrance" parent="." instance=ExtResource("entry")]',
                      f'position = Vector2({door_x},{door_y})',''])
    door_pos=v.point(90,42)
    ox,oy=door_pos
    a,t,c,b=v.rect((24,-68,157,260))
    nodes.extend(['[node name="RollerDoor" type="StaticBody2D" parent="."]',
                  f'position = Vector2({ox-ORIGIN[0]},{oy-ORIGIN[1]})','script = ExtResource("roller")',
                  f'approach = Rect2({a-ox},{t-oy},{c-a},{b-t})'])
    for prop,span in [('paint_bay',(44,-64,137,38)),('deep_bay',(52,-180,126,-62)),('open_bay',(-70,-63,32,34))]:
        left,top,right,bottom=v.rect(span)
        nodes.append(f'{prop} = Rect2({left-ox},{top-oy},{right-left},{bottom-top})')
    if name in ('Side','West'):
        nodes.append(f"side_edge = {1 if name=='Side' else -1}")
    nodes.append('')
    shape('Barrier',(44,38,137,46),'RollerDoor',door_pos)
    if name=='Front':
        nodes.extend(['[node name="Slats" type="Sprite2D" parent="RollerDoor"]','texture = ExtResource("slats")',
                      'centered = false','offset = Vector2(-46,-57)','region_enabled = true','region_rect = Rect2(0,0,94,58)',''])
    nodes.extend(['[node name="Threshold" type="Area2D" parent="RollerDoor"]','collision_layer = 0','collision_mask = 3','monitorable = false',''])
    shape('Clearance',(44,32,137,52),'RollerDoor/Threshold',door_pos)
    if name=='Front':
        nodes.extend(['[node name="LintelVine" type="Sprite2D" parent="."]','position = Vector2(-81, 27)',
                      'centered = false','offset = Vector2(-37, -50)','texture = ExtResource("vine")',''])
    (ROOT/f'AutoRepair{name}.tscn').write_text('\n'.join(resources+nodes))


if __name__=='__main__':
    hue_auto.draw_leaf()
    shutter()
    for direction in ('Front','Back','Side','West'):
        build(direction)
