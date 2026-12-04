"""Native residential props. Rebuild one by passing its scene name, or all in order."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "residential"))
sys.path.insert(0, str(HERE.parent / "parking"))
from draw_residential import (Model, HEADINGS, render, chain, tube, bevel_box,
                              WOOD, CREAM, AQUA, RED, PINE, RUBBER, LEAF, STEEL, BRASS, INKS)
from draw_parking import write_prop

DESIGNS = {}


def design(name, half_width, half_depth, height, ink, mounted=False):
    def register(draw):
        DESIGNS[name] = (draw, half_width, half_depth, height, ink, mounted)
        return draw
    return register


def bake(name):
    draw,w,d,h,ink,mounted = DESIGNS[name]
    model = Model()
    draw(model)
    radius = max(w,d)
    anchor = (radius+h+15,round(radius*.6+h*.8)+10)
    width,height = anchor[0]*2,anchor[1]+radius+h+12
    sprites, shades = [], []
    for angle in HEADINGS:
        art,shade,_ = render(model,angle,(width,height),anchor,ink=ink,materials=INKS)
        sprites.append(art)
        shades.append(shade)
    bounds = [im.getbbox() for im in sprites+shades if im.getbbox()]
    left,top = min(b[0] for b in bounds)-1,min(b[1] for b in bounds)-1
    right,bottom = max(b[2] for b in bounds)+1,max(b[3] for b in bounds)+1
    assert 0<=left<right<=width and 0<=top<bottom<=height, name
    for frames,suffix in ((sprites,''),) if mounted else ((sprites,''),(shades,'_shadow')):
        atlas = Image.new('RGBA',((right-left)*4,bottom-top))
        for i,im in enumerate(frames):
            atlas.paste(im.crop((left,top,right,bottom)),(i*(right-left),0))
        atlas.save(HERE/f'{name}{suffix}.png')
    if mounted:
        (HERE/f"{name}.tscn").write_text(f'''[gd_scene format=3]

[ext_resource type="Script" path="res://street_props/traffic/traffic_prop.gd" id="orient"]
[ext_resource type="Texture2D" path="res://street_props/yard_life/{name}.png" id="art"]

[sub_resource type="RectangleShape2D" id="post"]
size = Vector2(7, 5)

[node name="{name}" type="StaticBody2D"]
z_index = 4
texture_filter = 1
script = ExtResource("orient")

[node name="Art" type="Sprite2D" parent="."]
texture = ExtResource("art")
hframes = 4
centered = false
offset = Vector2({left-anchor[0]}, {top-anchor[1]})

[node name="Support" type="CollisionShape2D" parent="."]
position = Vector2(40, 48)
shape = SubResource("post")
''')
        return
    options = {"script":"res://street_props/yard_life/seedling_flat.gd"} if name=="SeedlingFlat" else {}
    write_prop(name,name,(anchor[0]-left,anchor[1]-top),[(-w,-d),(w,-d),(w,d),(-w,d)],HERE,**options)


@design("FoldingDryingRack",18,10,23,"#546055")
def drying_rack(m):
    for x in (-17,17):
        for y in (-9,9):
            tube(m,(x,-y,1),(x,y,23),1.2,AQUA)
            m.box(x-1.4,-y-1.5,0,2.8,3,2,RUBBER)
        tube(m,(x,-9,23),(x,9,23),1.2,AQUA)
    for y in (-9,-3,3,9):
        tube(m,(-18,y,23),(18,y,23),.85,AQUA)
    for left,right,y,low,palette in ((-14,-4,9,11,RED),(0,14,3,6,CREAM)):
        m.part("#a7745e" if palette==RED else "#b5a58a")
        tube(m,(left,y,23),(right,y,23),1.5,palette)
        m.box(left,y+.7,low,right-left,1.4,23-low,palette)
        m.box(left,y+2,low+1.5,right-left,.5,1,palette[2])


@design("ShortClothesline",30,2,37,"#75664e")
def clothesline(m):
    cord = ("#8b7e66","#aa9d7c","#cdbd95")
    blue = ("#7a95a2","#a3bbc2","#c9d6cf")
    for x in (-29,29):
        m.cylinder((x,0,0),1.8,1.7,37,"z",WOOD,8)
        m.cylinder((x,0,32),2.2,2.2,2,"z",cord)
    chain(m,[(-29,0,34),(-19,0,32),(-8,0,31),(6,0,31),(19,0,32),(29,0,34)],.9,cord)
    m.part("#617988")
    m.box(-20,-.3,11,16,1.5,20,blue)
    m.box(-20,1.25,13,16,.35,1,CREAM)
    outline = [(4,30),(8,32),(11,30),(14,32),(18,30),(22,24),(19,21),(16,24),(16,13),(5,13),(5,24),(2,21),(-1,24)]
    m.part("#8c7c64")
    m.solid([(x,-.5,z) for x,z in outline],[(x,1,z) for x,z in outline],CREAM)
    chain(m,[(8,1.3,31),(11,1.3,28),(14,1.3,31)],.55,WOOD)
    for sign in (-1,1):
        x = 11 + sign*7.3
        chain(m,[(x,1.18,28),(x-sign,1.18,25.4)],.52,"#a08b71")
    m.box(-20,1.4,13.5,16,.45,1.5,"#d4d6c0")
    m.box(-20,1.4,15.8,16,.45,.8,"#d4d6c0")
    for x in (-19,-5,7,16):
        m.box(x,-1,30,1.2,2.5,4,WOOD)


def oval(rx,ry,z,ox=0,oy=0,n=16):
    return [(ox+rx*cos(tau*i/n),oy+ry*sin(tau*i/n),z) for i in range(n)]


@design("LaundryBasket",11,8,13,"#79634c")
def laundry_basket(m):
    bottom,top = oval(8,5.5,0),oval(11,8,9)
    m.solid(bottom,top,WOOD)
    m.face(oval(9.8,6.9,9.1),"#78674f")
    for z in (3,6,9):
        ring=oval(8+z/3,5.5+z*.27,z)
        chain(m,ring+ring[:1],.6,CREAM if z==9 else WOOD)
    m.part("#47665c")
    bevel_box(m,-2,-.5,9,12,8,2,1.2,AQUA)
    m.part("#8a7960")
    m.box(1,2.5,10.3,5,5,1,CREAM)
    m.box(1,7,6,5,1,5,CREAM)
    for x in (-10,10):
        chain(m,[(x,-3,9),(x,-3,12),(x,0,13),(x,3,12),(x,3,9)],.85,WOOD)


def four_legs(m,w,d,height,r,palette):
    for x in (-w,w):
        for y in (-d,d):
            m.box(x-r,y-r,0,2*r,2*r,height,palette)


@design("RepairWorkbench",22,10,27,"#635849")
def repair_workbench(m):
    four_legs(m,19,7,20,1.3,STEEL)
    m.part("#987e5e")
    m.box(-20,-8,4,40,16,2,WOOD)
    m.box(-20,6,16,40,2.5,4,STEEL)
    m.part("#967859")
    bevel_box(m,0,0,19,45,21,3,1,WOOD)
    for x,y in ((-3,4),(3,-5),(10,1)):
        m.box(x,y,22.1,5,.6,.2,"#9e7956")
    m.part("#42534a")
    m.box(-17,0,22,11,8,1.4,PINE)
    for x in (-16,-10):
        m.part("#405247")
        m.box(x,.5,23,2.8,7,4,PINE)
        m.box(x,.2,26.6,2.8,7.4,1,STEEL)
    tube(m,(-12,8,24),(-12,11,24),.9,STEEL)
    tube(m,(-12,11,21),(-12,11,27),.65,STEEL)


@design("LowToolCabinet",12,7,20,"#6c5049")
def tool_cabinet(m):
    for x in (-9,8):
        for y in (-5,5):
            m.cylinder((x,y,2),2,2,2.5,"x",RUBBER)
    bevel_box(m,0,0,3,23,13,15,1,RED)
    for z in (4,9,14):
        m.part("#a26450")
        m.box(-10,6.5,z,20,.85,3.6,RED)
        m.box(-4,7.4,z+2,8,1,1.2,STEEL)
    m.part("#595e54",top_rim=True)
    bevel_box(m,0,0,18,25,15,2,1,RUBBER)
    chain(m,[(11,-4,16),(14,-4,16),(14,4,16),(11,4,16)],.8,STEEL)


def wheel_ring(m,center,radius,bore,width,axis,palette):
    def ring(r,offset):
        pts=[]
        for i in range(20):
            x,z=r*cos(tau*i/20),r*sin(tau*i/20)
            dx,dy=(x,offset) if axis=="y" else (offset,x)
            pts.append((center[0]+dx,center[1]+dy,center[2]+z))
        return pts
    rings=[ring(bore,-width/2),ring(radius-1,-width/2),ring(radius,-width*.30),
           ring(radius,width*.30),ring(radius-1,width/2),ring(bore,width/2)]
    for band,(a,b) in enumerate(zip(rings,rings[1:]+rings[:1])):
        if band in (0,1,4,5):
            m.part("#41453c")
        for i in range(20):
            j=(i+1)%20
            color=palette[0] if band==5 else palette[1] if band in (0,4) else palette[2 if i%4==0 else 1]
            m.face([a[i],a[j],b[j],b[i]],color)


@design("UprightSpareTire",9,4,18,"#45473e")
def spare_tire(m):
    wheel_ring(m,(0,0,9),9,4.5,6,"y",RUBBER)
    m.part("#765d48")
    m.solid([(-10,-3,0),(-4,-3,0),(-4,-3,4.5)],[(-10,3,0),(-4,3,0),(-4,3,4.5)],WOOD)


@design("KettleGrill",11,11,34,"#425348")
def kettle_grill(m):
    for x,y in ((-7,4),(7,4),(0,-8)):
        tube(m,(x*1.3,y*1.3,2),(x*.6,y*.6,17),1.05,STEEL)
        if x:
            m.cylinder((x*1.3-1,y*1.3,2.5),2.5,2.5,2,"x",RUBBER)
    for (z0,r0),(z1,r1) in zip([(13,3),(15,7),(19,10),(23,11),(24,11),(27,9.5),(30,6)],
                                  [(15,7),(19,10),(23,11),(24,11),(27,9.5),(30,6),(31,2)]):
        if z0 in (13,23,24):
            m.part("#3d5348" if z0!=23 else "#58635a")
        m.cylinder((0,0,z0),r0,r1,z1-z0,"z",STEEL if z0==23 else PINE,18)
    m.part("#6f5742")
    chain(m,[(-4,0,30),(-4,0,33),(-2,0,34),(3,0,34),(4,0,33),(4,0,30)],1,WOOD)
    m.cylinder((3,3,30),1.6,1.6,.6,"z",STEEL)


@design("FamilyPatioTable",14,14,20,"#78674f")
def patio_table(m):
    four_legs(m,11,11,18,1.55,AQUA)
    # The apron occludes the tops of the legs; its bottom line carries
    # the structure in both front and side views.
    m.part("#668275")
    m.box(-12,-12,14,24,24,5,AQUA)
    m.part("#ac9a7c")
    bevel_box(m,0,0,18.8,30,29,3.2,1,CREAM)
    for y in (-7,0,7):
        m.face([(-13.5,y,22.1),(13.5,y,22.1),(13.5,y+.55,22.1),(-13.5,y+.55,22.1)],"#c5b497")
    m.part("#945b4c")
    m.face([(4,14.6,22.3),(14.5,4,22.3),(14.5,12,22.3),(12,14.6,22.3)],RED[1])
    m.face([(4,14.7,22.3),(12,14.7,22.3),(12,14.7,16),(9,14.7,15)],RED[0])
    m.face([(7,14.8,22.4),(14,7.8,22.4),(14,9.3,22.4),(8.5,14.8,22.4)],CREAM[2])


@design("PottingBench",21,10,34,"#765d45")
def potting_bench(m):
    four_legs(m,18,7,18,1.4,WOOD)
    for x in (-15,-8,-1,6,13):
        m.box(x,-7,4,4,14,1.5,WOOD)
    m.part("#9a7c5a")
    bevel_box(m,0,0,18,43,19,2,1,WOOD)
    for x in (-18,18):
        m.box(x-1,-9,20,2,2,6,WOOD)
    m.part("#af9b7a")
    m.box(-21,-10,25,42,7,1.8,CREAM)
    for x,r,h in ((-13,3,4),(0,2.7,3.5),(12,4,6)):
        m.part("#8a5141")
        m.cylinder((x,-6,26.8),r*.68,r,h,"z",RED)
        m.cylinder((x,-6,26.8+h-.6),r+.5,r+.5,1,"z",RED)
        m.face(oval(r-.9,r-.9,27.85+h,x,-6),"#7e594b")


@design("SeedlingFlat",11,7,8,"#485c4e")
def seedling_flat(m):
    bevel_box(m,0,0,0,23,15,3,1,AQUA)
    for j,y in enumerate((-3.5,3.5)):
        for i,x in enumerate((-7,0,7)):
            m.part("#524e3e")
            m.box(x-2.7,y-2.8,3,5.4,5.6,.5,"#795e49")
            if (i,j) in ((2,0),(0,1)):
                continue
            m.part("#597044")
            tube(m,(x,y,3),(x,y,6),.5,LEAF)
            for sign in (-1,1):
                m.face([(x,y,5),(x+sign,y-1,7),(x+2.6*sign,y,7.5),(x+1.6*sign,y+1,6)],LEAF[2])
    m.face([(5,-4,3),(7,-4,3),(10,-4,9),(7,-4,9)],CREAM[2])


@design("GardenWheelbarrow",23,10,23,"#52634d")
def wheelbarrow(m):
    wheel_ring(m,(-16,0,6),6,2,4,"y",RUBBER)
    for s in (-1,1):
        tube(m,(-16,2*s,6),(23,8*s,17),1.2,WOOD)
        chain(m,[(0,6*s,12),(2,8*s,1),(7,8*s,1),(10,6*s,13)],.95,STEEL)
    # The upper lip separates the inside of the tub from its outer wall.
    base=[(-9,-4,10),(5,-4,10),(5,4,10),(-9,4,10)]
    top=[(-19,-8,19),(11,-9,22),(11,9,22),(-19,8,19)]
    m.part("#53634e")
    floor=[(x*.90,y*.78,z+1.8) for x,y,z in base]
    inner=[(x*.94,y*.84,z) for x,y,z in top]
    for i in range(4):
        j=(i+1)%4
        m.face([base[i],base[j],top[j],top[i]],AQUA)
        m.face([top[i],top[j],inner[j],inner[i]],"#a1ac8c")
        m.face([inner[i],inner[j],floor[j],floor[i]],("#697d62","#849479","#9ba789"))
    m.face(floor,"#74886a")
    m.part("#586852")
    chain(m,top+top[:1],.85,("#6b7d66","#91a182","#b1b69a"))
    for s in (-1,1):
        tube(m,(16,7*s,15),(23,8*s,17),1.25,WOOD)


@design("OpenSoilSack",8,6,18,"#836e53")
def soil_sack(m):
    base=oval(8,6,0,n=10)
    middle=oval(7,5,11,n=10)
    mouth=[(x,y,z+(i%3-1)*1.2) for i,(x,y,z) in enumerate(oval(8.4,6,17,n=10))]
    m.solid(base,middle,WOOD)
    m.solid(middle,[(x*.86,y*.86,15.5) for x,y,z in mouth],CREAM)
    m.part("#84694e")
    for i,p in enumerate(mouth):
        q=mouth[(i+1)%len(mouth)]
        m.face([p,q,(q[0]*1.06,q[1]*1.06,q[2]-3),(p[0]*1.06,p[1]*1.06,p[2]-3)],CREAM)
    m.part("#67513e")
    m.face(oval(7,4.7,15.9,n=10),"#71533d")
    for x,y in ((-3,0),(1,-2),(3,1)):
        m.box(x,y,16,2,1.7,.75,"#947657")
    for i,p in enumerate(middle):
        q=middle[(i+1)%len(middle)]
        m.face([(p[0]*1.04,p[1]*1.04,9),(q[0]*1.04,q[1]*1.04,9),
                (q[0]*1.04,q[1]*1.04,10.5),(p[0]*1.04,p[1]*1.04,10.5)],AQUA[0])


@design("LowKayakRack",33,9,18,"#835147")
def kayak_rack(m):
    for x in (-20,16):
        for y in (-6,6):
            tube(m,(x,y*1.5,0),(x,y,10),1.8,WOOD)
        bevel_box(m,x,0,7,4.5,18,3,1,WOOD)
    m.part("#874f42")
    hull=[(-36,0),(-29,-3),(-18,-6),(0,-7),(19,-5),(30,-2.5),(37,0),
          (29,3),(18,5.5),(0,7),(-18,6),(-29,3)]
    m.solid([(x*.91,y*.42,8+abs(x)*.085) for x,y in hull],[(x,y,15+.04*abs(x)) for x,y in hull],RED)
    m.part("#8b6353")
    rim=oval(10.8,5.3,16.7,-4,0)
    m.face(rim,CREAM[1])
    m.part("#554b45")
    m.face(oval(9.1,3.9,16.9,-4,0),"#665952")
    bevel_box(m,-10,0,17,3,5,2.2,1,RUBBER)
    for x in (-23,22):
        chain(m,[(x-2,-4,16.2),(x+2,4,16.2)],.65,"#805b4b")
        chain(m,[(x+2,-4,16.2),(x-2,4,16.2)],.65,"#805b4b")


@design("PaddleStand",13,7,36,"#715e49")
def paddle_stand(m):
    bevel_box(m,0,0,1,27,14,2,1,WOOD)
    for x in (-11,11):
        m.box(x-1.4,-4,0,2.8,3,19,WOOD)
    m.part("#816349")
    m.box(-11,-3,15,22,3,2.7,WOOD)
    for x,mat in ((-5,CREAM),(4,AQUA)):
        m.part("#776950" if x<0 else "#526e65")
        tube(m,(x-2,4,3),(x+1,-3,24),1.1,mat)
        blade=[(x+.1,-2.5,23),(x-2,-3.8,27),(x-1.6,-4.8,34),
               (x+1,-5.2,36),(x+4,-5.2,35),(x+4.8,-4.4,31),(x+3,-3.2,25),(x+1.8,-2.5,23)]
        m.solid(blade,[(a,b+.9,c) for a,b,c in blade],mat)
        tube(m,(x+1.3,-2,24),(x+2.4,-3.4,32),.47,mat[2])


@design("NarrowRinseSink",14,8,32,"#796f5c")
def rinse_sink(m):
    four_legs(m,12,6,19,1.1,AQUA)
    chain(m,[(0,0,16),(0,0,10),(2,0,8),(5,0,8),(6,0,11),(6,-6,11)],1.3,STEEL)
    m.part("#897962")
    bevel_box(m,0,0,16,29,17,5,1,CREAM)
    m.part("#938471")
    m.box(-12,-6,21.15,24,12,.4,"#b4a48c")
    m.face([(-10,-4,21.6),(10,-4,21.6),(9,4,21.6),(-9,4,21.6)],"#d7c7a9")
    m.cylinder((0,1,21.8),1.5,1.5,.5,"z",STEEL)
    m.part("#846c48")
    chain(m,[(2,-7,22),(2,-7,30),(2,-5,32),(2,-2,32),(2,0,30),(2,0,28)],1.1,BRASS)
    tube(m,(2,-7,24),(6,-7,24),.8,BRASS)


@design("ChildTricycle",13,7,21,"#72534b")
def child_tricycle(m):
    for x,y,r in ((-9,0,5.6),(8,-6,4),(8,6,4)):
        m.cylinder((x,y-1.4,r),r,r,2.8,"y",RUBBER)
        for side in (-1,1):
            m.cylinder((x,y+side*1.5,r),r*.62,r*.62,.6,"y",CREAM)
    tube(m,(8,-6,4),(8,6,4),1,STEEL)
    m.part("#885044")
    chain(m,[(-8,0,15),(-2,0,13),(3,0,6),(8,0,5)],1.5,RED)
    for y in (-1.6,1.6):
        tube(m,(-9,y,5.5),(-8,0,15),.85,RED)
    tube(m,(6,0,6),(5,0,13),1,RED)
    m.part("#86745d")
    bevel_box(m,5,0,12.5,9,6.4,2,1.8,CREAM)
    chain(m,[(-8,0,15),(-9,0,19),(-9,-3,20),(-8,-5,21)],.85,STEEL)
    chain(m,[(-9,0,19),(-9,3,20),(-8,5,21)],.85,STEEL)
    for y in (-5,5):
        tube(m,(-9,y,21),(-6,y,21),.9,RUBBER)


@design("CarportHoop",14,6,20,"#86725c",mounted=True)
def carport_hoop(m):
    for x in (-8,8):
        tube(m,(x,-5,20),(x,0,13),1.2,WOOD)
    m.part("#87775f")
    bevel_box(m,0,0,4,29,2.3,15,1,CREAM)
    chain(m,[(-5,1.5,9),(-5,1.5,15),(5,1.5,15),(5,1.5,9),(-5,1.5,9)],.65,RED)
    for angle in range(0,360,60):
        c,s=cos(angle*pi/180),sin(angle*pi/180)
        tube(m,(5*c,6+4*s,8),(2.5*c,6+2*s,1),.55,CREAM)
    m.part("#8e5143")
    ring=oval(5.8,4.8,8,0,6)
    chain(m,ring+ring[:1],.95,RED)
    m.box(-1.6,0,6.8,3.2,3.5,2,STEEL)


if __name__ == '__main__':
    for name in sys.argv[1:] or DESIGNS:
        bake(name)
