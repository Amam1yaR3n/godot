"""Seamless ceramic finishes, partition trim and the seven physical door poses."""
from pathlib import Path
import re
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, SEA, DEEP = "#52665e", "#8daa9b", "#66877c"
IVORY, SAND, CREAM = "#e3d7bd", "#baac91", "#d3c6a9"
WOOD, HONEY, DARK = "#9e785a", "#c1a181", "#675545"



def tile():
    im=Image.new("RGB",(32,32),"#b5baab")
    p=ImageDraw.Draw(im)
    for i,c in enumerate(("#d0cbbb","#cbc9b9","#d5cebc","#cecab8")):
        x,y = 16*(i%2),16*(i//2)
        p.rectangle((x+1,y+1,x+15,y+15),c)
        p.line((x+2,y+1,x+14,y+1),"#dcd6c4")
    for x,y in ((0,0),(32,0),(0,32),(32,32),(16,16)):
        p.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],"#93a79a")
        p.line((x-1,y,x,y-1),"#a8b9a8")
    im.save(HERE/"tile.png")


def wall():
    im=Image.new("RGB",(32,52),IVORY)
    p=ImageDraw.Draw(im)
    p.rectangle((0,0,31,3),INK)
    p.line((0,1,31,1),"#b3bb9e")
    p.line((0,5,31,5),CREAM)
    p.rectangle((0,25,31,50),SEA)
    for j in range(3):
        y=26+8*j
        for x in range(-8 if j%2 else 0,32,16):
            p.rectangle((x+1,y+1,x+15,y+7),"#a0b7a3")
            p.line((x+2,y+1,x+14,y+1),"#afc0aa")
    p.rectangle((0,23,31,25),DEEP)
    p.line((0,23,31,23),"#b5c5ae")
    p.rectangle((0,48,31,51),INK)
    p.line((0,48,31,48),DEEP)
    im.save(HERE/"wall.png")
    im=Image.new("RGB",(16,34),CREAM)
    p=ImageDraw.Draw(im)
    p.line((0,2,0,22),SAND)
    p.rectangle((0,20,15,32),SEA)
    p.line((0,22,0,30),DEEP)
    p.line((0,20,15,20),DEEP)
    p.rectangle((0,0,15,4),WOOD)
    p.line((0,0,15,0),DARK)
    p.line((0,1,15,1),HONEY)
    p.rectangle((0,31,15,33),INK)
    im.save(HERE/"wall_panel.png")
    # End-on vertical partition: one continuous cap along its depth.
    im=Image.new("RGBA",(7,110))
    p=ImageDraw.Draw(im)
    p.rectangle((1,2,5,109),DARK)
    p.rectangle((2,3,4,104),HONEY)
    p.line((2,4,2,98),"#d6b998")
    p.rectangle((1,78,5,108),CREAM,DARK)
    p.rectangle((2,99,4,106),SEA)
    p.line((2,106,4,106), "#caad78")
    p.line((2,107,4,107), DARK)
    im.save(HERE/"side_trim.png")
    im=Image.new("RGB",(40,12),INK)
    p=ImageDraw.Draw(im)
    p.rectangle((1,1,38,8),"#91aba3")
    p.line((2,1,37,1),"#bfd0b8")
    p.line((7,7,12,2),"#acc3b6")
    p.line((10,7,13,4),"#a9bcb2")
    p.rectangle((0,9,39,11),SAND)
    p.line((0,9,39,9),IVORY)
    p.rectangle((19, 0, 20, 8), "#6a7268")
    p.line((19, 1, 19, 7), "#a9ac91")
    p.line((24, 6, 28, 2), "#a6beb3")
    p.line((1, 11, 38, 11), "#a79b81")
    im.save(HERE/"window.png")
    im=Image.new("RGBA",(136,101))
    p=ImageDraw.Draw(im)
    p.rectangle((0,2,135,100),"#72857a",INK)
    p.rectangle((3,4,132,97),"#849387")
    for x in range(4,132,17):
        p.line((x,5,x,96),"#798c80")
        p.line((x+1,5,x+1,96),"#92a094")
        for y in (7, 94):
            p.point((x+3, y), "#647c71")
    p.rectangle((1,97,134,100),DEEP,INK)
    p.line((2,97,133,97),"#acb8a3")
    im.save(HERE/"booth_roof.png")
    im=Image.new("RGBA",(5,40))
    p=ImageDraw.Draw(im)
    p.rectangle((0,1,4,39),WOOD,DARK)
    p.line((1,2,1,38),HONEY)
    p.rectangle((0, 34, 4, 39), "#bea072", DARK)
    p.point((2, 36), "#dfc391")
    im.save(HERE/"jamb.png")


def scissors_plaque():
    image = Image.new("RGBA", (14, 14))
    p = ImageDraw.Draw(image)
    p.line([(2, 6), (6, 0), (7, 0), (11, 6)], DARK)
    p.point((6, 1), HONEY)
    p.polygon([(2, 4), (11, 4), (13, 6), (13, 11),
               (11, 13), (2, 13), (0, 11), (0, 6)], "#506586", "#374659")
    p.line((3, 5, 10, 5), "#8298a6")
    p.line([(3, 6), (9, 11)], IVORY)
    p.line([(10, 6), (5, 11)], IVORY)
    for x in (3, 8):
        p.ellipse((x-1, 9, x+2, 12), outline=IVORY)
    p.point((6, 9), HONEY)
    return image


def inner_door():
    sheet=Image.new("RGBA",(31*7,54))
    signs = Image.new("RGBA", sheet.size)
    plaque = scissors_plaque()
    scene=(HERE / "TidelineInterior.tscn").read_text()
    values=re.search(r"^latch_poses = PackedVector2Array\(([^)]*)\)",scene,re.M)[1]
    coords=iter(map(int,values.split(",")))
    for i,(dx,dy) in enumerate(zip(coords,coords)):
        im=Image.new("RGBA",(31,54))
        p=ImageDraw.Draw(im)
        def point(x,y):
            return (2+round(x*dx/26),53+y+round(x*dy/26))
        def panel(x0,y0,x1,y1,fill,edge):
            p.polygon([point(x,y) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],fill,edge)
        def line(coords,color):
            p.line([point(*v) for v in coords],color)
        panel(0,-36,26,0,IVORY,DARK)
        panel(2,-33,24,-15,CREAM,HONEY)
        panel(2,-13,24,-3,SEA,DEEP)
        line([(3,-12),(23,-12)],"#afbdab")
        # Project one native plaque onto the same hinge plane in each pose.
        first = point(7, -34)[0]
        last = point(20, -34)[0]
        for col in range(first, last+1):
            u = round((col-first) * (plaque.width-1) / (last-first))
            strip = plaque.crop((u, 0, u+1, plaque.height))
            signs.paste(strip, (31*i+col, point(7+u, -34)[1]))
        panel(21,-17,23,-11,HONEY,DARK)
        line([(19,-15),(22,-15)],"#e4c58c")
        for y in (-30,-6):
            line([(1,y),(1,y+2)],DEEP)
        sheet.paste(im,(31*i,0))
    sheet.save(HERE/"service_door.png")
    signs.save(HERE / "door_plaque.png")


if __name__ == "__main__":
    tile()
    wall()
    inner_door()
