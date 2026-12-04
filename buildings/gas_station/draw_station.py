"""Native-size station artwork and matching Godot scenes. Run with Python and Pillow."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette


OUT = Path(__file__).resolve().parent
ORIGIN = (192, 184)
CANVAS = (384, 312)
# Footprints in plan units. Screen depth is 3/5, vertical height is 4/5.
SHOP = (-145, -110, 39, -10)
CANOPY = (-57, 56, 143, 119)
ISLANDS = [(-51, 74, -13, 98), (99, 74, 137, 98)]

INK = '#695f54'
CREAM = '#ebd7b7'
IVORY = '#fff0d2'
SAND = '#c5ad92'
ROOF = '#dfceb2'
TEAL = '#426b65'
DARK = '#354f4d'
MINT = '#9eb8a2'
CORAL = '#d98672'
PEACH = '#efad8c'
GLASS = '#709995'
PALE = '#afd1bc'


def oriented(x, y, direction):
    if direction == 'Front':
        return x, y
    if direction == 'Back':
        return -x, -y
    return y, -x


def bounds(plan, direction):
    a, b = oriented(*plan[:2], direction)
    c, d = oriented(*plan[2:], direction)
    return min(a, c), round(min(b, d)*.6), max(a, c), round(max(b, d)*.6)


def face(draw, box, fill, edge=INK, radius=0):
    draw.rounded_rectangle(box, radius, fill=fill, outline=edge)


def roof_rim(draw, box):
    x,t,r,b = box
    face(draw, box, CREAM, radius=3)
    face(draw, (x+2,t+1,r-2,b-4), IVORY, None, 2)
    face(draw, (x+4,t+3,r-4,b-7), ROOF, SAND, 2)
    draw.line((x+6,t+4,r-6,t+4), fill='#bca990')
    draw.line((x+4,b-5,r-4,b-5), fill='#fff4d9')
    draw.line((x+3,b-1,r-3,b-1), fill='#b49b82')


def glazing(draw, x,t,r,b, panels, display=False):
    face(draw,(x,t,r,b),TEAL,DARK)
    draw.rectangle((x+2,t+2,r-2,b-2),fill=GLASS)
    panel = (r-x-2)/panels
    for i in range(panels):
        l = round(x+1+i*panel)
        end = round(x+1+(i+1)*panel)-1
        draw.line((l+1,t+2,end,t+2),fill='#597e78')
        draw.polygon([(end-7,t+3),(end-3,t+3),(l+6,t+12),(l+2,t+12)],fill='#97bcb0')
        if i:
            draw.line((l,t+1,l,b-1),fill=DARK)
        if display:
            # A few silhouettes on the interior shelf, kept below the reflection.
            for j, color in enumerate(('#ceab84','#d49178','#b4b99e')):
                left=l+3+j*5
                draw.rectangle((left,b-7-(j%2)*2,left+3,b-4),fill=color)
            draw.line((l+1,b-3,end,b-3),fill=TEAL)
    draw.rectangle((x-1,b,r+1,b+2),fill='#749182')


def shop_art(draw, direction):
    x,t,r,b = screen(SHOP,direction)
    # Raised sill, muted green kick plate and afternoon shadow under the cornice.
    face(draw,(x-1,t-51,r+1,b),CREAM)
    draw.rectangle((x+1,b-7,r-1,b-2),fill='#91a38b')
    draw.line((x+1,b-8,r-1,b-8),fill='#b9c1a7')
    draw.rectangle((x+1,b-50,r-1,b-44),fill='#d7bfa0')
    if direction == 'Front':
        glazing(draw,x+9,b-39,x+51,b-15,2,True)
        glazing(draw,x+97,b-40,r-8,b-15,4,True)
        face(draw,(x+58,b-39,x+88,b),TEAL,DARK)
        face(draw,(x+61,b-37,x+85,b-2),'#4c594c',DARK)
        face(draw,(x+62,b-24,x+84,b-19),'#a58c6d','#706953')
        for dx,colour in ((64,'#ca9072'),(69,CREAM),(77,'#9eae92')):
            draw.rectangle((x+dx,b-29,x+dx+3,b-25),fill=colour)
        draw.line((x+57,b,x+89,b), fill=SAND,width=2)
        # Sloped canvas panels, alternating scallops and a cast shade.
        l=x+4
        draw.rectangle((l+1,b-40,l+90,b-36),fill='#b69c83')
        for i in range(9):
            a=l+i*10
            face(draw,(a,b-52,a+10,b-39),PEACH if i%2==0 else IVORY,None)
            face(draw,(a,b-42,a+10,b-38),CORAL if i%2==0 else '#e2c6a2',None,2)
        draw.line((l,b-52,l+90,b-52),fill=INK)
        draw.line((l,b-42,l+90,b-42),fill='#c19a7f')
    elif direction == 'Back':
        cx=(x+r)//2
        face(draw,(cx-19,b-36,cx+17,b-1),'#82988a')
        draw.line((cx-1,b-35,cx-1,b-2),fill=TEAL)
        for j in (-5,3):
            draw.line((cx+j,b-20,cx+j,b-15),fill=IVORY)
        face(draw,(cx-23,b-43,cx+21,b-36),CREAM,INK,2)
        draw.line((cx-20,b-42,cx+18,b-42),fill=IVORY)
        face(draw,(r-40,b-39,r-16,b-25),SAND)
        for j in range(3):
            draw.line((r-37,b-36+3*j,r-19,b-36+3*j),fill=INK)
        for j in (24,27):
            draw.line((r-j,b-13,r-j,b-2),fill=INK)
        face(draw,(r-31,b-21,r-21,b-11),'#aba99a',INK,1)
        draw.rectangle((r-28,b-18,r-25,b-16),fill=IVORY)
    else:
        glazing(draw,x+19,b-39,r-11,b-25,3)
        face(draw,(x+7,b-49,x+10,b-3),SAND)
        for yy in (b-36,b-12):
            draw.line((x+6,yy,x+11,yy),fill=INK)
        draw.polygon([(r,b-53),(r+8,b-45),(r+8,b-39),(r,b-40)],fill=CORAL,outline=INK)
    roof_rim(draw,(x-3,t-59,r+3,b-49))
    # Shallow standing seams follow the same roof axis after a quarter turn.
    for seam_x in (-86,-28):
        x1,y1,x2,y2=screen((seam_x,-104,seam_x,-17),direction)
        draw.line((x1,y1-57,x2,y2-57),fill='#d3c1a6')
    # Roof service unit and its insulated conduit rotate with the shop footprint.
    a,h,c,k = screen((2,-97,29,-76),direction)
    h-=60
    k-=60
    draw.rounded_rectangle((a+3,h+3,c+5,k+3),2,fill='#bbaa90')
    draw.line((c,k-3,c+7,k-3,c+7,k+3),fill='#a59786',width=2)
    face(draw,(a,h-8,c,k),'#c3b5a1',radius=2)
    face(draw,(a,h-9,c,k-8),'#e7d9c1',INK,2)
    draw.line((a+3,h-8,c-3,h-8),fill=IVORY)
    mid=(a+c)//2
    draw.ellipse((mid-5,h-7,mid+5,k-10),fill='#b0a491',outline='#968b7b')
    draw.line((mid-3,h-5,mid+3,h-5),fill='#d8c9b2')
    draw.line((mid-2,k-12,mid+2,k-12),fill='#8b8475')
    for yy in (k-6,k-4,k-2):
        draw.line((a+3,yy,c-5,yy),fill='#786f62')

    if direction == 'Front':
        # A separate enamel sign above the striped awning remains visible past the pump canopy.
        cx, cy = x+69, b-64
        for dx in (-24,21):
            face(draw,(cx+dx,cy+7,cx+dx+3,cy+15),'#9e9781',INK)
        face(draw,(cx-47,cy-11,cx+47,cy+9),'#ae8063','#61594d',4)
        face(draw,(cx-46,cy-12,cx+46,cy+7),'#385e56',DARK,3)
        draw.arc((cx-40,cy-7,cx-26,cy+7),180,360,fill='#f1bd78',width=3)
        for dx,dy in ((0,1),(2,4)):
            draw.line((cx-40+dx,cy+dy,cx-26-dx,cy+dy),fill=PEACH,width=2)
        glyphs = {'S':(7,4,7,1,7), 'U':(5,5,5,5,7), 'N':(9,13,11,9,9),
                  'T':(7,2,2,2,2), 'O':(7,5,5,5,7), 'P':(6,5,6,4,4)}
        left = cx-21
        for letter in 'SUNSTOP':
            width = 4 if letter=='N' else 3
            for row,bits in enumerate(glyphs[letter]):
                for col in range(width):
                    if bits & (1 << (width-col-1)):
                        px,py=left+col*2,cy-7+row*2
                        draw.rectangle((px,py,px+1,py+1),fill='#ffeaca')
            left += width*2+2


def store_door():
    from math import cos, radians, sin
    atlas = Image.new('RGBA',(32*7,42))
    for idx in range(7):
        panel = Image.new('RGBA',(32,42))
        pen = ImageDraw.Draw(panel)
        angle = radians(78*idx/6)
        def pt(x,y):
            return 2+round(x*cos(angle)),3+y-round(x*.4*sin(angle))
        def quad(l,t,r,b,fill,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],fill,edge)
        quad(0,0,24,36,TEAL,DARK)
        quad(2,2,22,28,GLASS,'#39615e')
        pen.line([pt(3,12),pt(11,4)],PALE,2)
        quad(3,17,21,19,CREAM,SAND)
        quad(3,30,21,34,'#90a098','#697e70')
        pen.line([pt(20,20),pt(20,26)],IVORY,2)
        atlas.paste(panel,(idx*32,0))
    atlas.save(OUT/'entrance/store_leaf.png')


def canopy_art(draw, direction):
    x,t,r,b = screen(CANOPY,direction)
    t-=76
    b-=76
    face(draw,(x,t,r,b+14),TEAL,DARK,5)
    draw.line((x+3,b+11,r-3,b+11),fill='#365a55',width=2)
    mid=(x+r)//2
    for l,end in ((x+2,mid-12),(mid+12,r-2)):
        draw.rectangle((l,b+5,end,b+6),fill=CORAL)
    draw.pieslice((mid-9,b,mid+9,b+15),180,360,fill='#f1bd78')
    draw.line((mid-8,b+9,mid+8,b+9),fill=PEACH)
    draw.line((mid-5,b+11,mid+5,b+11),fill=CORAL)
    if direction == 'Front':
        # The forecourt name reads from the lane, independently of the shop fascia.
        draw.rectangle((mid-70,b+1,mid+80,b+12),fill=TEAL)
        draw.pieslice((mid-65,b+2,mid-49,b+15),180,360,fill='#f1bd78')
        draw.line((mid-65,b+9,mid-49,b+9),fill=PEACH)
        draw.line((mid-61,b+11,mid-52,b+11),fill=CORAL)
        glyphs = {'S':(15,16,14,1,30),'U':(17,17,17,17,14),'N':(17,25,21,19,17),
                  'T':(31,4,4,4,4),'O':(14,17,17,17,14),'P':(30,17,30,16,16),
                  'F':(31,16,30,16,16),'E':(31,16,30,16,31),'L':(16,16,16,16,31)}
        cursor=mid-44
        for letter in 'SUNSTOP FUEL':
            if letter==' ':
                cursor+=4
                continue
            for j,row in enumerate(glyphs[letter]):
                for k in range(5):
                    if row&(16>>k):
                        a,c=cursor+k*2,b+2+j*2
                        draw.rectangle((a,c,a+1,c+1),fill='#f6e4be')
            cursor+=11
    face(draw,(x,t-2,r,b),CREAM,INK,5)
    face(draw,(x+2,t,r-2,b-2),IVORY,None,4)
    face(draw,(x+5,t+2,r-5,b-4),'#e6d7ba',None,3)
    draw.line((x+8,t+3,r-8,t+3),fill='#d9c8ab')
    draw.line((x+5,b-3,r-5,b-3),fill='#faf0d7')
    # Two metal-sheet joints and a short edge glint break up the pale roof.
    for joint in (-5,91):
        if direction=='Side':
            _,y,_,_=screen((joint,70,joint,70),direction)
            draw.line((x+5,y-76,r-5,y-76),fill='#d9caaf')
        else:
            j,_,_,_=screen((joint,70,joint,70),direction)
            draw.line((j,t+3,j,b-5),fill='#d9caaf')
    draw.line((x+7,t+1,x+21,t+1),fill='#fff6e0')


def island_art(draw, direction, index):
    box=ISLANDS[index]
    x,t,r,b=screen(box,direction)
    face(draw,(x,t-2,r,b+1),'#ad9f88',INK,3)
    face(draw,(x,t-3,r,b-2),'#d9c8aa',INK,3)
    post=-45 if index==0 else 131
    pump=-25 if index==0 else 111
    # In side view the nearer fitting must cover the farther one.
    for _,kind in sorted((oriented(center,86,direction)[1],kind)
                         for center,kind in [(post,'post'),(pump,'pump')]):
        if kind == 'post':
            l,u,end,v=screen((post-3,75,post+3,83),direction)
            face(draw,(l,u-66,end,v-4),CREAM)
            draw.line((l+1,u-64,l+1,v-6),fill=IVORY)
            face(draw,(l-1,v-12,end+1,v-3),'#879e89',TEAL,1)
            if direction == 'Front':
                # The low bay number remains visible underneath the canopy.
                mx=(l+end)//2
                face(draw,(mx-4,v-38,mx+4,v-29),TEAL,DARK,1)
                rows=(2,6,2,2,7) if index==0 else (6,1,2,4,7)
                for j,row in enumerate(rows):
                    for k in range(3):
                        if row & (4>>k):
                            draw.point((mx-1+k,v-36+j),fill=IVORY)
        else:
            l,u,end,v=screen((pump-8,87,pump+8,97),direction)
            face(draw,(l-1,u-29,end+1,v-4),'#829d8e',DARK,2)
            face(draw,(l-1,u-30,end+1,u-23),MINT,TEAL,3)
            draw.line((l+2,u-29,end-2,u-29),fill='#dae1c3')
            face(draw,(l+2,u-21,end-2,u-12),DARK,TEAL,1)
            draw.rectangle((l+4,u-19,end-4,u-15),fill='#eedab2')
            if end-l>=15:
                for j in (6,9):
                    draw.line((l+j,u-18,l+j,u-16),fill='#939684')
            draw.line((l+4,u-10,end-3,u-10),fill='#b2c3a9')
            draw.rectangle((l+3,u-6,l+5,u-4), fill=PEACH)
            sign=-1 if direction=='Back' else 1
            edge=l if sign==-1 else end
            draw.line([(edge,u-20),(edge+sign*4,u-17),(edge+sign*4,v-10),
                       (edge+sign*2,v-8),(edge,v-8)],fill=DARK,width=2)
            draw.line((edge+sign*3,u-19,edge+sign*4,u-15),fill=CORAL,width=2)
            face(draw,(l-2,v-7,end+2,v-3),TEAL,DARK,1)


def screen(plan,direction):
    x,t,r,b=bounds(plan,direction)
    ox,oy=ORIGIN
    return ox+x,oy+t,ox+r,oy+b


def shadow_art(draw,direction):
    # One shadow mask for the raised canopy and building; no dark overlap seams.
    shade=(75,65,71,49)
    for plan,dx,dy in [(SHOP,15,11),(CANOPY,21,15)]:
        x,t,r,b=screen(plan,direction)
        draw.rounded_rectangle((x+dx,t+dy,r+dx,b+dy),3,fill=shade)
        if plan==SHOP:
            draw.polygon([(x,t),(r,t),(r+dx,t+dy),(r+dx,b+dy),
                          (x+dx,b+dy),(x,b)],fill=shade)


# Yard equipment positions are in the same ground plan as the pump islands.
FITTINGS = [
    ('StoreFreezer', 'BaggedIceFreezer', -120, 12),
    ('StoreVending', 'DrinkVendingMachine', -161, -13),
    ('WestOuterBollard', 'SafetyBollard', -58, 83),
    ('WestInnerBollard', 'SafetyBollard', -6, 98),
    ('EastInnerBollard', 'SafetyBollard', 92, 98),
    ('EastOuterBollard', 'SafetyBollard', 144, 83),
    ('Returnables', 'DrinkCrates', -122, -216),
    ('DeliveryTruck', 'HandTruck', -91, -215),
    ('RearDumpster', 'CommercialDumpster', 53, -202),
]


def dress_yard(direction, nodes):
    facing = {'Front': 0, 'Back': 1, 'Side': 3}[direction]
    x, y = oriented(-37, -166, direction)
    nodes.extend(['[node name="ServiceLane" type="Sprite2D" parent="."]',
                  f'position = Vector2({x}, {round(y*.6)})', 'z_index = -2',
                  'texture = ExtResource("lane")', 'hframes = 4', f'frame = {facing}', ''])
    # Draw the road threshold first, then the larger slab over its inner end.
    nodes.extend(['[node name="ForecourtGround" type="Node2D" parent="."]', 'z_index = -2', ''])
    x, y = oriented(43, 175, direction)
    nodes.extend(['[node name="CurbCut" parent="ForecourtGround" instance=ExtResource("apron")]',
                  f'position = Vector2({x}, {round(y*.6)})', 'z_index = 0', f'facing = {facing}', ''])
    x, y = oriented(43, 64, direction)
    nodes.extend(['[node name="PumpSlab" type="Sprite2D" parent="ForecourtGround" groups=["fuel_forecourts"]]',
                  f'position = Vector2({x}, {round(y*.6)})', 'texture = ExtResource("slab")',
                  'hframes = 4', f'frame = {facing}', ''])
    for name, asset, x, y in FITTINGS:
        px, py = oriented(x, y, direction)
        # Park the truck with its toe plate toward the bottle crates.
        prop_facing = {'Front': 2, 'Back': 3, 'Side': 0}[direction] if asset == 'HandTruck' else facing
        nodes.extend([f'[node name="{name}" parent="." instance=ExtResource("{asset}")]',
                      f'position = Vector2({px}, {round(py*.6)})', 'z_index = 0',
                      f'facing = {prop_facing}', ''])


def build(direction):
    specs=[('Shadow',None,lambda d: shadow_art(d,direction)),
           ('Store',SHOP,lambda d: shop_art(d,direction)),
           ('Island1',ISLANDS[0],lambda d: island_art(d,direction,0)),
           ('Island2',ISLANDS[1],lambda d: island_art(d,direction,1)),
           ('Canopy',CANOPY,lambda d: canopy_art(d,direction))]
    layers=[]
    for name,plan,paint in specs:
        im=Image.new('RGBA',CANVAS)
        paint(ImageDraw.Draw(im))
        if name != "Shadow":
            ink_silhouette(im, INK, {DARK: (TEAL, MINT, GLASS), "#885448": (CORAL, PEACH)})
        left,top,right,bottom=im.getbbox()
        assert 0<left<right<CANVAS[0] and 0<top<bottom<CANVAS[1]
        layers.append((name,plan,im.crop((left,top,right,bottom)),left-ORIGIN[0],top-ORIGIN[1]))
    atlas=Image.new('RGBA',(max(im.width for _,_,im,_,_ in layers),
                            sum(im.height+2 for _,_,im,_,_ in layers)))
    header=['[gd_scene format=3]','',
            f'[ext_resource type="Texture2D" path="res://buildings/gas_station/{direction.lower()}.png" id="atlas"]','']
    header.append('[ext_resource type="Texture2D" path="res://street_props/service/service_lane.png" id="lane"]')
    header.append('[ext_resource type="Texture2D" path="res://street_props/service/fuel_apron.png" id="slab"]')
    header.append('[ext_resource type="PackedScene" path="res://street_props/residential/DrivewayApron.tscn" id="apron"]')
    if direction == 'Front':
        header.append('[ext_resource type="PackedScene" path="res://buildings/gas_station/entrance/StoreDoor.tscn" id="entrance"]')
    for asset in dict.fromkeys(item[1] for item in FITTINGS):
        header.append(f'[ext_resource type="PackedScene" path="res://street_props/service/{asset}.tscn" id="{asset}"]')
    header.append('')
    nodes=[f'[node name="GasStation{direction}" type="Node2D"]','texture_filter = 1',
           'y_sort_enabled = true','z_index = 2','']
    row=0
    for name,plan,im,left,top in layers:
        atlas.paste(im,(0,row))
        solid=name.startswith('Island') or name=='Store'
        depth=0
        if plan:
            x,t,r,depth=bounds(plan,direction)
        if solid:
            header += [f'[sub_resource type="RectangleShape2D" id="{name}Shape"]',
                       f'size = Vector2({r-x}, {depth-t})','']
        kind='StaticBody2D' if solid else 'Node2D'
        nodes += [f'[node name="{name}" type="{kind}" parent="."]',f'position = Vector2(0, {depth})']
        if name=='Shadow':
            nodes.append('z_index = -1')
        if solid:
            nodes += ['',f'[node name="Footprint" type="CollisionShape2D" parent="{name}"]',
                      f'position = Vector2({(x+r)/2}, {(t-depth)/2})',f'shape = SubResource("{name}Shape")']
        nodes += ['',f'[node name="Art" type="Sprite2D" parent="{name}"]','centered = false',
                  f'offset = Vector2({left}, {top-depth})','texture = ExtResource("atlas")',
                  'region_enabled = true',f'region_rect = Rect2(0, {row}, {im.width}, {im.height})','']
        row+=im.height+2
    if direction == 'Front':
        nodes.extend(['[node name="Entrance" parent="." instance=ExtResource("entrance")]',
                      'position = Vector2(-72, -5)', ''])
    dress_yard(direction, nodes)
    atlas.save(OUT/f'{direction.lower()}.png')
    (OUT/f'GasStation{direction}.tscn').write_text('\n'.join(header+nodes))


if __name__=='__main__':
    store_door()
    for view in ('Front','Back','Side'):
        build(view)
