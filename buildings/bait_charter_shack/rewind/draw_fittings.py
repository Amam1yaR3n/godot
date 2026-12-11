"""Individually editable fittings at the workshop's actual sprite density."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
DARK, IRON, SEA, SAGE = "#4c5852","#657971","#819486","#a5b19c"
EDGE, WOOD, OAK, HONEY = "#705848","#ab805e","#c59b71","#dbc099"
BRASS, GOLD, IVORY = "#ac894f","#ddbb79","#e9dab9"
NAVY, DENIM, BLUE = "#3b4c60","#506778","#7b92a0"


def canvas(w,h):
    image=Image.new("RGBA",(w,h))
    return image, ImageDraw.Draw(image)


def rod_rack():
    im,p=canvas(48,33)
    for x in (3,39):
        p.rounded_rectangle((x,1,x+5,32),1,WOOD,EDGE)
        p.point((x+2,3),GOLD)
    for y in (11,27):
        p.rounded_rectangle((0,y,47,y+4),1,WOOD,EDGE)
        p.line((2,y+1,45,y+1),HONEY)
        for x in (3,15,27,40):
            p.rectangle((x,y-2,x+2,y+1),OAK,EDGE)
    im.save(HERE/"rack.png")
    im,p=canvas(12,36)
    p.line([(2,33),(4,23),(7,13),(10,1)],DARK,2)
    p.line([(5,21),(7,12),(10,1)],"#838f91")
    for x,y in ((5,22),(8,12),(10,4)):
        p.ellipse((x,y,x+2,y+2),outline=IRON)
    p.line([(1,34),(3,26)],EDGE,4)
    p.line([(1,33),(3,26)],OAK,2)
    p.point((2,30),HONEY)
    im.save(HERE/"rod.png")


def cabinet():
    im,p=canvas(69,38)
    for x in (3,59):
        p.rectangle((x,27,x+5,37),IRON,DARK)
        p.point((x+1,35),SAGE)
    p.rectangle((1,7,67,34),SEA,DARK)
    for x in (5,36):
        p.rectangle((x,10,x+26,29),IRON,DARK)
        p.rectangle((x+2,14,x+24,27),"#56615a",DARK)
        p.polygon([(x+2,26),(x+6,23),(x+21,23),(x+24,26)],WOOD,EDGE)
        p.line((x+1,29,x+25,29),SAGE)
        p.rectangle((x+10,10,x+16,12),IVORY,EDGE)
    p.polygon([(3,0),(65,0),(68,6),(67,9),(1,9),(0,6)],OAK,EDGE)
    p.line((3,6,65,6),HONEY)
    p.line((6,2,22,2),"#d5b184")
    p.rectangle((3,31,65,33),SAGE,IRON)
    im.save(HERE/"cabinet.png")
    im,p=canvas(24,11)
    p.polygon([(2,0),(21,0),(23,7),(22,10),(1,10),(0,7)],WOOD,EDGE)
    p.polygon([(4,2),(19,2),(21,6),(2,6)],"#927157",EDGE)
    p.line((4,5,19,5),OAK)
    p.line((2,7,21,7),HONEY)
    p.rectangle((9,8,14,9),BRASS,EDGE)
    im.save(HERE/"tray.png")
    im,p=canvas(13,7)
    p.line([(0,3),(1,2),(4,3)],EDGE)
    p.polygon([(3,2),(5,0),(12,0),(12,6),(5,6),(3,4)],"#d8b98a",EDGE)
    p.point((4,3),EDGE)
    p.rectangle((6,2,8,4),outline=EDGE)
    p.line([(9,2),(11,2),(10,4)],EDGE)
    im.save(HERE/"tag.png")


if __name__ == "__main__":
    rod_rack()
    cabinet()
