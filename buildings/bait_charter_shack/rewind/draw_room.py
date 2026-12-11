"""Native plank modules and the seven hinge poses for the Rewind repair booth."""
from pathlib import Path
import re
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, SLATE, SEA, LIGHT = "#414f50", "#526771", "#788b7d", "#a6b3a0"
WOOD, EDGE, OAK, CREAM = "#b59c7c", "#746451", "#ceb494", "#e4d7bd"
BRASS, GOLD = "#ae8952", "#e1c48b"


def surface(size, base=None):
    image = Image.new("RGBA", size, base)
    return image, ImageDraw.Draw(image)


def shell():
    image,p = surface((64,24), "#c8beaa")
    for y,x,tone in ((0,14,"#cdc3b0"),(8,45,"#d3c9b6"),(16,30,"#c6bda9")):
        p.rectangle((0,y,63,y+6),tone)
        p.line((0,y+7,63,y+7),"#a99f88")
        p.line((0,y,63,y),"#ded4bf")
        p.line((x,y+1,x,y+6),"#aa9d86")
        for dx in (-2,2):
            p.point((x+dx,y+3),"#9c9681")
        p.line((x+7,y+5,x+14,y+5),"#b9ac96")
    image.save(HERE/"floor.png")
    image,p = surface((32,42),CREAM)
    p.rectangle((0,0,31,3),SLATE)
    p.line((0,1,31,1),LIGHT)
    p.rectangle((0,18,31,40),SEA)
    for x in (0,8,16,24):
        p.line((x,20,x,38),"#697d70")
        p.line((x+1,21,x+1,37),"#91a08b")
    p.rectangle((0,17,31,19),SLATE)
    p.line((0,17,31,17),LIGHT)
    p.rectangle((0,38,31,41),INK)
    p.line((0,38,31,38),"#687c70")
    image.save(HERE/"wall.png")
    image,p=surface((6,117))
    p.rectangle((0,0,5,116),SEA,INK)
    p.rectangle((1,1,4,87),OAK,EDGE)
    p.line((2,2,2,84),CREAM)
    p.line((1,113,4,113),SLATE)
    image.save(HERE/"wall_cap.png")
    image,p=surface((148,90))
    p.rectangle((0,1,147,89),"#849386",INK)
    for x in range(3,146,15):
        p.line((x,4,x,85),"#6e8074")
        p.line((x+1,4,x+1,85),"#94a294")
        for y in (6,82):
            p.point((x+3,y),"#65766a")
    p.rectangle((0,85,147,89),WOOD,EDGE)
    p.line((2,86,145,86),OAK)
    image.save(HERE/"roof.png")
    image,p=surface((5,38))
    p.rectangle((0,0,4,37),WOOD,EDGE)
    p.line((1,2,1,31),CREAM)
    p.rectangle((0,32,4,37),BRASS,EDGE)
    p.point((2,34),GOLD)
    image.save(HERE/"post.png")


def booth_door():
    # Same hinge and tip coordinates as the actual collision polygon.
    scene=(HERE/"RewindInterior.tscn").read_text()
    coords=iter(map(int,re.search(r'latch_poses = PackedVector2Array\(([^)]*)\)',scene)[1].split(',')))
    poses=list(zip(coords,coords))
    leaf,_=surface((30*len(poses),53))
    badge,_=surface(leaf.size)
    for frame,(dx,dy) in enumerate(poses):
        image,p=surface((30,53))
        def point(x,y):
            return (2+round(x*dx/26),52+y+round(x*dy/26))
        def polygon(corners,face,edge):
            p.polygon([point(x,y) for x,y in corners],face,edge)
        def rect(x,y,r,b,face,edge):
            polygon([(x,y),(r,y),(r,b),(x,b)],face,edge)
        def line(coords,color):
            p.line([point(x,y) for x,y in coords],color)
        rect(0,-35,26,0,SLATE,INK)
        rect(2,-33,24,-3,"#71838a","#4c626b")
        for x in (7,13,19):
            line([(x,-32),(x,-4)],"#5d7279")
        line([(2,-2),(24,-2)],OAK)
        rect(20,-18,22,-12,BRASS,EDGE)
        line([(18,-15),(22,-15)],GOLD)
        leaf.paste(image,(frame*30,0))
        image,p=surface((30,53))
        line([(8,-27),(13,-32),(17,-27)],BRASS)
        polygon([(6,-26),(8,-28),(18,-28),(20,-26),(19,-20),(7,-20)],"#3f536a",EDGE)
        rect(11,-26,15,-22,BRASS,EDGE)
        line([(10,-26),(16,-26)],GOLD)
        line([(10,-22),(16,-22)],GOLD)
        line([(11,-24),(14,-24)],CREAM)
        badge.paste(image,(frame*30,0))
    leaf.save(HERE/"inner_leaf.png")
    badge.save(HERE/"plaque.png")


if __name__=="__main__":
    shell()
    booth_door()
