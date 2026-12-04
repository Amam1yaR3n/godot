"""Draw the motel directly at game resolution. Run with Python and Pillow."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette


OUT = Path(__file__).resolve().parent
ORIGIN = (208, 252)
SIZE = (426, 388)
ROOMS = (-164, -98, 164, -14)
OFFICE = (-164, -14, -99, 110)
DECK = (-164, -14, 164, 17)
STAIR = (65, 16, 164, 79)
STAIR_PLAN = [(65,54),(143,18),(143,16),(164,16),(164,43),(143,43),(65,79)]
HEIGHT = 130
LEVEL = 65
EDGE = '#706457'
CREAM = '#ead7b7'
LIGHT = '#fff0cf'
LIP = '#bfa58d'
PINK = '#e3b29c'
SALMON = '#d79b88'
ROSE = '#b98170'
GREEN = '#648b80'
DEEP = '#435f59'
MINT = '#abc2ac'
GLASS = '#719891'
GLINT = '#aac4b2'


class View:
    def __init__(self, name):
        self.name = name

    def point(self, x, y, z=0):
        if self.name == 'Back':
            x, y = -x, -y
        elif self.name == 'Side':
            x, y = -y, x
        return ORIGIN[0]+x, ORIGIN[1]+round(.6*y)-round(.8*z)

    def rect(self, plan, z=0):
        x,t,r,b = plan
        x,t = self.point(x,t,z)
        r,b = self.point(r,b,z)
        return min(x,r), min(t,b), max(x,r), max(t,b)

    def stroke(self, d, points, color, width=1):
        d.line([self.point(*p) for p in points],fill=color,width=width)


def panel(d, box, color, outline=EDGE, radius=0):
    d.rounded_rectangle(box,radius,fill=color,outline=outline)


def cornice(d, box, mint=False):
    x,t,r,b = box
    panel(d,box,GREEN if mint else CREAM,radius=3)
    panel(d,(x+1,t+1,r-1,b-4),MINT if mint else LIGHT,None,3)
    panel(d,(x+4,t+3,r-4,b-7),'#b8cbb5' if mint else '#e1d1b6',
          '#93ab97' if mint else '#cbb89f',2)
    d.line((x+5,b-5,r-5,b-5),fill='#dbe6c8' if mint else '#fff4d6')
    d.line((x+2,b-1,r-2,b-1),fill='#729486' if mint else LIP)


def window(d,x,y,w,h,curtain,office=False):
    panel(d,(x-1,y-1,x+w+1,y+h+2),CREAM,LIP,2)
    panel(d,(x,y,x+w,y+h),GLASS,DEEP,2)
    # Pulled curtains and short stepped reflections vary from room to room.
    for side,amount in ((0,curtain),(1,max(2,curtain-3))):
        a=x+w-1 if side else x+1
        drift=-1 if side else 1
        d.polygon([(a,y+1),(a+drift*amount,y+1),(a+drift*(amount//2),y+h//2),
                   (a+drift*(amount-1),y+h-1),(a,y+h-1)],fill='#94ad9f')
    d.line((x+w-12,y+8,x+w-7,y+3),fill=GLINT,width=2)
    if office:
        d.rectangle((x+4,y+h-5,x+w-4,y+h-2),fill='#bb9e80')
        d.rectangle((x+w//2+3,y+h-11,x+w//2+8,y+h-6),fill=CREAM)
    d.line((x+w//2,y+1,x+w//2,y+h-1),fill=DEEP)
    d.line((x,y+h+2,x+w,y+h+2),fill=LIGHT)


def door(d,x,b,w=18,glass=False):
    panel(d,(x-2,b-37,x+w+2,b),CREAM,LIP)
    panel(d,(x,b-36,x+w,b),GREEN,DEEP)
    d.line((x+1,b-35,x+w-1,b-35),fill='#92aa98')
    if glass:
        panel(d,(x+2,b-33,x+w-2,b-10),GLASS,DEEP)
        d.line((x+5,b-20,x+10,b-26),fill=GLINT,width=2)
    else:
        panel(d,(x+5,b-28,x+w-5,b-24),CREAM,'#7e8e7d',1)
        d.line((x+7,b-26,x+8,b-26),fill='#9a8e79')
        d.line((x+3,b-6,x+w-3,b-6),fill='#5c8176')
    d.rectangle((x+w-4,b-17,x+w-3,b-15),fill='#e7c68b')


def room_block(v,d):
    x,t,r,b=v.rect(ROOMS)
    h=round(HEIGHT*.8)
    panel(d,(x,t-h,r,b),PINK)
    d.rectangle((x+1,b-53,r-1,b-50),fill=CREAM)
    d.rectangle((x+1,b-4,r-1,b-1),fill=CREAM)
    if v.name=='Front':
        for floor in (0,1):
            sill=b-floor*52
            d.rectangle((x+1,sill-50,r-1,sill-44),fill='#ca9a87')
            for i in range(4):
                start=x+i*82+7
                window(d,start,sill-35,31,21,(4,9,6,3)[(i+floor)%4])
                door(d,start+47,sill-1)
                panel(d,(start+38,sill-34,start+42,sill-27),LIGHT,'#a18571',2)
    elif v.name=='Back':
        d.rectangle((x+1,b-101,r-1,b-55),fill='#ebccb0')
        for i in range(4):
            a=x+i*82+19
            for sill in (b-23,b-74):
                panel(d,(a-1,sill-14,a+22,sill+1),CREAM,LIP,1)
                panel(d,(a+1,sill-12,a+20,sill-2),GREEN,DEEP)
                for yy in range(sill-10,sill-2,3):
                    d.line((a+2,yy,a+19,yy),fill=MINT)
                d.line((a-2,sill+1,a+23,sill+1),fill=LIGHT)
        for j in (71,235):
            door(d,x+j,b-1)
        for j in (6,157,319):
            panel(d,(x+j,b-102,x+j+3,b-2),CREAM,LIP)
            for dy in (12,72):
                d.line((x+j-1,b-dy,x+j+4,b-dy),fill=EDGE)
        panel(d,(x+293,b-27,x+308,b-12),'#c0b39d',EDGE,1)
        d.line((x+300,b-26,x+300,b-13),fill=LIP)
        for a in (296,305):
            d.line((x+a,b-12,x+a,b-3),fill=EDGE)
    else:
        for sill in (b-19,b-71):
            a=(x+r)//2-17
            panel(d,(a-2,sill-17,a+34,sill+2),CREAM,LIP)
            for i in range(4):
                for j in range(2):
                    u=a+i*8
                    y=sill-15+j*8
                    for xx,yy in ((1,1),(5,1),(1,5),(5,5)):
                        d.rectangle((u+xx,y+yy,u+xx+1,y+yy+1),fill='#9c8973')
                    d.point((u+3,y+3),fill=LIGHT)
            d.line((a-3,sill+2,a+35,sill+2),fill=LIGHT)
    rx,rt,rr,rb=v.rect((-167,-101,167,-10),HEIGHT)
    cornice(d,(rx,rt-3,rr,rb+4))
    for sx in (-68,56):
        v.stroke(d,[(sx,-95,HEIGHT),(sx,-20,HEIGHT)],'#d6c6ac')
    # Single rooftop condenser with fan grille.
    a,t,c,b=v.rect((-140,-81,-112,-59),HEIGHT+4)
    panel(d,(a+3,t+1,c+5,b+2),'#baa88f',None,2)
    panel(d,(a,t-8,c,b),'#c6b8a0',EDGE,2)
    panel(d,(a,t-9,c,b-8),'#eadcc3',EDGE,2)
    mid=(a+c)//2
    d.ellipse((mid-6,t-7,mid+6,b-10),fill='#b6ac96',outline='#9d9381')
    for yy in range(t-5,b-10,2):
        d.line((mid-3,yy,mid+3,yy),fill='#948d7d')
    for yy in (b-6,b-4,b-2):
        d.line((a+3,yy,c-4,yy),fill='#807768')


GLYPHS = {
    'M': ('10001','11011','10101','10001','10001','10001','10001'),
    'O': ('01110','10001','10001','10001','10001','10001','01110'),
    'T': ('11111','00100','00100','00100','00100','00100','00100'),
    'E': ('11111','10000','10000','11110','10000','10000','11111'),
    'L': ('10000','10000','10000','10000','10000','10000','11111'),
}


def office(v,d):
    x,t,r,b=v.rect(OFFICE)
    panel(d,(x,t-49,r,b),PINK)
    d.rectangle((x+1,b-5,r-1,b-1),fill=CREAM)
    if v.name=='Front':
        window(d,x+4,b-36,35,24,5,True)
        door(d,r-20,b-1,16,True)
    elif v.name=='Side':
        window(d,x+8,b-35,38,24,6,True)
        door(d,x+55,b-1,19,True)
        window(d,x+88,b-35,24,18,3)
    else:
        window(d,x+15,b-35,23,15,4)
    a,t,c,b=v.rect((-168,-14,-95,114),63)
    cornice(d,(a,t-2,c,b+4),True)
    for sy in (18,52,86):
        v.stroke(d,[(-163,sy,64),(-102,sy,64)],'#98b49f')
    # Two brackets mount the sign to the reception roof edge.
    for z in (58,80):
        v.stroke(d,[(-172,89,z),(-163,89,z)],EDGE,3)
    # The brackets follow the roof. The enamel face stays square to the camera.
    x,b=v.point(-178,89,42)
    x-=11
    b+=2
    r,t=x+22,b-63
    panel(d,(x,t,r,b),'#ae7267',EDGE,3)
    panel(d,(x+1,t+1,r-1,b-2),'#d78271','#bf7565',2)
    d.line((x+2,t+3,x+2,b-4),fill='#e99b83')
    for row,letter in enumerate('MOTEL'):
        for yy,bits in enumerate(GLYPHS[letter]):
            for xx,bit in enumerate(bits):
                if bit=='1':
                    d.rectangle((x+6+2*xx,t+6+row*10+yy,
                                 x+7+2*xx,t+6+row*10+yy),fill=LIGHT)


def rail(v,d,start,end,z,rise=0):
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    sections=max(1,round(max(abs(dx),abs(dy))/11))
    for i in range(sections+1):
        u=i/sections
        a,b=round(x+dx*u),round(y+dy*u)
        level=round(z+rise*u)
        v.stroke(d,[(a,b,level),(a,b,level+17)],DEEP,2)
    for offset,color,width in [(16,DEEP,3),(18,MINT,1),(2,GREEN,1)]:
        v.stroke(d,[(x,y,z+offset),(end[0],end[1],z+rise+offset)],color,width)


def balcony(v,d):
    x,t,r,b=v.rect(DECK,LEVEL)
    panel(d,(x,t,r,b+4),CREAM,EDGE)
    d.rectangle((x+1,t+1,r-1,b-1),fill='#ddc9aa')
    d.line((x+1,b,r-1,b),fill=LIGHT)
    # Leave the stair landing open on the east end.
    rail(v,d,(-163,17),(140,17),LEVEL)
    rail(v,d,(-163,-13),(-163,17),LEVEL)
    for a in (-161,-82,0,82,161):
        u,top=v.point(a,-13,126)
        _,base=v.point(a,-13,65)
        panel(d,(u-1,top,u+2,base),CREAM,LIP)


def stairs(v,d):
    # Narrow landings and open strings leave daylight beneath the flight.
    for a in (143,160):
        u,t=v.point(a,39,63)
        _,b=v.point(a,39)
        panel(d,(u-2,t,u+2,b),GREEN,DEEP)
    for y in (18,42):
        v.stroke(d,[(65,y+36,1),(143,y,62)],DEEP,5)
    rail(v,d,(65,54),(143,18),4,61)
    outer_edge=[]
    for i in range(13):
        a=65+6*i
        y=18+round(36*(13-i)/13)
        next_y=18+round(36*(12-i)/13)
        z=5+i*5
        points=[(a,y,z),(a+6,next_y,z),(a+6,next_y+25,z),(a,y+25,z)]
        outer_edge.extend([v.point(a,y+25,z),v.point(a+6,next_y+25,z)])
        # Each tread has a vertical riser and a warm front nosing.
        riser=[(a,y,z-5),(a,y+25,z-5),(a,y+25,z),(a,y,z)]
        d.polygon([v.point(*p) for p in riser],fill='#b7a18c')

        d.polygon([v.point(*p) for p in points],fill=CREAM,outline=LIP)
        v.stroke(d,[(a,y,z),(a,y+25,z)],LIGHT)
        v.stroke(d,[(a,y+25,z-2),(a+6,next_y+25,z-2)],LIP,2)
    if v.name=='Front':
        cheek=outer_edge+[v.point(143,43,55),v.point(65,79,0)]
        d.polygon(cheek,fill='#c7b095',outline=EDGE)
        d.line(outer_edge,fill=LIGHT)
    x,t,r,b=v.rect((143,16,164,43),LEVEL)
    panel(d,(x,t,r,b+4),CREAM,EDGE)
    d.line((x+1,t+1,r-1,t+1),fill=LIGHT)
    rail(v,d,(65,79),(143,43),4,61)
    rail(v,d,(143,43),(164,43),65)
    rail(v,d,(164,17),(164,43),65)


def parking(v,d):
    x,t,r,b=v.rect((-164,-14,166,153))
    panel(d,(x,t,r,b),'#afb2aa','#989f98',3)
    panel(d,(x+2,t+2,r-2,b-2),'#b7b9ae',None,2)
    for a in (-96,-44,8,60):
        v.stroke(d,[(a,41),(a,131)],'#e8ddbf',2)
    # The middle strip connects the accessible bay to the gallery at its head.
    for start in range(12,132,16):
        left=max(-43,-43+(42-start)*1.15)
        right=min(7,-43+(131-start)*1.15)
        if left<right:
            v.stroke(d,[(left,start+(left+43)/1.15),(right,start+(right+43)/1.15)],'#e8ddbf',2)
    for a in (-94,109):
        v.stroke(d,[(a,137),(a,143)],'#b1b3a9')


def shadow(v,d):
    for plan,dx,dy in ((ROOMS,24,17),(OFFICE,13,9),(DECK,10,8)):
        x,t,r,b=v.rect(plan)
        d.polygon([(x,t),(r,t),(r+dx,t+dy),(r+dx,b+dy),(x+dx,b+dy),(x,b)],
                  fill=(70,59,65,49))


def build(name):
    v=View(name)
    # Split the L and the posts so a ground-level actor can cross the courtyard.
    parts=[('Parking',None,parking,-2),('Shadow',None,shadow,-1),
           ('GuestRooms',ROOMS,room_block,0),('Reception',OFFICE,office,0),
           ('Gallery',DECK,balcony,0),('Stairs',STAIR,stairs,0)]
    for i,a in enumerate((-82,0,82,161)):
        plan=(a-2,11,a+2,16)
        def column(view,d,plan=plan):
            x,t,r,b=view.rect(plan)
            panel(d,(x,t-51,r,b),CREAM,LIP)
            panel(d,(x-1,b-4,r+1,b),CREAM,LIP)
        parts.append((f'Post{i+1}',plan,column,0))
    images=[]
    for label,plan,fn,z in parts:
        im=Image.new('RGBA',SIZE)
        fn(v,ImageDraw.Draw(im))
        if z == 0:
            ink_silhouette(im, EDGE, {DEEP: (GREEN, MINT, GLASS), "#8c6153": (PINK, SALMON, ROSE)})
        crop=im.getbbox()
        assert crop and crop[0]>0 and crop[1]>0 and crop[2]<SIZE[0] and crop[3]<SIZE[1]
        images.append((label,plan,im.crop(crop),crop[0]-ORIGIN[0],crop[1]-ORIGIN[1],z))

    atlas=Image.new('RGBA',(max(im.width for _,_,im,*_ in images),
                            sum(im.height+2 for _,_,im,*_ in images)))
    resources=['[gd_scene format=3]','',
               f'[ext_resource type="Texture2D" path="res://buildings/motel/{name.lower()}.png" id="atlas"]','']
    for prop in ('WheelStop','AccessibleParkingSign','BikeRack'):
        resources += [f'[ext_resource type="PackedScene" path="res://street_props/parking/{prop}.tscn" id="{prop}"]']
    resources.append('')
    nodes=[f'[node name="Motel{name}" type="Node2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2','']
    row=0
    for label,plan,im,left,top,z in images:
        atlas.paste(im,(0,row))
        depth=0
        if plan:
            x,t,r,b=v.rect(plan)
            depth=b-ORIGIN[1]
        solid=plan is not None and label!='Gallery'
        if solid and label!='Stairs':
            resources += [f'[sub_resource type="RectangleShape2D" id="{label}Shape"]',
                          f'size = Vector2({r-x}, {b-t})','']
        kind='StaticBody2D' if solid else 'Node2D'
        nodes += [f'[node name="{label}" type="{kind}" parent="."]',f'position = Vector2(0, {depth})']
        if z:
            nodes.append(f'z_index = {z}')
        if label=='Stairs':
            points=[v.point(x,y) for x,y in STAIR_PLAN]
            coordinates=', '.join(f'{x-ORIGIN[0]}, {y-ORIGIN[1]-depth}' for x,y in points)
            nodes += ['',f'[node name="Footprint" type="CollisionPolygon2D" parent="{label}"]',
                      f'polygon = PackedVector2Array({coordinates})']
        elif solid:
            nodes += ['',f'[node name="Footprint" type="CollisionShape2D" parent="{label}"]',
                      f'position = Vector2({(x+r)/2-ORIGIN[0]}, {(t-b)/2})',f'shape = SubResource("{label}Shape")']
        nodes += ['',f'[node name="Art" type="Sprite2D" parent="{label}"]','centered = false',
                  f'offset = Vector2({left}, {top-depth})','texture = ExtResource("atlas")',
                  'region_enabled = true',f'region_rect = Rect2(0, {row}, {im.width}, {im.height})','']
        row+=im.height+2
    facing={'Front':0,'Back':1,'Side':2}[name]
    for label,prop,x,y in [('AccessibleStop','WheelStop',-70,46),('GuestStop','WheelStop',34,46),
                           ('AccessibleSign','AccessibleParkingSign',-70,28),('GuestBikeRack','BikeRack',119,113)]:
        px,py=v.point(x,y)
        nodes += [f'[node name="{label}" parent="." instance=ExtResource("{prop}")]',
                  f'position = Vector2({px-ORIGIN[0]}, {py-ORIGIN[1]})','z_index = 0',f'facing = {facing}','']
    atlas.save(OUT/f'{name.lower()}.png')
    (OUT/f'Motel{name}.tscn').write_text('\n'.join(resources+nodes))


if __name__ == '__main__':
    for direction in ('Front','Back','Side'):
        build(direction)
