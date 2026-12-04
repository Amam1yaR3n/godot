"""Ridge Arms Uzi. Each layer is rasterized directly on its destination pixel grid."""
from pathlib import Path
import sys
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pixel_plate import Plate
import counter_art

OUT = Path(__file__).resolve().parent
ITEMS = OUT.parents[3] / "characters/items"
FACTORY = Image.open(ITEMS / "uzi.png").convert("RGBA")
O, DEEP, SHADE, STEEL, EDGE, LIGHT = "#494650", "#50545e", "#5d6976", "#778893", "#a1afb1", "#c3c9c2"
WOOD, GRAIN, WALNUT = "#956c56", "#b38b6e", "#6e534a"
AMBER, BRASS = "#cb9b60", "#e1c48d"
MAG, STOCK, SIGHT, GRIP, FINISH = range(5)
HELD = (68, 40)
MAG_END = (22, 19, 28, 25)


def magazine(p, v):
    end = MAG_END[v]
    base = end - 4 if v == 3 else end
    p.poly([(13,8),(18,8),(18,base-1),(17,base),(12,base),(12,base-1),(13,base-1)], STEEL)
    p.line([(14,10),(14,base-2)], EDGE)
    p.line([(16.8,10),(16.8,base-2)], SHADE)
    p.box(12,base-1,18,base,DEEP,O)
    if v == 3:
        p.poly([(13,base),(18,base),(19,base+2),(17,base+4),(13,base+4),(12,base+2)], WALNUT)
        p.poly([(14,base+1),(17,base+1),(17,base+2),(14,base+2)], (0,0,0,0), None)
        p.line([(13,base+3),(15,base+4),(17,base+3)],WOOD)


def stock(p, v):
    if v == 0:
        p.poly([(0,8),(12,8),(12,11),(4,12),(2,16),(0,16)], SHADE)
        p.line([(1,10),(10,9)], EDGE)
    elif v == 1:
        p.poly([(-3,6),(10,7),(11,10),(2,12),(0,15),(-3,15)], STEEL)
        p.poly([(-1,9),(5,9),(0,12),(-1,12)],(0,0,0,0),None)
        p.line([(-2,7),(5,7)],EDGE)
    elif v == 2:
        p.poly([(-17,6),(4,6),(4,10),(-6,10),(-15,17),(-17,17)], SHADE)
        p.poly([(-14,9),(-6,9),(-14,14)],(0,0,0,0),None)
        p.line([(-15,7),(2,7)], EDGE)
        p.box(-18,5,-15,18,STEEL,O)
        p.line([(-17,6),(-17,15)],EDGE)
    else:
        p.poly([(-12,5),(-5,5),(-2,7),(3,7),(3,11),(-3,12),(-8,16),(-13,16),(-14,14),(-14,7)],WOOD)
        p.line([(-12,6),(-6,6),(-4,7)],GRAIN)
        p.line([(-13,14),(-9,14),(-5,11),(-1,10)],WALNUT)
        p.dot(-11,12,O)
    p.box(1,6,4,10,SHADE,O)
    p.dot(2,7,EDGE)


def optic(p, v):
    if v == 0:
        return
    p.box(8,0,19,2,SHADE,O)
    if v == 1:
        for x in (9,15):
            p.box(x,-2,x+2,0,STEEL,O)
            p.line([(x+1,-1),(x+1,-1)],"#e7daba")
    elif v == 2:
        p.poly([(9,0),(9,-3),(12,-6),(16,-6),(18,-4),(18,0)], SHADE)
        p.poly([(11,-1),(11,-3),(13,-5),(16,-5),(16,-1)],AMBER,None)
        p.line([(12,-3),(14,-5)],BRASS)
    else:
        p.poly([(8,-2),(8,-5),(11,-8),(16,-8),(19,-5),(19,-2),(17,0),(10,0)],STEEL)
        p.poly([(10,-3),(10,-5),(12,-6),(15,-6),(17,-5),(17,-3),(16,-2),(11,-2)],(0,0,0,0),None)
        p.line([(10,-6),(12,-7),(15,-7)],EDGE)


def grip(p, v):
    colors = [("#72675f","#968776"),(WOOD,GRAIN),("#565660","#777984"),("#aa9478","#c5ac89")]
    body, hi = colors[v]
    p.poly([(12,9),(18,9),(19,11),(18,17),(17,18),(12,18),(11,16)],body)
    p.line([(12,10),(17,10)],hi)
    if v == 1:
        p.line([(13,12),(13,15),(12,16)],WALNUT)
        p.dot(16,16,O)
    elif v == 2:
        for y in (13,16):
            p.line([(12,y),(17,y)],DEEP)
    elif v == 3:
        p.poly([(12,11),(17,10),(18,11),(17,16),(16,17),(12,17),(11,16)],body,None)
        p.line([(12,12),(12,15)],hi)
        p.line([(17,11),(17,15),(16,17),(13,17)],"#7b6a57")
        p.line([(12,15),(14,14),(16,13)],"#8b7861")
    else:
        p.line([(13,12),(16,11)],hi)


SKINS = [(STEEL,EDGE,SHADE),("#687887","#afb6b5","#515d6d"),("#9ba6a6","#c8cdbe","#6c7a82"),("#606674","#929fac","#4e5260")]


DRAW = [magazine, stock, optic, grip]


def original_slot(x, y):
    if y >= 18:
        return MAG
    if x < 12 and y >= 10:
        return STOCK
    if 12 <= x <= 18 and y >= 11:
        return GRIP
    return FINISH


def held_layer(slot, variant):
    p = Plate(HELD, (21,9),(1,1))
    if variant and slot != FINISH:
        DRAW[slot](p, variant)
        if slot == MAG:
            p.draw.rectangle((0,0,67,26), fill=(0,0,0,0))
        return p.image
    for y in range(FACTORY.height):
        for x in range(FACTORY.width):
            color = FACTORY.getpixel((x,y))
            if not color[3] or original_slot(x,y) != slot:
                continue
            if slot == FINISH and variant and y < 11 and x < 30:
                palette = dict(zip((STEEL,EDGE,SHADE),SKINS[variant]))
                original = "#%02x%02x%02x" % color[:3]
                color = palette.get(original, color)
            p.dot(x,y,color)
    if slot == FINISH and variant == 3:
        p.line([(4,8),(6,6),(8,8)], AMBER)
    return p.image


def export():
    held = Image.new("RGBA",(HELD[0],HELD[1]*20))
    for slot in range(FINISH + 1):
        for variant in range(4):
            row = slot*4 + variant
            held.paste(held_layer(slot, variant),(0,row*HELD[1]))
    for index,name in enumerate(("short","long","loop"),1):
        p = Plate((9,MAG_END[index]-7),(-12,-8),(1,1))
        magazine(p,index)
        p.image.save(OUT/(name+"_magazine.png"))
    held.save(OUT/"held.png")
    counter_art.export()


if __name__ == "__main__":
    export()
