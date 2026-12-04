"""Draw the town parking furniture, parked vehicles and boat launch at native resolution."""
from math import cos, pi, sin
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"beach"))
from draw_beach import HEADINGS, STEEL, Model, chain, ink_silhouette, panel, render
from draw_traffic import plate
from parked_vehicles import BED, BUNK, GLASS, IVORY, PAINT, PATROL, RUBBER, WINDOW_OUTLINES, pickup, trailer, patrol_atv

CONCRETE=("#a79d8e","#c4bcaa","#dbd3bc")
TEAL=("#41665f","#60857b","#86a694")
BLUE="#4c7991"
INK="#565951"
INKS={"#6d685b":CONCRETE+IVORY,"#495a54":PAINT+BED+TEAL+GLASS,
      "#525b59":STEEL,"#594e44":BUNK,"#754938":PATROL,"#393d3d":RUBBER}


def wheel_stop():
    m=Model()
    def rim(w,d,z):
        return [(x,y,z) for x,y in [(-w+2,-d),(w-2,-d),(w,-d+1.6),(w,d-1.6),(w-2,d),(-w+2,d),(-w,d-1.6),(-w,-d+1.6)]]
    m.solid(rim(17,4.2,.2),rim(17,4.2,2),CONCRETE)
    m.solid(rim(17,4.2,2),rim(14.6,2.9,6.1),CONCRETE)
    for x in (-9,9):
        m.cylinder((x,0,6.12),1.2,1.2,.12,"z","#8b8575",8)
    return m


def bike_rack():
    m=Model()
    for y,offset in [(-6,-5.5),(6,5.5)]:
        m.box(-18+offset,y-1.4,.2,36,2.8,1.5,STEEL)
    for x in (-16,0,16):
        arch=[(x-5.5,-6,1),(x-5.5,-6,14)]
        for i in range(9):
            theta=pi-pi*i/8
            arch.append((x+5.5*cos(theta),6*cos(theta),15+6*sin(theta)))
        arch.append((x+5.5,6,1))
        chain(m,arch,1.6,TEAL)
        for dx,y in [(-5.5,-6),(5.5,6)]:
            m.cylinder((x+dx,y,1.5),2.2,2,1.6,"z",STEEL,8)
    return m


def sign(bus):
    m=Model()
    mat=TEAL if bus else STEEL
    m.box(-3,-2.3,0,6,4.6,2.2,mat)
    m.box(-1.4,-1.3,1.8,2.8,2.6,58,mat)
    def contour(w,t,b):
        return [(-w+2,t),(w-2,t),(w,t-2),(w,b+2),(w-2,b),(-w+2,b),(-w,b+2),(-w,t-2)]
    top=64 if bus else 56
    bottom=34 if bus else 33
    plate(m,contour(11,top,bottom),.7,2,TEAL if bus else IVORY,TEAL if bus else STEEL)
    if bus:
        panel(m,contour(9.5,61.9,45),2.85,"#436e62")
        panel(m,contour(8,43,36),2.85,"#e3c795")
    else:
        panel(m,contour(9.5,54.5,34.5),2.85,BLUE)
    for h in (bottom+4,top-4):
        m.box(-3,-2.1,h,6,2.5,1.6,STEEL)
    return m


