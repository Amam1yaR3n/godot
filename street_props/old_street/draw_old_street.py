"""Native map pixels. Pole tie points and assembled transformer poses use the same projection."""
from math import cos, pi, sin
from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent / "parking"))
sys.path.insert(0,str(ROOT.parent / "residential"))
from draw_parking import write_prop
from draw_residential import chain_mesh, fence_post
from draw_beach import Model, HEADINGS, STEEL, BRASS, bevel_box, chain, render, tube, turn

WOOD=("#8b674e","#b08a64","#cba57b")
DARKWOOD=("#756052","#8d7360","#a3886f")
CHINA=("#688a7b","#93ad98","#b6c2a9")
SAGE=("#7b8978","#a2ae99","#c3c8ad")
BROWN=("#865e50","#a8765e","#c19373")
OLIVE=("#777f6c","#949e86","#b3baa1")
CREAM=("#baad95","#ddd0b3","#efe1c4")
CONE=("#b55f43","#d87a54","#e8976e")
BASE=("#4f4d4b","#605e58","#767468")
CONCRETE=("#a29b8c","#bdb6a2","#d4ccb5")
INKS={"#6e503d":WOOD+DARKWOOD, "#4d665a":CHINA, "#596457":SAGE+OLIVE,
      "#594d45":BROWN, "#716b5b":CONCRETE+CREAM, "#854a35":CONE,
      "#424441":BASE, "#566059":STEEL, "#7e684b":BRASS}
PIN_POINTS=[(-17,2.5,107.8),(0,0,126),(17,2.5,107.8)]
POLE_HEADINGS=(*HEADINGS,(cos(pi/5),sin(pi/5)))


def bushing(m,x,y,z,material,r=2.6):
    m.cylinder((x,y,z),r*.56,r*.56,6.5,"z",material)
    for h in (1,3.3,5.6):
        m.cylinder((x,y,z+h),r,r*.7,1.2,"z",material)
    m.cylinder((x,y,z+6.55),r*.45,r*.25,1,"z",material)


def transformer():
    m=Model()
    m.cylinder((0,0,.3),7.6,8.3,1.5,"z",SAGE,20)
    m.cylinder((0,0,1.8),8.3,8.3,19.4,"z",SAGE,20)
    for z in (4,16.6):
        m.cylinder((0,0,z),8.65,8.6,1.0,"z",SAGE,20)
    m.part("#687469")
    m.cylinder((0,0,21.2),9.2,9.2,1.4,"z",STEEL,20)
    m.cylinder((0,0,22.6),9.2,7.9,1.1,"z",SAGE,20)
    m.part("#806955")
    bushing(m,-1,0,23.7,BROWN,2.8)
    chain(m,[(-1,0,30.4),(-.2,-1.4,32.8),(2.5,-3,33.6),
             (5.5,-4.4,31.4),(6.5,-4.9,26)],.66,BASE)
    for x in (-3.4,3.4):
        m.cylinder((x,7.4,16.6),1.5,1.6,1.7,"y",CREAM)
        m.cylinder((x,8.7,16.6),.7,.7,1.4,"y",STEEL)
    for z in (5.6,17.5):
        m.box(-3.2,-10,z,6.4,3.5,1.8,STEEL)
    return m


def wood_pole(with_can):
    m=Model()
    m.cylinder((0,0,.1),4.7,3.0,120.5,"z",WOOD,12)
    m.cylinder((0,0,.1),4.8,4.65,6,"z",DARKWOOD,12)
    for x,z,h in ((-2,13,10),(1,43,15),(-1,70,8)):
        tube(m,(x,3.9-z*.009,z),(x+.4,3.9-(z+h)*.009,z+h),.43,DARKWOOD)
    # Thin vertical checks belong to the timber surface in every installed pose.
    for a,z,h in ((.98,12,14),(1.62,48,10),(2.25,65,7),(-1.2,18,10)):
        r=4.7-(1.7*z/120.5)
        end_r=r-1.7*h/120.5
        tube(m,(r*cos(a),r*sin(a),z),(end_r*cos(a+.04),end_r*sin(a+.04),z+h),.42,"#967458")
    m.box(-2,3.6,40,4,.7,5.1,BRASS)
    m.box(-.9,4.35,42,1.8,.2,.8,DARKWOOD)
    m.part("#82664d")
    m.box(-21,1.1,98.2,42,3.6,4.2,WOOD)
    m.part()
    for x in (-16.5,16.5):
        tube(m,(0,3.3,84),(x,3.3,99.1),1.05,STEEL)
        m.cylinder((x,4.55,100),.85,.85,.7,"y",STEEL,8)
    for x,y,z in PIN_POINTS:
        bushing(m,x,y,z-5.5,CHINA)
    if with_can:
        # Seat the tank on the east bracket, with both straps against the pole.
        for z in (62.5,74.5):
            m.box(-1.8,-1.6,z,13.8,4.2,2.4,STEEL)
        m.append(transformer(), (1,0), (12,3,57))
        chain(m,[(11,3,88),(9,3,91.5),(11,3.3,95.3),(15.4,3.3,99.3),
                 (17,2.5,107.8)],.67,BASE)
    return m


