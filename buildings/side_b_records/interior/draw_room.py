"""Side B native pixels. Furniture and merchandise stay independent in the Godot scene."""
from pathlib import Path
import re
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from record_merchandise import draw as draw_merchandise
from draw_side_b import TEAL, DARK, TRIM, PAPER, CREAM, RED, PLUM, OAK, HONEY, WALNUT, GROOVE

INK = "#504c45"
BRASS = "#c89a5c"
WOOD = "#976e51"
SHADOW = "#786952"


def canvas(size):
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def shell():
    # Repeating half-staggered planks and dado are also used for the booth.
    image, p = canvas((96, 24))
    for row in range(2):
        for x in range(-24 if row else 0,96,48):
            y = row*12
            p.rectangle((x,y,x+47,y+11), ("#c7a483","#cfae8b")[(x//48+row) % 2])
            p.line((x,y,x+47,y), "#b09072")
            p.line((x,y,x,y+11), "#bb9b7b")
            p.line((x+5,y+2,x+23,y+2), "#d4b695")
            p.line((x+29,y+8,x+34,y+8), "#c2a07f")
            if (x // 24 + row) % 3 == 0:
                p.line([(x+7,y+7),(x+12,y+7),(x+15,y+6),(x+24,y+6)],"#c0a083")
    image.save(HERE/"floor.png")
    image, p = canvas((32,52))
    p.rectangle((0,0,31,51), "#e0cfb4")
    p.rectangle((0,0,31,4), "#8b8874")
    p.line((0,1,31,1), PAPER)
    p.rectangle((0,30,31,50), TEAL)
    p.rectangle((0,33,31,46), "#799184", DARK)
    p.line((2,35,29,35), "#91a398")
    p.line((0,30,31,30), WALNUT)
    p.line((0,31,31,31), HONEY)
    p.line((0,28,31,28), "#eadabf")
    p.rectangle((0,48,31,51), DARK)
    image.save(HERE/"wall.png")
    # Front entrance in cutaway: inner face of the open leaf seen along the jamb.
    image,p = canvas((44,14))
    p.rectangle((0,6,43,13), "#aa947e", WALNUT)
    p.rectangle((4,5,39,9), "#d3bfa2", SHADOW)
    p.rectangle((1,1,4,9), OAK, WALNUT)
    p.rectangle((39,1,42,9), OAK, WALNUT)
    p.line((5,10,38,10), CREAM)
    image.save(HERE/"threshold.png")
    image,p = canvas((8,38))
    p.polygon([(1,1),(6,5),(6,36),(1,31)],OAK,WALNUT)
    p.polygon([(2,4),(5,7),(5,23),(2,20)],"#b09e80",SHADOW)
    p.line((4,24,7,25),BRASS,2)
    image.save(HERE/"street_leaf.png")
    image,p = canvas((32,18))
    p.rectangle((0,0,31,17), TEAL, DARK)
    p.rectangle((1,3,30,12), "#9db2a6", "#637d74")
    p.line((7,9,14,5), "#c2d1bd")
    p.line((18,11,24,7), "#b3c3b2")
    p.rectangle((0,14,31,17), OAK, WALNUT)
    image.save(HERE/"sill.png")


def flip_bin():
    image,p=canvas((55,31))
    p.polygon([(1,18),(6,1),(49,1),(53,18),(51,28),(3,28)],OAK,WALNUT)
    p.polygon([(4,18),(8,4),(47,4),(50,18)],WOOD,WALNUT)
    p.line((28,5,27,18),HONEY,2)
    for x in (11, 19, 34, 43):
        p.line((x, 6, x-1, 16), "#9f7957")
    image.save(HERE/"flip_bin.png")
    front,p=canvas((55,31))
    p.rectangle((2,17,52,28),OAK,WALNUT)
    p.line((3,18,51,18),HONEY)
    p.rectangle((21,20,33,24),BRASS,WALNUT)
    p.line((24,22,30,22),CREAM)
    for x in (5,48):
        p.rectangle((x,29,x+2,30),WALNUT)
    front.save(HERE/"bin_front.png")


def listening():
    image,p=canvas((36,28))
    lid,lid_pen=canvas((36,14))
    lid_pen.polygon([(3,1),(31,1),(29,12),(5,12)],(143,145,143,131),"#666568")
    lid_pen.line([(4,3),(5,2),(29,2)],"#c7bbb1")
    lid_pen.line([(5,9),(11,3),(14,3),(8,9)],"#cec5b9")
    lid_pen.line((14,6,17,3),"#beb9b0")
    for x in (6,26):
        lid_pen.rectangle((x,11,x+3,13),BRASS,WALNUT)
    lid.save(HERE/"deck_lid.png")
    p.polygon([(4,12),(30,12),(35,21),(0,21)],OAK,WALNUT)
    p.rectangle((0,21,35,26),WOOD,WALNUT)
    p.rectangle((3,22,15,24), "#8a745a",WALNUT)
    p.line((2,21,33,21),"#cdac80")
    for x in range(4,15,2):
        p.line((x,23,x+1,23),"#b2906a")
    for x in (24,30):
        p.ellipse((x,22,x+2,24),BRASS)
    for x in (3,29):
        p.line((x,27,x+3,27), WALNUT)
    # The rubber mat and spindle remain when the record is lifted.
    p.ellipse((2, 11, 27, 20), "#a7a297", "#5e5856")
    p.ellipse((4, 12, 25, 18), "#6b6969", "#515156")
    p.arc((5, 12, 24, 18), 18, 157, "#83817b")
    p.line((15, 13, 15, 15), "#c9c2a8")
    image.save(HERE/"player_deck.png")
    image,p=canvas((24,9))
    p.ellipse((0,0,23,8), "#463e4d", "#322e37")
    p.arc((1,0,22,8), 20,78,"#716574")
    p.arc((3,1,20,7), 23,75,"#6a646c")
    p.arc((2,1,21,7),195,290,GROOVE)
    p.ellipse((8,2,15,6),"#c77e69", "#925f56")
    p.line((10,3,13,3), "#e1b08a")
    p.point((12,4), "#4d4148")
    image.save(HERE/"disc.png")
    image,p=canvas((12,10))
    p.ellipse((7,0,11,4),BRASS,WALNUT)
    p.line([(9,3),(6,7),(2,8)],WALNUT,3)
    p.line([(9,2),(6,6),(2,7)],CREAM)
    image.save(HERE/"tonearm.png")
    # A bent brass standard anchored at the back of the listening bench holds the shade.
    image,p=canvas((27,46))
    p.line([(2,44),(2,5),(4,2),(15,2),(17,4),(17,9)],WALNUT,3)
    p.line([(2,42),(2,6),(5,3),(14,3)],BRASS)
    p.rectangle((0,42,6,45),BRASS,WALNUT)
    p.line((17,8,17,13),DARK)
    p.polygon([(10,17),(14,12),(20,12),(24,17),(25,19),(9,19)],TEAL,DARK)
    p.line((11,19,23,19), "#efd89e")
    image.save(HERE/"pendant.png")

    # Listening bench apron and cubby follow the walnut display in the approved elevation.
    image,p=canvas((60,30))
    for x in (2,54):
        p.rectangle((x,11,x+3,29),WOOD,WALNUT)
        p.line((x+1,15,x+1,28),HONEY)
    p.rectangle((2,9,57,25),WOOD,WALNUT)
    p.rectangle((5,12,54,22),"#655d52",WALNUT)
    spines, stock = canvas((49,12))
    for j,x in enumerate(range(0,45,4)):
        h=(8,7,9)[j%3]
        stock.polygon([(x,11-h),(x+2,10-h),(x+3,11),(x+1,11)],(TRIM,"#c58772",HONEY,"#88869b")[j%4])
        stock.point((x+1,6),CREAM)
    spines.save(HERE/"bench_lps.png")
    p.rectangle((0,1,59,10),OAK,WALNUT)
    p.line((1,2,57,2),HONEY)
    p.line((1,8,58,8),"#855e47")
    image.save(HERE/"listening_bench.png")



def cabinet():
    image,p=canvas((73,32))
    p.rectangle((4,13,68,31),DARK,INK)
    p.rectangle((2,9,70,28),TEAL,DARK)
    for x in (5,38):
        p.rounded_rectangle((x,13,x+29,25),2, "#a57a58",DARK)
        p.line((x+2,15,x+26,15),"#c49872")
        p.line((x+2,24,x+26,24),"#86674f")
        p.line((x+4,17,x+4,22),"#b68966")
    p.rectangle((1,1,71,11),OAK,WALNUT)
    p.rectangle((0,1,72,7),HONEY,WALNUT)
    p.line((2,2,70,2), "#edd1a3")
    p.line((6,29,66,29),BRASS)
    for x in (8,42):
        p.line([(x,17),(x+5,17),(x+9,16),(x+16,16)],"#b98f6c")
        p.line([(x+5,21),(x+11,21),(x+15,20),(x+19,20)],"#9b7356")
    p.line((5,5,28,5),"#cfaa7e")
    p.line((39,4,55,4),"#d6b78a")
    for x in (4,67):
        p.point((x,27),BRASS)
    image.save(HERE/"cash_desk.png")


def table():
    image,p=canvas((42,22))
    for x in (4,35):
        p.rectangle((x,8,x+3,17),WOOD,WALNUT)
    for x in (1,37):
        p.rectangle((x,11,x+3,21),OAK,WALNUT)
        p.line((x+1,13,x+1,19),HONEY)
    p.rectangle((1,6,40,13),OAK,WALNUT)
    p.rectangle((9,8,32,12),WOOD,WALNUT)
    p.line((19,10,23,10),BRASS)
    p.rectangle((0,0,41,8),HONEY,WALNUT)
    p.rectangle((3,1,38,6),"#637865",WALNUT)
    p.line((5,2,36,2),"#92a085")
    for x in (4,36):
        p.point((x,5),BRASS)
    p.line((10,9,30,9),"#c19872")
    image.save(HERE/"handoff_table.png")


def inner_door():
    # Use the collision endpoints, including the fully open span, in every painted pose.
    scene = (HERE/"SideBInterior.tscn").read_text()
    values = re.search(r"^latch_poses = PackedVector2Array\((.*?)\)", scene, re.M)[1]
    coordinates = [int(value) for value in values.split(",")]
    poses = list(zip(coordinates[::2], coordinates[1::2]))
    sheet = Image.new("RGBA", (39*len(poses), 56))
    for frame, (dx, dy) in enumerate(poses):
        leaf, pen = canvas((39,56))
        def point(u, height):
            return 34+round(dx*u), 39+round(dy*u)-height
        def panel(left, top, right, bottom, tone, edge):
            pen.polygon([point(left,top), point(right,top), point(right,bottom), point(left,bottom)], tone, edge)
        panel(0,36,1,0,"#73765b","#484d40")
        for top, bottom in ((32,20),(15,4)):
            for left, right in ((.12,.44),(.55,.87)):
                panel(left,top,right,bottom,"#555b47","#505741")
                panel(left+.04,top-2,right-.03,bottom+1,"#828367","#666e52")
                pen.line([point(left,bottom),point(right,bottom),point(right,top-1)],"#aaa784")
        pen.line([point(0,35),point(.98,35)],"#b0ad88")
        pen.line([point(.03,34),point(.03,1)],"#9b9f7f")
        for height in (6,27):
            x,y = point(.04,height)
            pen.line((x,y-1,x,y+2),"#a4855d")
        x,y = point(.78,17)
        pen.rectangle((x-1,y-2,x+1,y+3),"#9b8056","#665b42")
        pen.ellipse((x-2,y-2,x+2,y+1),"#d4a55e","#736246")
        pen.line((x-1,y-1,x,y-1),"#fae1a2")
        pen.point((x,y+2),"#544f41")
        sheet.paste(leaf,(frame*39,0))
    sheet.save(HERE/"partition_leaf.png")
    image,pen = canvas((27,21))
    pen.polygon([(21,1),(25,1),(25,4),(5,19),(1,19),(1,16)], OAK,WALNUT)
    pen.line([(2,16),(22,2),(24,2)],HONEY)
    pen.line([(3,18),(5,18),(24,4)],"#956e50")
    image.save(HERE/"door_lintel.png")


def partition():
    # Cutaway roof follows the bevel on the east wall. The public face is visible
    # even while the back room is concealed.
    im,p=canvas((113,110))
    roof=[(0,3),(112,3),(112,48),(91,62),(91,102),(0,102)]
    p.polygon(roof,"#897455","#625d4c")
    p.polygon([(3,6),(109,6),(109,46),(88,61),(88,98),(3,98)],"#90917a","#726d57")
    for j,y in enumerate((23,41,60,79)):
        end = 108 if y < 46 else 87
        p.line((4,y,end,y),"#797c67")
        p.line((4,y+1,end,y+1),"#9b9c83")
        # Sparse knots and long runs follow the sawn boards without competing with the door.
        x = (18,62,34,68)[j]
        p.line([(x-7,y-8),(x-2,y-8),(x+2,y-9),(x+8,y-9),(x+12,y-8)],"#858972")
        p.line([(x-4,y-6),(x+1,y-7),(x+6,y-7)],"#9b9b82")
        p.line((8,y-12,18+j*3,y-12),"#95987e")
    p.line([(1,4),(110,4),(110,47),(89,62),(89,100)],"#bb9f76")
    p.line((1,100,89,100),"#b9a07b")
    for x,y in ((2,5),(110,5),(2,100),(89,99)):
        p.point((x,y),"#75654e")
    im.save(HERE/"booth_ceiling.png")
    # End-on cutaway walls expose a receding timber cap and a narrow panelled end.
    for name, depth in (("north_return", 27), ("south_return", 34)):
        image, pen = canvas((5, depth+37))
        pen.rectangle((0,0,4,depth+36), "#778474", DARK)
        pen.rectangle((0,0,4,depth), OAK, WALNUT)
        pen.line((1,1,1,depth-1), "#d1b18b")
        pen.line((3,2,3,depth-2), "#af8e68")
        pen.line((1,depth+2,1,depth+34), "#95a08d")
        pen.line((1,depth+32,3,depth+32), "#645e50")
        image.save(HERE/(name+".png"))
    for width,height,name in ((93,30,"partition_front"),(4,37,"partition_jamb")):
        im,p=canvas((width,height))
        p.rectangle((0,0,width-1,height-1),TEAL,DARK)
        if width>10:
            p.rectangle((1,2,width-2,9),"#786853",WALNUT)
            for x in range(4,width-12,14):
                p.rectangle((x,3,x+11,8),"#bba67f","#8c795c")
                p.line((x+2,6,x+5,3),"#d4c199")
            for x in range(4,width-8,12):
                p.rectangle((x,11,x+9,height-5),"#749082",DARK)
            p.line((1,9,width-2,9),HONEY)
        else:
            p.rectangle((1,1,width-2,height-2),OAK)
            p.line((1,2,1,height-3),HONEY)
        p.line((1,1,width-2,1),TRIM)
        im.save(HERE/(name+".png"))


if __name__=="__main__":
    shell()
    draw_merchandise()
    inner_door()
    listening()
    flip_bin()
    cabinet()
    table()
    partition()