def sign_graphic(key,im,anchor):
    # Hand-fit the face-on pictograms to a single-pixel grid. The reverse and edge views show hardware.
    x,y=anchor
    d=ImageDraw.Draw(im)
    chalk="#fbecd0"
    if key=="access":
        x-=6
        y-=40
        d.ellipse((x+4,y,x+6,y+2),fill=chalk)
        d.line([(x+4,y+4),(x+5,y+8),(x+9,y+8),(x+11,y+12),(x+12,y+11)],fill=chalk,width=2)
        d.line((x+5,y+5,x+8,y+5),fill=chalk)
        d.arc((x,y+6,x+8,y+14),15,251,fill=chalk,width=2)
    elif key=="bus":
        x-=6
        y-=46
        d.rounded_rectangle((x,y,x+12,y+10),2,fill=chalk)
        d.line((x+4,y+1,x+8,y+1),fill="#547467")
        d.rectangle((x+2,y+3,x+10,y+6),fill="#567d76")
        d.line((x+3,y+5,x+5,y+3),fill="#a7bbb0")
        for a in (1,9):
            d.line((x+a,y+8,x+a+2,y+8),fill="#547467")
            d.line((x+a+1,y+11,x+a+2,y+11),fill=chalk)
        for a in (16,18):
            d.line((x+1,y+a,x+3,y+a),fill="#8c785f")
            d.line((x+6,y+a,x+10,y+a),fill="#8c785f")


SPECS={
    "stop":("WheelStop",wheel_stop,(48,34),(24,19),[(-16,-4),(16,-4),(16,4),(-16,4)]),
    "access":("AccessibleParkingSign",lambda:sign(False),(36,68),(18,55),[(-2,-2),(2,-2),(2,2),(-2,2)]),
    "bus":("BusStop",lambda:sign(True),(38,76),(19,62),[(-3,-2),(3,-2),(3,2),(-3,2)]),
    "rack":("BikeRack",bike_rack,(58,57),(29,35),[(-24,-7),(13,-7),(24,7),(-13,7)]),
    "pickup":("ParkedPickup",pickup,(104,91),(52,51),[(-13,-40),(13,-40),(17,-35),(17,34),(13,39),(-13,39),(-17,34),(-17,-35)]),
    "trailer":("EmptyBoatTrailer",trailer,(106,87),(53,48),[(-14,-41),(14,-41),(18,-19),(18,-4),(13,6),(2,36),(1,46),(-1,46),(-2,36),(-13,6),(-18,-4),(-18,-19)]),
    "atv":("BeachPatrolATV",patrol_atv,(56,59),(28,36),[(-12,-17),(12,-17),(14,-13),(14,14),(10,18),(-10,18),(-14,14),(-14,-13)])}


def write_prop(key,name,anchor,foot,directory=ROOT,animation_rows=1,
               script="res://street_props/beach/ground_footprint.gd"):
    def coords(points):
        return ", ".join(f"{v:g}" for point in points for v in point)
    groups = ' groups=["camera_facing_signs"]' if name in ("AccessibleParkingSign", "BusStop") else ""
    path=f"res://street_props/{directory.name}/"
    scene=['[gd_scene format=3]','',
           f'[ext_resource type="Script" path="{script}" id="orient"]',
           f'[ext_resource type="Texture2D" path="{path}{key}_shadow.png" id="SunShadow"]',
           f'[ext_resource type="Texture2D" path="{path}{key}.png" id="Art"]','',
           f'[node name="{name}" type="StaticBody2D"{groups}]','z_index = 2','texture_filter = 1',
           'script = ExtResource("orient")',f'ground_outline = PackedVector2Array({coords(foot)})','',
           '[node name="Foot" type="CollisionPolygon2D" parent="."]',
           f'polygon = PackedVector2Array({coords([(x,.6*y) for x,y in foot])})','']
    for layer in ("SunShadow","Art"):
        scene.append(f'[node name="{layer}" type="Sprite2D" parent="."]')
        if layer=="SunShadow":
            scene.append("z_index = -1")
        scene.extend([f'texture = ExtResource("{layer}")','hframes = 4','centered = false',
                      f'offset = Vector2({-anchor[0]}, {-anchor[1]})',''])
    if animation_rows > 1:
        scene.insert(2,'[ext_resource type="Script" path="res://street_props/tidal_details/ambient_sprite.gd" id="motion"]')
        for i in reversed(range(len(scene))):
            if scene[i] == "hframes = 4":
                scene[i+1:i+1] = [f"vframes = {animation_rows}",'script = ExtResource("motion")']
    (directory/(name+".tscn")).write_text("\n".join(scene))


