"""Red Roost's glazed dining room, bucket tower and push-bar door at map scale."""
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building, Facade
from urban_pixel import lettering

WALL = (-82,-56,82,49)
TOWER = (-82,-17,-29,49)
CREAM, RED, BRICK = "#ecd8b6", "#b25951", "#8b4946"
DARK, STEEL, GLASS = "#615752", "#a7aaa1", "#80948d"


def bucket(b, f):
    x,y=f.point(26,85)
    pen=b.pen
    for dx in (-10,8):
        pen.rectangle((x+dx,y+6,x+dx+3,y+18),STEEL,DARK)
        pen.rectangle((x+dx-1,y+16,x+dx+4,y+19),"#b6aa92",DARK)
    pen.polygon([(x-20,y-14),(x+20,y-14),(x+15,y+11),(x+9,y+14),(x-11,y+14),(x-16,y+10)], "#bb6a55", BRICK)
    pen.polygon([(x-15,y-12),(x+14,y-12),(x+10,y+10),(x+5,y+12),(x-10,y+11)], "#f9e6c6")
    pen.ellipse((x-21,y-20,x+21,y-7),"#f1d8b5",BRICK)
    pen.ellipse((x-18,y-18,x+18,y-10),"#995f44")
    for dx,dy in ((-11,-18),(8,-18),(0,-22)):
        pen.polygon([(x+dx-6,y+dy+3),(x+dx-5,y+dy-1),(x+dx,y+dy-5),
                     (x+dx+5,y+dy-6),(x+dx+7,y+dy-3),(x+dx+6,y+dy+1),
                     (x+dx+1,y+dy+5),(x+dx-4,y+dy+5)],"#d59b59","#976e45")
        pen.line((x+dx-3,y+dy,x+dx+1,y+dy-3),"#f2c478",2)
    pen.arc((x-21,y-20,x+21,y-7),0,180,fill="#fff0d3",width=2)
    rooster=[(-9,1),(-9,-4),(-6,-3),(-3,1),(1,0),(3,-5),(2,-7),(4,-6),
             (5,-8),(6,-6),(8,-7),(8,-4),(11,-2),(8,-1),(6,4),(2,7),(-1,6),(-5,3)]
    pen.polygon([(x+dx,y+dy+1) for dx,dy in rooster],BRICK)
    pen.point((x+6,y-2),"#ffe0ab")


def counter(f):
    f.rect(59,13,157,54,STEEL,DARK)
    f.rect(62,16,154,51,GLASS,"#526660")
    for x in (71,92,112):
        f.line(x,50,x,43,DARK)
        f.poly([(x-5,37),(x-4,41),(x-1,44),(x+2,44),(x+5,39),(x+5,37)],"#ce9a61","#8d7255")
        f.line(x-4,37,x+4,37,"#f2ce88",2)
        f.poly([(x-5,29),(x+5,29),(x+3,20),(x-3,20)],CREAM,BRICK)
        f.rect(x-1,23,x+1,26,RED)
        for dx in (-3,1):
            f.rect(x+dx,28,x+dx+2,31,"#d7a463","#af8252")
    f.rect(62,17,119,20,"#caa478","#94795e")
    for x in (129,145):
        f.rect(x,20,x+7,35,RED,BRICK)
        f.rect(x+1,18,x+10,23,"#bc7564",BRICK)
    f.rect(137,24,148,27,CREAM,"#9e876b")
    for x in (85,120):
        f.rect(x,14,x+2,53,STEEL,"#6c776e")
    f.line(61,13,155,13,"#f4e3c7")


def elevation():
    b=Building("Front")
    b.ground((-88,-60,89,73))
    b.shadow(WALL)
    b.layer("Kitchen",WALL,solid=True)
    b.box(WALL,0,86,"#c9bbaa",CREAM,DARK)
    f=Facade(b,WALL)
    for z in (14,32,55,77):
        f.line(1,z,163,z,"#cdb99d")
    for x in range(56,161,19):
        f.line(x,55,x,82,"#d6c3a5")
    f.rect(0,0,164,13,BRICK,DARK)
    for z in (4,9):
        f.line(1,z,163,z,"#b87262")
        for x in range(8+(z%2)*6,160,14):
            f.line(x,z-3,x,z,"#b87262")
    counter(f)
    b.roof(WALL,86)
    b.unit((43,-37,65,-14),87)
    b.box((2,-14,12,-4),87,96,"#b6b3a6","#a19888",DARK)
    b.box((0,-16,14,-2),95,98,"#cbc8b9","#ada598",DARK)
    b.box((-28,44,83,50),80,86,"#d9927c",RED,BRICK)
    # The sign mounts over the dining-room windows. Keep the door below the bucket clear.
    f.rect(57,57,159,79,"#94524c",BRICK)
    f.rect(59,59,157,77,"#a25049","#d49b7d")
    lettering(f,73,74,"RED ROOST","#ffedcb",scale=2)
    b.box(TOWER,0,112,"#cebfa8",CREAM,DARK)
    tower=Facade(b,TOWER)
    for x in (7,24,42):
        tower.rect(x,51,x+6,110,RED)
    tower.rect(11,0,42,53,STEEL,DARK)
    tower.rect(14,2,39,50,"#565e54","#636658")
    tower.rect(16,12,38,16,"#a58560")
    tower.line(12,1,41,1,"#f9e5c5")
    for x in (2,44):
        tower.rect(x,0,x+6,13,BRICK,DARK)
    b.roof(TOWER,112)
    b.box((-83,47,-28,50),108,113,"#d98d78",RED,BRICK)
    bucket(b,tower)
    b.instance("Entrance","res://buildings/red_roost/entrance/RoostDoor.tscn",-55,51)
    b.save(HERE,"RedRoost","")


def push_door():
    atlas=Image.new("RGBA",(32*7,55))
    for frame in range(7):
        leaf=Image.new("RGBA",(32,55))
        pen=ImageDraw.Draw(leaf)
        angle=radians(frame*13)
        def pt(x,y):
            return 28-round(x*cos(angle)),12+y-round(.40*x*sin(angle))
        def panel(l,t,r,b,fill,edge):
            pen.polygon([pt(l,t),pt(r,t),pt(r,b),pt(l,b)],fill,edge)
        panel(0,0,24,39,STEEL,DARK)
        panel(2,2,22,35,GLASS,"#596e66")
        pen.line([pt(19,12),pt(12,4)],"#b9cbba",2)
        panel(2,20,22,24,BRICK,"#674b47")
        panel(18,18,21,26,"#c0bcaa","#787d72")
        pen.line([pt(2,37),pt(22,37)],"#d9cfb9")
        atlas.paste(leaf,(frame*32,0))
    atlas.save(HERE/"entrance/push_bar.png")


if __name__=="__main__":
    elevation()
    push_door()
