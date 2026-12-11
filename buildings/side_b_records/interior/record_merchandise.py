"""Editable native-pixel print, furniture and listening accessories for Side B."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PAPER, GOLD, RED = "#eed8ad", "#d5a766", "#ba705a"
NAVY, JADE, SEA = "#414456", "#516f68", "#82a399"
WOOD, EDGE = "#a87c59", "#635346"


def blank(size):
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def album_cover(motif):
    """Three screen-printed jackets with the same subjects as the street window."""
    image, p = blank((20, 21))
    p.rectangle((0, 0, 19, 20), PAPER, EDGE)
    p.rectangle((2, 2, 17, 17), (JADE, "#ad685b", NAVY)[motif])
    if motif == 0:
        p.ellipse((12, 3, 15, 6), "#e9c88c")
        p.polygon([(2,15),(5,12),(7,7),(10,5),(13,5),(15,7),(15,10),
                   (13,9),(12,8),(10,10),(11,13),(16,15),(17,15),(17,17),(2,17)], "#a1b7a1")
        p.line([(2,14),(5,12),(8,7),(11,5),(14,6),(15,8)], PAPER, 2)
        p.line([(3,17),(6,16),(9,13)], "#567e7b")
        p.line([(12,12),(14,14),(17,14)], PAPER)
    elif motif == 1:
        p.ellipse((6,4,15,13), "#efba76")
        p.rectangle((2,12,17,17), "#835b65")
        p.line((5,13,14,13), "#c48469")
        p.line((8,15,12,15), GOLD)
        p.line([(4,16),(5,10),(7,7)], NAVY)
        p.line([(2,8),(4,6),(7,7),(9,9)], NAVY)
        p.line([(5,9),(7,7),(11,7)], NAVY)
        p.line((11,11,17,11), "#aa6b63")
    else:
        p.ellipse((11,3,16,8), RED)
        p.polygon([(2,14),(13,6),(17,8),(6,17),(2,17)], PAPER)
        for x,y in [(5,14),(8,12),(11,10),(14,8)]:
            p.line((x,y,x+2,y+2), "#806e68")
        for x,y in [(6,12),(8,11),(12,8)]:
            p.line((x,y,x+1,y+1), NAVY, 2)
        p.line((3,5,8,5), "#ab8d7b")
    p.line((3,19,8,19), "#968573")
    p.point((16,19), RED)
    return image


def seven_inch_sleeves():
    # Draw each small sleeve at rack size; cropping the tall display covers would lose the motif.
    sheet, p = blank((16*4, 17))
    for i, (paper, label, face) in enumerate((
            ("#d1b796","#c68267",NAVY),("#b48072","#d7b174","#684958"),
            ("#89a399",PAPER,"#4b666a"),("#c8b38d",SEA,"#706450"))):
        x=i*16
        p.rectangle((x+1,2,x+15,16),paper,EDGE)
        p.line((x+3,1,x+13,1), PAPER)
        if i in (0,2):
            p.ellipse((x+3,4,x+13,14), face)
            p.arc((x+4,5,x+12,13), 195,271,"#9e9290")
            p.ellipse((x+7,8,x+10,11),label)
            p.point((x+8,9),PAPER)
        elif i == 1:
            p.polygon([(x+2,13),(x+7,7),(x+10,9),(x+14,4),(x+14,13)],face)
            p.ellipse((x+3,4,x+6,7),label)
        else:
            for j in range(3):
                p.arc((x+2+j*2,4+j,x+14-j,14),180,320,face,2)
            p.rectangle((x+10,9,x+13,12),label)
        p.line((x+3,15,x+7,15),face)
    sheet.save(HERE/"single_sleeves.png")


def rack():
    image,p = blank((42,38))
    for x in (3,35):
        p.rectangle((x,27,x+3,37), "#815f48", EDGE)
        p.line((x+1,30,x+1,35), "#ba936b")
    p.polygon([(1,22),(5,3),(36,3),(40,22),(39,32),(2,32)],WOOD,EDGE)
    p.polygon([(4,22),(7,6),(34,6),(37,22)],"#715d4b",EDGE)
    for x in (10, 17, 24, 31):
        p.line((x, 7, x-1, 21), "#83664b")
    p.line((6,4,3,20),"#d6b484")
    image.save(HERE/"rack_case.png")
    front,p=blank((42,38))
    p.polygon([(1,22),(4,18),(38,18),(40,22),(40,30),(38,32),(2,32)],WOOD,EDGE)
    p.line((3,20,38,20),"#d6b184")
    p.line((3,29,37,29),"#86684e")
    for x in (4,35):
        p.point((x,24),"#d7b483")
        p.point((x+1,25),"#765944")
    p.rectangle((13,23,27,28),"#c4a46e",EDGE)
    p.rectangle((15,24,25,26),PAPER)
    p.line((17,25,22,25),"#867361")
    front.save(HERE/"rack_rail.png")


def sax_print():
    image,p = blank((31,41))
    p.rectangle((1,1,30,40),"#8f826e")
    p.rectangle((0,0,29,39),PAPER,"#71665a")
    p.rectangle((2,2,27,36),NAVY)
    p.ellipse((7,4,26,24),"#bd705d")
    # Continuous bent tube, flared bell and dark mouth.
    p.line([(5,5),(10,6),(12,9),(12,13),(8,26),(9,30),(12,32),
            (15,32),(18,29),(20,20)], "#7d6546",5)
    p.line([(5,5),(10,7),(11,10),(11,14),(7,26),(9,31),
            (13,33),(17,30),(20,20)],GOLD,3)
    p.line([(8,25),(10,30),(13,31),(16,29)],PAPER)
    p.polygon([(18,24),(19,17),(17,15),(19,13),(25,16),(26,19),
               (23,19),(21,24)],GOLD,"#815f4d")
    p.ellipse((17,13,26,18),PAPER)
    p.polygon([(19,14),(22,15),(25,17),(23,17),(20,16)],NAVY)
    for x,y in ((12,12),(11,16),(10,20),(9,24)):
        p.line((x,y,x+2,y+1),PAPER)
        p.point((x+2,y+2),"#916947")
    p.line((3,37,17,37), "#c7ac88")
    image.save(HERE/"gig_print.png")


def headphones():
    image,p=blank((20,24))
    p.arc((2,1,16,18),178,360,NAVY,3)
    p.arc((3,1,15,17),193,341,"#a98d78")
    for x,y in ((1,8),(12,9)):
        p.rounded_rectangle((x,y,x+6,y+8),2,"#955f58","#55494a")
        p.rounded_rectangle((x+1,y+1,x+5,y+7),2,"#e0c49c","#826c59")
        p.line((x+2,y+4,x+4,y+4),"#8f7966")
        p.line((x+3,y-3,x+2,y+1),"#b5b5a6")
    p.line([(4,16),(5,20),(8,22),(12,22),(13,20),(12,18),(10,18),(9,20)],"#635854")
    p.point((7,21), "#9a826a")
    image.save(HERE/"headphones.png")


def mat():
    image,p=blank((64,25))
    p.ellipse((1,2,63,24),"#a98b68")
    p.ellipse((0,0,62,23),"#bea780","#897758")
    p.ellipse((2,2,60,21),JADE,"#d2b78d")
    for r in (12,16,20):
        for start,stop in ((110,245),(290,67)):
            p.arc((31-r,2,31+r,21),start,stop,"#c4ad7e")
    p.ellipse((25,7,37,16),RED,"#96725c")
    p.point((31,11),PAPER)
    for x in range(5,58,4):
        y=6 if x<11 or x>51 else 4
        p.point((x,y),"#8c9680")
        p.point((x,22-y),"#82927b")
    image.save(HERE/"record_mat.png")


def loupe():
    image,p=blank((15,9))
    p.polygon([(7,3),(12,1),(14,2),(14,5),(10,7),(7,6)],"#c09860",EDGE)
    p.line((10,3,13,2),"#efcf8e")
    p.ellipse((0,2,8,8),GOLD,EDGE)
    p.ellipse((2,3,6,6),"#91aba1","#657d74")
    p.line((2,4,4,3),PAPER)
    p.point((8,4), "#efe0a9")
    image.save(HERE/"loupe.png")


def draw():
    for i,name in enumerate(("wave","sunset","keys")):
        album_cover(i).save(HERE/(name+".png"))
    seven_inch_sleeves()
    rack()
    sax_print()
    headphones()
    mat()
    loupe()