def cabinet():
    m=Model()
    bevel_box(m,0,0,0,35,19.5,3.2,.7,CONCRETE)
    m.part("#647360")
    body=[(-15.4,-8.4),(15.4,-8.4),(15.4,8.4),(-15.4,8.4)]
    m.solid([(x,y,3.1) for x,y in body],
            [(x,y,25.6+(9-y)*2.4/18) for x,y in body],OLIVE)
    def corners(z):
        return [(-16.5,-9,z+2.4),(16.5,-9,z+2.4),(16.5,9,z),(-16.5,9,z)]
    m.part("#88947e")
    m.solid(corners(25.4),corners(27.2),("#62715f","#74816d","#afb69e"))
    for x,w in [(-14.1,17),(4,10.1)]:
        m.part("#798675")
        m.box(x,8.47,4.7,w,.65,19.8,"#667461")
        m.box(x+.65,9.15,5.45,w-1.3,.3,18.2,OLIVE)
    m.detail()
    for z in (7.4,20.6):
        m.box(-14.6,9.1,z,1,1,2.1,STEEL)
    for x in (.7,5.8):
        m.box(x,9.6,11.9,1.2,.8,3.3,"#586557")
    m.face([(-11.6,9.65,18.5),(-7.3,9.65,18.5),(-9.5,9.65,22.5)],"#d0b66c")
    for side in (-1,1):
        for z in (9,12,15,18):
            m.box(side*15.5-.23,-4.8,z,.46,8.2,.9,"#707d6e")
    return m


def drum():
    m=Model()
    m.cylinder((0,0,0),10,10.6,1.9,"z",BASE,8)
    m.cylinder((0,0,1.9),10.6,9.8,1.3,"z",BASE,8)
    for z,r1,r2,h,mat in ((3.2,8.3,8.2,4.6,CONE),(7.8,8.2,7.9,3.5,CREAM),
                           (11.3,7.9,7.5,3.7,CONE),(15,7.5,7.1,3.5,CREAM),
                           (18.5,7.1,6.7,3.3,CONE),(21.8,6.7,5.7,1.3,CONE)):
        m.cylinder((0,0,z),r1,r2,h,"z",mat,16)
    chain(m,[(-3.4,0,23),(-3.4,0,25.4),(-2.4,0,26.4),(2.4,0,26.4),
             (3.4,0,25.4),(3.4,0,23)],.88,CONE)
    return m


def gate_leaf():
    m=Model()
    chain_mesh(m,3.6,44.7,3.8,16.9)
    chain(m,[(3.4,0,3.2),(45,0,3.2),(45,0,17.8),(3.4,0,17.8),(3.4,0,3.2)],1.0,STEEL)
    tube(m,(3.8,1,3.8),(44.4,1,17.2),.75,STEEL)
    for z in (5.5,15.3):
        tube(m,(0,0,z),(3.6,0,z),.85,STEEL)
        m.cylinder((.5,0,z-.8),1.6,1.6,1.6,"z",STEEL)
    m.box(44.6,-1.5,11.8,3.4,3,1.4,STEEL)
    m.box(43.3,.9,12.1,2,1.6,2.8,BRASS)
    return m


def post():
    m=Model()
    fence_post(m,0)
    return m


def bake_atlas(key,models,headings,size,anchor,cast_shadow=True):
    atlas=Image.new("RGBA",(size[0]*len(models)*len(headings),size[1]))
    shadows=Image.new("RGBA",atlas.size)
    for row,model in enumerate(models):
        for i,heading in enumerate(headings):
            im,shade,_=render(model,heading,size,anchor,ink="#575d54",materials=INKS)
            x=(row*len(headings)+i)*size[0]
            atlas.paste(im,(x,0))
            shadows.paste(shade,(x,0))
    atlas.save(ROOT/(key+".png"))
    if cast_shadow:
        shadows.save(ROOT/(key+"_shadow.png"))


def bake_pole():
    size,anchor=(78,143),(38,121)
    bake_atlas("pole",[wood_pole(False),wood_pole(True)],POLE_HEADINGS,size,anchor)
    layout=[]
    for rot in POLE_HEADINGS:
        for pin in PIN_POINTS:
            x,y,z=turn(pin,rot)
            layout.extend((round(x),round(y*.6-z*.8)))
    scene=f'''[gd_scene format=3]

[ext_resource type="Script" path="res://street_props/old_street/utility_pole.gd" id="pose"]
[ext_resource type="Texture2D" path="res://street_props/old_street/pole.png" id="art"]
[ext_resource type="Texture2D" path="res://street_props/old_street/pole_shadow.png" id="shadow"]

[sub_resource type="CircleShape2D" id="base"]
radius = 4.2

[node name="UtilityPole" type="StaticBody2D"]
z_index = 2
texture_filter = 1
script = ExtResource("pose")
attachment_points = PackedVector2Array({", ".join(map(str,layout))})

[node name="Foot" type="CollisionShape2D" parent="."]
shape = SubResource("base")

[node name="SunShadow" type="Sprite2D" parent="."]
z_index = -1
texture = ExtResource("shadow")
hframes = 10
offset = Vector2(-38,-121)
centered = false

[node name="Art" type="Sprite2D" parent="."]
texture = ExtResource("art")
hframes = 10
offset = Vector2(-38,-121)
centered = false
'''
    (ROOT/"UtilityPole.tscn").write_text(scene)


if __name__=="__main__":
    bake_pole()
    bake_atlas("transformer",[transformer()],HEADINGS,(34,50),(17,36),cast_shadow=False)
    for key,name,build,size,anchor,foot in [
        ("cabinet","PowerCabinet",cabinet,(52,58),(26,38),[(-17,-9),(17,-9),(17,9),(-17,9)]),
        ("drum","ConstructionDrum",drum,(32,40),(16,29),[(-7,-7),(7,-7),(9,0),(7,7),(-7,7),(-9,0)]),
        ("leaf","GateLeaf",gate_leaf,(108,90),(54,51),[(1,-1.4),(47,-1.4),(47,1.4),(1,1.4)]),
        ("post","GatePost",post,(16,28),(8,22),[(-1.5,-1.5),(1.5,-1.5),(1.5,1.5),(-1.5,1.5)])]:
        bake_atlas(key,[build()],HEADINGS,size,anchor)
        write_prop(key,name,anchor,foot,ROOT)
