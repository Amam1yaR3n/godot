"""Draw the College Drive record shop at native resolution. The door keeps its street anchor."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building
from swing_door import swing_sheet

# The storefront drawing includes the roof. Its lower left corner is (-155,22).
BODY = (-155, -66, 59, 36)
BASE = 173
TEAL, TRIM, DARK = "#607e74", "#95a596", "#42574f"
OAK, HONEY, WALNUT = "#ac7952", "#dab184", "#634d40"
CREAM, PAPER = "#f2dfba", "#dfcaac"
PLUM, RED = "#854f52", "#ab6661"
VINYL, GROOVE = "#38383d", "#5e5a62"

LETTERS = {
    "S": ("01111","11000","11000","01110","00011","00011","11110"),
    "I": ("111","010","010","010","010","010","111"),
    "D": ("11110","11001","11001","11001","11001","11001","11110"),
    "E": ("11111","11000","11000","11110","11000","11000","11111"),
    "B": ("11110","11001","11001","11110","11001","11001","11110"),
    "R": ("11110","10001","10001","11110","10100","10010","10001"),
    "C": ("01111","10000","10000","10000","10000","10000","01111"),
    "O": ("01110","10001","10001","10001","10001","10001","01110"),
}


def lettering(p, word, x, y, scale, ink):
    for char in word:
        if char == " ":
            x += 3 * scale
            continue
        rows = LETTERS[char]
        for j, row in enumerate(rows):
            for i, bit in enumerate(row):
                if bit == "1":
                    left, top = x + i * scale, y + j * scale
                    p.rectangle((left, top, left+scale-1, top+scale-1), fill=ink)
        x += (len(rows[0]) + 1) * scale


def roof(p):
    # Raised north parapet, coping and west-facing strips of the clerestory.
    p.rectangle((2, 13, 212, 77), "#c2afa0", "#766e63")
    p.rectangle((2, 12, 212, 19), "#bcaa96", "#776e61")
    p.rectangle((1, 10, 213, 14), PAPER, "#776e61")
    p.line((3,11,211,11), "#efe0ca")
    for x in (73, 140, 191):
        p.line((x, 11, x, 13), "#beaa91")
    for x in (5, 210):
        p.rectangle((x-2,20,x+2,68), "#d6c2a7", "#8c8172")
    for x in (82, 130, 174):
        p.line((x,23,x,65), "#b7a796")
    p.line((10,46,206,46), "#b6a795")
    p.polygon([(14,61),(16,27),(57,15),(64,17),(64,61)], "#9c9081")
    p.polygon([(11,56),(11,21),(50,6),(55,7),(55,58)], "#debc92", "#766957")
    p.polygon([(11,22),(49,8),(47,43),(10,57)], "#82a09a", DARK)
    for dy in (0, 11, 23):
        p.polygon([(14,24+dy),(45,13+dy),(45,20+dy),(14,31+dy)], "#93aaa4", "#5b7571")
        p.line((26,26+dy,32,19+dy), "#b7c6b4", 2)
    p.polygon([(9,20),(50,5),(57,5),(57,9),(10,25)], "#839b8a", DARK)
    p.line((11,20,51,6), "#bcc7ab")
    p.polygon([(9,56),(48,42),(54,43),(55,47),(9,62)], TEAL, DARK)
    # A low extractor and its short shadow give the flat roof scale.
    p.rectangle((166,32,185,44), "#aa9b8a")
    p.rectangle((161,24,181,41), "#ab9d8d", "#746d63")
    p.rectangle((161,23,181,29), "#d5c6ae", "#8a7f70")
    for y in (32,35,38):
        p.line((165,y,177,y), "#716e66")
    p.rectangle((146,35,149,45), "#a49786", "#7c776c")
    p.rectangle((145,33,150,35), "#cfbd9f", "#8c8173")


def wall(p):
    p.rectangle((1,63,213,BASE), TEAL, DARK)
    for y in range(110, 171, 9):
        p.line((3,y,211,y), "#526f66")
        p.line((3,y+1,211,y+1), "#789083")
    p.rectangle((1,68,213,93), PAPER, "#9b826e")
    p.rectangle((0,64,214,70), "#ccbaa1", "#897762")
    p.line((1,65,213,65), "#ead8b9")
    p.rectangle((0,92,214,98), TEAL, DARK)
    p.line((2,93,212,93), TRIM)
    p.rectangle((4,99,210,102), "#526a60")
    for x in (1,153,207):
        p.rectangle((x,99,x+5,172), "#769184", DARK)
        p.line((x+1,101,x+1,168), TRIM)
        p.rectangle((x-1,166,x+6,172), TEAL, DARK)
    p.rectangle((1,171,213,173), "#b7a78d", "#817966")


def sign(p):
    for x in (54, 165):
        p.rectangle((x,82,x+4,97), "#715f55", "#4f4d47")
        p.point((x+2,94), PAPER)
    p.ellipse((35,47,84,94), VINYL, "#3d393a")
    for inset in (3,7,10):
        box = (35+inset,47+inset,84-inset,94-inset)
        p.arc(box, 194, 277, GROOVE)
        p.arc(box, 35, 111, "#4e4a50")
    p.ellipse((51,62,69,80), "#cf8068", "#a56555")
    p.ellipse((58,69,62,73), PAPER, WALNUT)
    sleeve = [(75,49),(174,49),(178,53),(178,88),(174,92),(64,92),(62,90),(71,52)]
    p.polygon([(x+1,y+2) for x,y in sleeve], "#655750")
    p.polygon(sleeve, PAPER, "#664b44")
    p.polygon([(76,52),(173,52),(175,54),(175,86),(172,89),(66,89),(74,55)], PLUM, "#a97169")
    p.line((79,54,171,54), "#cc9180")
    lettering(p, "SIDE B", 86, 57, 2, CREAM)
    lettering(p, "RECORDS", 102, 76, 1, CREAM)
    for x in (81,148):
        p.line((x,79,x+13,79), "#c59499")
    p.line((70,87,169,87), "#bb8277")


def sleeve(p, x, y, motif):
    # Each cover reads at 16 pixels, including its tinted paper edge.
    p.rectangle((x,y,x+17,y+17), (TRIM, "#ce8065", "#d5b58a")[motif], "#725e50")
    if motif == 0:
        p.polygon([(x+1,y+12),(x+5,y+9),(x+8,y+5),(x+12,y+4),
                   (x+15,y+6),(x+14,y+9),(x+12,y+7),(x+10,y+9),
                   (x+12,y+12),(x+16,y+13),(x+16,y+15),(x+1,y+15)], CREAM)
        p.line((x+2,y+15,x+10,y+13), TEAL)
    elif motif == 1:
        p.ellipse((x+4,y+4,x+14,y+14), "#eec07c")
        for dy, color in ((11,"#b87161"),(14,"#915d60"),(16,"#81565e")):
            p.line((x+1,y+dy,x+16,y+dy),color)
    else:
        p.rectangle((x+1,y+1,x+16,y+6), GROOVE)
        for dx in (4,8,12):
            p.line((x+dx,y+7,x+dx,y+16), "#978370")
            p.rectangle((x+dx-1,y+4,x+dx+1,y+10), GROOVE)


def display(p):
    p.rectangle((10,106,151,162), OAK, WALNUT)
    p.rectangle((13,109,148,158), "#625b50", "#4a5049")
    p.rectangle((15,111,89,144), "#877b69")
    p.line((16,112,88,112), "#706a5d")
    for i, x in enumerate((19,43,67)):
        p.line((x+8,112,x+8,117), "#554e46")
        sleeve(p,x,117,i)
        for j, tone in enumerate((PAPER, "#a4aaa0", "#be947c")):
            p.rectangle((x-1+j%2,141+j*2,x+17+j%2,153), tone, WALNUT)
        sleeve(p,x,145,i)
    p.rectangle((15,154,89,158), OAK, WALNUT)
    for x in (19,43,67):
        p.rectangle((x+4,155,x+10,156), "#dfba85")
    # Listening station: open lid, record on the platter, articulated tonearm.
    p.rectangle((95,115,146,152), "#766959")
    p.rectangle((102,122,135,143), OAK, WALNUT)
    p.rectangle((105,124,132,139), "#986e52", "#785644")
    p.polygon([(103,138),(135,138),(139,146),(99,146)], HONEY, WALNUT)
    p.rectangle((99,146,139,150), OAK, WALNUT)
    p.ellipse((104,139,128,145), VINYL)
    p.ellipse((113,141,119,143), "#d1876f")
    p.line([(133,140),(131,143),(126,144)], CREAM)
    for x in (128,134):
        p.point((x,148), CREAM)
    for x in range(97,146,4):
        p.rectangle((x,154,x+2,159), (TRIM, "#be866e", HONEY)[(x//4)%3])
    p.rectangle((94,150,147,153), OAK, WALNUT)
    p.line((95,151,146,151), HONEY)
    p.line((141,111,141,118), WALNUT)
    p.polygon([(137,119),(139,117),(143,117),(146,120),(146,122),(136,122)], TEAL, DARK)
    p.line((137,122,145,122), "#f4db9f")
    for x in (12,90,148):
        p.rectangle((x,108,x+2,160), OAK, WALNUT)
        p.line((x,110,x,158), HONEY)
    p.rectangle((9,104,151,108), HONEY, WALNUT)
    p.rectangle((9,159,151,163), OAK, WALNUT)
    p.line((11,160,149,160), HONEY)


def entrance(p):
    p.rectangle((162,117,199,172), OAK, WALNUT)
    p.rectangle((167,124,195,169), "#615748", "#514c42")
    for x, color in ((174,TRIM),(180,"#a07563"),(186,HONEY)):
        p.rectangle((x,136,x+3,141), color)
    p.rectangle((171,142,194,144), "#967559", WALNUT)
    p.rectangle((170,156,194,159), OAK, WALNUT)
    p.line((165,123,165,168), HONEY)
    p.rectangle((163,169,197,172), PAPER, "#98836c")
    p.polygon([(161,100),(198,100),(204,115),(155,115)], TEAL, DARK)
    for x in (163,194):
        p.line((x,101,x-2 if x==163 else x+3,114), PAPER)
    for x in range(155,204,8):
        p.polygon([(x,115),(x+7,115),(x+7,118),(x+5,120),(x+2,120),(x,118)], "#799284", DARK)
        p.line((x+2,119,x+5,119), "#d0c19f")
    p.rectangle((199,131,210,148), PAPER, WALNUT)
    p.ellipse((201,133,207,139), RED)
    p.polygon([(200,144),(203,138),(206,141),(209,138),(209,145)], PLUM)
    p.line((201,146,207,146), WALNUT)


def leaf(s):
    s.panel(0,0,28,45,OAK,WALNUT)
    s.panel(3,3,25,30,"#ac9876",WALNUT)
    s.panel(5,5,23,27,"#9e896b","#b49f7d")
    s.line([(5,15),(13,6)],"#c4b698",2)
    s.line([(6,21),(18,7)],"#b7a989")
    for x in (3,16):
        s.panel(x,34,x+9,42,"#967052",WALNUT)
        s.line([(x+1,41),(x+8,41)],HONEY)
    s.panel(22,25,24,33,HONEY,WALNUT)
    s.line([(23,27),(19,27)],"#ecd094",2)


def build():
    b = Building("Front")
    b.ground((-159,-69,62,47))
    b.shadow(BODY)
    b.layer("RecordShop", BODY, solid=True)
    facade = Image.new("RGBA",(215,BASE+1))
    p = ImageDraw.Draw(facade)
    roof(p)
    wall(p)
    sign(p)
    display(p)
    entrance(p)
    left, bottom = b.project(BODY[0], BODY[3])
    b.layers[-1][1].alpha_composite(facade,(left,bottom-BASE))
    b.instance("SideBEntrance","res://buildings/side_b_records/entrance/SideBDoor.tscn",26,38)
    b.save(HERE,"SideBRecords","",inked_layers={"RecordShop"})
    swing_sheet((34,59),(2,12),leaf).save(HERE/"entrance/side_b_leaf.png")


if __name__ == "__main__":
    build()
