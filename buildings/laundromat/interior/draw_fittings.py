"""Native pixel fittings for Tideline. Each saved part has its own placement in the room."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
INK, DEEP, SEA, FOAM = "#454f49", "#44645e", "#7c9d91", "#b1c6ae"
CREAM, IVORY, SAND = "#d4c9ac", "#eee2c6", "#aeaa92"
CORAL, BRICK, DARKWOOD = "#bf8170", "#99695b", "#685343"
WOOD, HONEY, BRASS = "#ad8460", "#cba77b", "#d3aa69"


def canvas(w,h):
    im = Image.new("RGBA",(w,h))
    return im, ImageDraw.Draw(im)


def cut_fabric():
    image, pen = canvas(15, 10)
    edge, shade, face, chalk = "#764a47", "#9e5f58", "#bb7569", "#edcaaa"
    pen.polygon([(2, 0), (10, 1), (10, 3), (12, 5), (14, 5), (14, 8),
                 (9, 9), (7, 7), (6, 9), (0, 8)], face, edge)
    pen.line([(2, 6), (4, 4), (5, 2)], shade)
    pen.line([(3, 1), (6, 2)], chalk)
    for x, y in ((8, 2), (8, 4), (7, 6), (3, 7), (11, 7)):
        pen.point((x, y), chalk)
    image.save(HERE / "cut_fabric.png")


def folded_fabric():
    image, pen = canvas(18, 10)
    edge, shade, twill = "#42465c", "#535e7a", "#77829a"
    for x, y in ((0, 6), (1, 4)):
        pen.rounded_rectangle((x, y, x+16, y+3), 1, shade, edge)
        pen.line((x+2, y+2, x+14, y+2), "#c2ac87")
    pen.polygon([(3, 0), (14, 0), (17, 3), (16, 5), (1, 5), (1, 3)],
                twill, edge)
    pen.line([(11, 1), (11, 2), (15, 3)], "#e0c99f")
    pen.line((4, 3, 6, 1), "#8992a7")
    image.save(HERE / "folded_fabric.png")


def folding_frame():
    image, pen = canvas(60, 30)
    steel, bright = "#709184", "#aac3ac"
    for x, y in ((7, 4), (49, 4), (2, 10), (54, 10)):
        pen.rectangle((x, y, x+3, y+19), steel, DEEP)
        pen.line((x+1, y+2, x+1, y+16), bright)
        pen.rectangle((x, y+17, x+3, y+19), "#59665e", INK)
    for y in (16, 19, 22):
        pen.rectangle((7, y, 53, y+1), steel, DEEP)
        pen.line((8, y, 52, y), bright)
    for ring, color in (([(7, 2), (52, 2), (57, 9), (2, 9), (7, 2)], DEEP),
                        ([(7, 3), (51, 3), (55, 8), (4, 8), (7, 3)], bright)):
        pen.line(ring, color, 2)
    for x in (3, 55):
        pen.point((x, 11), BRASS)
    image.save(HERE / "folding_frame.png")


def folding_top():
    image, pen = canvas(60, 13)
    pen.polygon([(4, 0), (55, 0), (59, 7), (59, 10), (57, 12),
                 (2, 12), (0, 10), (0, 7)], "#87989c", "#4d6067")
    pen.polygon([(5, 1), (54, 1), (57, 7), (56, 9), (3, 9), (2, 7)],
                "#e3d8bf", "#c3bba6")
    pen.line([(4, 5), (6, 2), (11, 2)], "#f8ecd2")
    pen.line((4, 10, 53, 10), "#c2ccbf")
    pen.polygon([(54, 9), (58, 7), (58, 10), (56, 12), (54, 12)],
                BRASS, DARKWOOD)
    pen.point((56, 10), "#e9ce97")
    image.save(HERE / "folding_top.png")


def drum_load():
    sheet, _ = canvas(42, 14)
    for i, (face, shade, collar) in enumerate((
        ("#cd8a77", "#915c5a", "#e8c9a7"),
        ("#93aa95", "#597f76", "#d6d2ac"),
        ("#b09aac", "#7e7086", "#ddc7bf"),
    )):
        image, pen = canvas(14, 14)
        pen.polygon([(2, 7), (4, 6), (5, 4), (9, 5), (11, 7), (12, 8),
                     (11, 11), (8, 12), (5, 12), (2, 10)], face, shade)
        pen.line([(5, 5), (6, 7), (8, 6), (9, 7)], collar)
        pen.line([(3, 10), (5, 8), (8, 10), (10, 9)], shade)
        pen.point((8, 8), collar)
        sheet.paste(image, (14*i, 0))
    sheet.save(HERE / "drum_load.png")


def washer():
    im,p = canvas(40,44)
    p.rounded_rectangle((1,6,38,42),2,CREAM,INK)
    p.polygon([(1,6),(4,0),(35,0),(38,6)],"#ded7c0",INK)
    p.line((5,1,34,1),IVORY)
    p.line((4,5,35,5),"#bdbca4")
    p.rectangle((3,15,36,38), "#e0d7bc", SAND)
    p.line((4,16,35,16),IVORY)
    p.rectangle((2,39,37,42), SEA, DEEP)
    for x in [3,32]:
        p.rectangle((x,42,x+4,43),INK)
    for x in [5,33]:
        p.point((x,18),SAND)
    # Empty drum remains visible through the glass when the load is removed.
    p.ellipse((13,20,26,33), "#4f6868", INK)
    p.arc((14,21,25,32), 135, 305, "#738c86")
    im.save(HERE/"washer_body.png")
    im,p=canvas(36,8)
    p.rounded_rectangle((0,0,35,7),1,CORAL,BRICK)
    p.line((2,1,13,1), "#dba18b")
    p.rectangle((2,2,10,5),IVORY,DARKWOOD)
    p.line((4,3,8,3),SAND)
    for x in (16,23,29):
        p.ellipse((x,1,x+4,5),CREAM,DARKWOOD)
        p.point((x+1,2),IVORY)
        p.point((x+2,3),INK)
    im.save(HERE/"washer_controls.png")
    im,p=canvas(22,22)
    p.ellipse((0,0,21,21), "#a9b6ae", INK)
    p.arc((1,1,20,20),150,307, IVORY,2)
    p.ellipse((3,3,18,18), "#657972", INK)
    p.ellipse((4,4,17,17),fill=(0,0,0,0))
    p.rounded_rectangle((18,8,21,13),1,SAND,INK)
    p.line((19,9,20,9), IVORY)
    im.save(HERE/"porthole.png")
    im,p=canvas(14,14)
    p.ellipse((0,0,13,13), (135, 182, 178, 44), DEEP)
    p.line([(2,6),(3,4),(5,2)], "#bed0c0")
    p.point((2, 8), "#a8c5b6")
    p.point((10,10), (176, 207, 193, 100))
    im.save(HERE / "washer_glass.png")


def sewing():
    im,p=canvas(30,22)
    p.polygon([(2,15),(26,15),(29,18),(28,21),(1,21),(0,18)],DEEP,INK)
    p.line((3,17,25,17),BRASS)
    p.ellipse((23,2,29,14),BRASS,DARKWOOD)
    p.ellipse((25,4,27,11),DEEP,INK)
    p.polygon([(4,3),(7,2),(8,3),(21,3),(23,1),(25,3),(25,15),(26,17),(17,17),(19,14),(20,9),(18,7),(9,7),(7,11),(4,10)],"#47716b",INK)
    p.line([(5,4),(7,4),(8,5),(19,4)],"#8baba0")
    p.line([(10,6),(15,6),(17,5)],BRASS)
    p.line((5,10,5,15),INK)
    p.line((6,11,6,14),SAND)
    p.line((3,15,9,15),IVORY)
    p.rectangle((18,0,21,2),CREAM,DARKWOOD)
    p.point((23,12),BRASS)
    im.save(HERE/"sewing_machine.png")


def rack():
    im,p=canvas(43,24)
    p.polygon([(0,7),(4,4),(12,4),(16,1),(21,0),(26,1),(30,4),(38,4),(42,7),(41,22),(39,23),(2,23),(0,21)],WOOD,DARKWOOD)
    p.rectangle((4,6,38,20),"#937355",DARKWOOD)
    for y in (12,21):
        p.rectangle((2,y-1,40,y+1),HONEY,DARKWOOD)
        p.line((3,y-1,39,y-1),HONEY)
    p.line([(18,3),(21,1),(24,3)],BRASS)
    im.save(HERE/"spool_rack.png")
    sheet=Image.new("RGBA",(24,8))
    for i,(color,light) in enumerate([(CORAL,"#dda592"),(SEA,FOAM),("#d9c9a9",IVORY)]):
        im,p=canvas(8,8)
        p.rectangle((1,1,6,6),color,DARKWOOD)
        p.line([(2,4),(4,4),(5,3)],light)
        p.line((3,5,5,5),light)
        p.ellipse((0,5,7,7),HONEY,DARKWOOD)
        p.ellipse((0,0,7,2),HONEY,DARKWOOD)
        p.point((3,1),DARKWOOD)
        sheet.paste(im,(8*i,0))
    sheet.save(HERE/"thread_spools.png")


def cutting_table():
    im,p=canvas(73,27)
    # The apron hides the tops of the legs and the two ends of the lower rail.
    for x in (4,62):
        p.rectangle((x,10,x+5,25),"#667b83",INK)
        p.line((x+1,12,x+1,23),"#8a9b99")
        p.rectangle((x-1,23,x+5,26),"#53656b",INK)
    p.rectangle((9,21,62,23),"#789094",INK)
    p.rectangle((2,11,70,15),WOOD,DARKWOOD)
    p.polygon([(3,0),(68,0),(72,10),(71,12),(0,12),(0,10)],HONEY,DARKWOOD)
    p.line((4,1,67,1),"#ddbb8e")
    p.line((1,10,70,10),"#d5b287")
    p.rectangle((6,11,65,13),BRASS,DARKWOOD)
    for x in range(8,65,4):
        p.point((x,12),DARKWOOD)
    im.save(HERE/"cutting_table.png")
    im,p=canvas(22,9)
    p.polygon([(1,0),(19,0),(21,7),(20,8),(0,8)],"#668a76",DEEP)
    for x in (5,10,15):
        p.line((x,1,x+1,7),"#85a18b")
    p.line((1,4,19,4),"#85a18b")
    p.line((3, 7, 17, 1), "#a2afa0")
    for x in range(3, 19, 3):
        p.point((x, 1), "#c9b683")
    im.save(HERE/"cutting_mat.png")
    im,p=canvas(16,10)
    p.polygon([(6,6),(13,1),(15,0),(13,3),(8,7)],"#abb3ac",INK)
    p.line([(8,6),(12,5),(14,4)],"#7b8b84")
    for box in [(0,5,6,9),(2,1,7,5)]:
        p.ellipse(box,BRASS,DARKWOOD)
        x,y,r,b=box
        p.ellipse((x+2,y+1,r-1,b-1),fill=(0,0,0,0))
    p.line((5,7,8,4),BRASS)
    p.point((7,5),DARKWOOD)
    im.save(HERE/"shears.png")


if __name__ == "__main__":
    cut_fabric()
    folded_fabric()
    folding_frame()
    folding_top()
    drum_load()
    washer()
    sewing()
    rack()
    cutting_table()
