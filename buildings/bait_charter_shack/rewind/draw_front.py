"""Native shop sign, hardware and the working entrance on the Headland shack."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from swing_door import swing_sheet

INK, BLUE, SEA, LIGHT = "#38494e", "#415c70", "#719088", "#acc3ac"
OAK, EDGE, GOLD, BRASS, CREAM = "#aa8865", "#645647", "#d7b574", "#977747", "#f0dfbb"


def canvas(size):
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def sign():
    image, p = canvas((55, 14))
    p.polygon([(3,0),(51,0),(54,3),(54,10),(51,13),(3,13),(0,10),(0,3)], BLUE, INK)
    p.line([(2,4),(4,2),(50,2),(52,4)], "#91aeb2")
    p.line([(2,9),(4,11),(50,11),(52,9)], "#799096")
    alphabet = {"R":("1110","1001","1110","1010","1001"),"E":("1111","1000","1110","1000","1111"),
                "W":("10001","10001","10101","10101","01010"), "I":("111","010","010","010","111"),
                "N":("1001","1101","1011","1001","1001"),"D":("1110","1001","1001","1001","1110")}
    x=10
    for letter in 'REWIND':
        glyph=alphabet[letter]
        for y,row in enumerate(glyph):
            for dx, bit in enumerate(row):
                if bit=="1":
                    p.point((x+dx,4+y),CREAM)
        x += len(glyph[0])+2
    for x in (4,50):
        p.point((x,6),GOLD)
    image.save(HERE/"sign.png")
    image,p=canvas((32,14))
    p.rectangle((4,4,27,7),BRASS,EDGE)
    for x in range(8,25,3):
        p.line((x,6,x+1,4),GOLD)
    for x in (3,25):
        p.rectangle((x,2,x+3,9),GOLD,EDGE)
        p.rectangle((x,9,x+2,13),BRASS,EDGE)
        p.point((x+1,3),CREAM)
    image.save(HERE/"bracket.png")


def paint_leaf(face):
    face.panel(0,0,20,39,SEA,INK)
    face.panel(2,2,18,20,"#91adaa",INK)
    face.line([(3,11),(8,4)],"#c0d2c4")
    face.line([(11,17),(16,9)],"#a9c3b9")
    face.line([(10,3),(10,19)],INK)
    face.line([(3,11),(17,11)],INK)
    face.panel(2,23,18,36,"#79958b","#546d65")
    for x in (7,13):
        face.line([(x,24),(x,35)],"#627e71")
    face.line([(14,22),(18,22)],GOLD,2)


def entrance():
    swing_sheet((27,51),(3,9),paint_leaf).save(HERE/"entry_leaf.png")
    image,p=canvas((27,44))
    p.rectangle((0,0,26,43),CREAM,EDGE)
    p.rectangle((3,2,23,41),"#586b69",INK)
    p.rectangle((4,4,22,24),"#73847b")
    for x in (7,15):
        p.line((x,4,x,23),"#697c72")
    p.rectangle((4,31,22,40),OAK)
    p.line((4,35,22,35),"#93785e")
    p.line((2,42,24,42),"#cfb99a")
    image.save(HERE/"entry_jamb.png")
    image,p=canvas((20,8))
    p.polygon([(2,3),(17,3),(19,6),(19,7),(0,7),(0,6)],BLUE,INK)
    p.line((2,6,17,6),"#8a9ea5")
    for x in (4,14):
        p.line([(x-1,0),(x,2),(x+2,0)],BRASS)
        p.point((x,3),GOLD)
    image.save(HERE/"stand.png")


def reel():
    image,p=canvas((19,14))
    p.polygon([(4,11),(6,10),(12,10),(15,12),(15,13),(3,13)],BRASS,EDGE)
    p.ellipse((1,1,6,11),SEA,INK)
    p.ellipse((12,1,17,11),"#627b6e",INK)
    for y in (2,9):
        p.rectangle((4,y,14,y+1),"#a1966d",EDGE)
    p.line((4,6,16,6),GOLD)
    p.point((17,6),CREAM)
    p.line((3,3,3,5),LIGHT)
    image.save(HERE/"reel_body.png")
    # Installed hardware fits between the side plates. Loose pieces on the
    # indoor bench show their full ends and use their own native sprites.
    image,p=canvas((9,8))
    p.rectangle((1,1,7,6),"#819487",INK)
    for x in (3,5):
        p.line((x,2,x-1,5),LIGHT)
    for x in (0,7):
        p.rectangle((x,0,x+1,7),BRASS,EDGE)
        p.point((x,1),GOLD)
    image.save(HERE/"mounted_spool.png")
    image,p=canvas((6,7))
    p.line([(0,5),(2,5),(3,2),(5,2)],EDGE,2)
    p.line([(0,4),(2,4),(3,1)],GOLD)
    p.rectangle((3,0,5,2),OAK,EDGE)
    image.save(HERE/"mounted_crank.png")


if __name__=="__main__":
    sign()
    entrance()
    reel()