def boat_launch():
    # World origin (158,369). The curb follows the road bend. The toe crosses the shoreline at x=432.
    im=Image.new("RGBA",(316,92))
    d=ImageDraw.Draw(im)
    d.polygon([(13,49),(35,30),(35,6),(41,1),(226,1),(234,7),(234,38),
               (243,45),(243,82),(49,82),(27,81),(25,76),(20,66)],fill="#aaa99d",outline="#898e85")
    d.line([(42,3),(224,3),(231,7)],fill="#c6c2af")
    # An open-ended extra-long bay. Paint stops short of the turning throat.
    for y in (7,39):
        d.line((37,y,222,y),fill="#dfd8be",width=2)
    d.line((223,7,223,39),fill="#dfd8be",width=2)
    # Flared driveway crosses the sidewalk and meets the east edge of the road.
    d.polygon([(9,41),(36,46),(103,46),(103,82),(51,82),(31,86),(25,89),
               (22,81),(17,69),(11,52)],fill="#c2b9a6")
    d.line([(9,41),(32,47),(52,47)],fill="#a49b8c")
    d.line([(25,89),(32,86),(51,81),(102,81)],fill="#a49b8c")
    for x in (53,94):
        d.line((x,48,x,80),fill="#aea695")
    # Scored concrete becomes darker below the high-tide mark and transparent at the submerged toe.
    d.rectangle((103,46,309,81),fill="#c7bfab")
    for x0,x1,face,shadow,light in [(103,228,"#c9c1ad","#aca796","#dbd1bb"),
                                     (229,256,"#b8b5a0","#9ca391","#cfc7af"),
                                     (257,273,"#9eaa97","#8d9c8a","#b5b7a0"),
                                     (274,309,(126,177,159,227),(100,155,145,217),(155,197,175,222))]:
        d.rectangle((x0,46,x1,81),fill=face)
        for x in range(108,309,9):
            if x0+2<=x<=x1-3:
                d.line([(x-2,48),(x,54),(x+1,62)],fill=shadow)
                d.line([(x+1,65),(x,72),(x-2,79)],fill=shadow)
                d.line([(x-2,49),(x-1,53)],fill=light)
                d.line([(x,71),(x-1,75)],fill=light)
        d.line((x0,46,x1,46),fill=shadow)
        d.line((x0,81,x1,81),fill=shadow)
    for y in [47,80]:
        d.line((103,y,249,y),fill="#ded3b9")
    for x,y,l in [(271,56,4),(274,71,3),(289,64,4),(305,48,3),(304,76,5)]:
        d.line((x,y,x+l,y),fill=(182,220,198,170))
    # At the submerged toe the local water tile shows through the last scores.
    pixels=im.load()
    for x in range(277,310):
        for y in range(46,82):
            r,g,b,a=pixels[x,y]
            step=min(5,(x-277+(y//7)%3)//6)
            pixels[x,y]=(r,g,b,round(a*(1-.145*step)))
    im.save(ROOT/"boat_launch.png")


if __name__=="__main__":
    for key,(name,build,size,anchor,foot) in SPECS.items():
        model=build()
        atlas=Image.new("RGBA",(size[0]*4,size[1]))
        shadows=Image.new("RGBA",atlas.size)
        for i,head in enumerate(HEADINGS):
            art,shadow,_=render(model,head,size,anchor,ink=INK,materials=INKS,face_outlines=WINDOW_OUTLINES)
            if i==0 and key in ("access","bus"):
                sign_graphic(key,art,anchor)
                ink_silhouette(art,INK,INKS)
            atlas.paste(art,(i*size[0],0))
            shadows.paste(shadow,(i*size[0],0))
        atlas.save(ROOT/(key+".png"))
        shadows.save(ROOT/(key+"_shadow.png"))
        write_prop(key,name,anchor,foot)
    boat_launch()
