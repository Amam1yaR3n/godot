from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Building, Facade, draw_views, corners, ORIGIN, VIEWS, LIGHT, CREAM, TRIM, INK, FRAME, GLASS, CORAL, GOLD

WALL=(-143,-78,143,77)
SAGE='#8d9c78'
ORANGE='#dc984e'


def draw(b):
    b.ground((-151,-118,206,102))
    b.shadow(WALL)
    b.layer('MarketHall',WALL)
    b.solids.extend([('Stockroom',(-143,-78,143,33)),('LeftShop',(-143,33,-26,77)),('Deli',(26,33,143,77))])
    b.box(WALL,0,85,LIGHT,'#e4c9a6')
    f=Facade(b,WALL)
    f.rect(0,1,f.width,8,CORAL,TRIM)
    if b.view=='Front':
        f.window(9,107,8,49,4)
        for x in range(15,96,14):
            f.rect(x,11,x+9,21,GOLD,TRIM)
            f.line(x+2,18,x+7,18,LIGHT)
        f.rect(117,0,169,52,FRAME,INK)
        f.rect(120,1,166,43,'#4e685f')
        f.rect(181,14,277,48,'#91765a',TRIM)
        for i,x in enumerate(range(186,271,13)):
            f.poly([(x,16),(x+2,22),(x+7,24),(x+11,21),(x+11,16)],(GOLD,CORAL,CREAM)[i%3],TRIM)
        f.awning(178,279,48,ORANGE)
        f.rect(179,11,279,16,LIGHT,TRIM)
    elif b.view=='Back':
        f.shutter(50,139,49,b=12); f.door(185,22,glass=False)
        for x in (157,224,248):
            f.rect(x,26,x+14,43,TRIM,INK)
            for h in range(29,43,4): f.line(x+1,h,x+13,h,CREAM)
    else:
        f.door(108,23,glass=False)
        f.window(16,86,29,50,3)
    b.roof(WALL,85)
    b.unit((-117,-61,-88,-39),87); b.unit((65,-65,94,-39),87)
    r=(-98,-21,-35,27)
    b.box(r,86,101,LIGHT,CREAM)
    Facade(b,r).window(4,Facade(b,r).width-4,88,99,3)
    r=(-143,75,143,94)
    b.layer('MarketAwning',r)
    b.box(r,54,60,SAGE,'#708068')
    for x in range(-139,144,17): b.line([(x,76,60),(x,93,60)],'#a8b194')
    sign=(-22,78,22,83)
    b.box(sign,60,82,CREAM,CREAM)
    f=Facade(b,sign)
    if b.view!='Side':
        a,floor=f.point(21,71)
        b.pen.ellipse((a-7,floor-5,a+7,floor+6),ORANGE,INK)
        f.poly([(20,77),(15,82),(21,80),(24,83),(27,83),(25,78)],SAGE,FRAME)
    for x in (150,191):
        for y in (7,62): b.solids.append((f'RackPost{x}_{y}',(x-2,y-2,x+2,y+2)))
    r=(146,4,195,65)
    b.layer('CartShelter',r)
    for x,y in corners((150,7,191,62)): b.box((x-1,y-1,x+1,y+1),0,47,CREAM,TRIM)
    for j,y in enumerate(range(17,48,6)):
        x=167
        b.face([(x-7,y,10),(x+7,y,10),(x+10,y+7,22),(x-8,y+7,22)],'#c1c5ae',FRAME)
        b.line([(x-8,y+7,23),(x+10,y+7,23)],CORAL,2)
        for dx in (-5,6): b.box((x+dx,y,x+dx+2,y+2),2,8,FRAME,INK)
    b.solids.append(('ShoppingCarts',(156,17,179,52)))
    b.box(r,47,50,SAGE,TRIM)
    dock=(-1,-110,101,-78)
    b.layer('LoadingDock',dock,solid=True)
    b.box(dock,0,12,'#c2b5a1','#998a76')
    for x in (9,40,77): b.box((x,-113,x+9,-109),3,10,INK,FRAME)


def entry(folder,view):
    b=Building(view)
    x,y=b.project(0,78)
    dx,dy=b.project(48,78)
    span=(dx-x,dy-y)
    p=folder/f'CitrusMarket{view}.tscn'
    s=p.read_text().replace('[node name="CitrusMarket',f'''[ext_resource type="Script" path="res://buildings/citrus_market/market_entry.gd" id="entry"]

[sub_resource type="CircleShape2D" id="range"]
radius = 55.0

[sub_resource type="RectangleShape2D" id="threshold"]
size = Vector2({max(3,abs(span[0]))},{max(3,abs(span[1]))})

[node name="CitrusMarket''',1)
    p.write_text(s+f'''
[node name="MarketEntry" type="StaticBody2D" parent="."]
position = Vector2({x-ORIGIN[0]},{y-ORIGIN[1]})
script = ExtResource("entry")
span = Vector2({span[0]},{span[1]})

[node name="Threshold" type="CollisionShape2D" parent="MarketEntry"]
shape = SubResource("threshold")

[node name="Approach" type="Area2D" parent="MarketEntry"]
collision_layer = 0
collision_mask = 3
monitorable = false

[node name="Range" type="CollisionShape2D" parent="MarketEntry/Approach"]
shape = SubResource("range")
''')

    if view == "Front":
        scene = p.read_text().replace('[sub_resource type="CircleShape2D"',
                                      '[ext_resource type="Script" path="res://buildings/citrus_market/shop_threshold.gd" id="shop_threshold"]\n\n[sub_resource type="CircleShape2D"', 1)
        p.write_text(scene.rstrip() + '\n\n' + '''[node name="ShopThreshold" type="Marker2D" parent="MarketEntry" groups=["storefront_doors"]]
script = ExtResource("shop_threshold")
reach = 30.0
threshold_half_width = 18.0
interior_scene = "res://buildings/citrus_market/interior/CitrusMarketInterior.tscn"
''')


if __name__=='__main__':
    draw_views(__file__,'CitrusMarket',draw)
    for view in VIEWS: entry(Path(__file__).parent,view)
