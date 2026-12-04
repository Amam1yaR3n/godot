"""Draw SUNMART's interior at game resolution. The concepts in art/ are design references."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
sys.path.insert(0, str(HERE.parent))
from commercial_pixel import CREAM, LIGHT, SAND, INK, TRIM, FRAME, GLASS, GLINT, GOLD
from draw_mart import wordmark, CORAL, DEEP

PAPER, RED, TEAL, PALE = "#faeace", "#a85e50", "#64877c", "#adc2af"
STEEL, DARK = "#76807b", "#414d4b"


def canvas(width, height):
    img = Image.new("RGBA", (width, height))
    return img, ImageDraw.Draw(img)


def brick(d, rect, color, edge=INK):
    d.rectangle(rect, color, edge)


def cart(d, x, y):
    d.line([(x,y),(x+2,y),(x+4,y+5),(x+9,y+5),(x+11,y+1),(x+3,y+1)], PAPER)
    d.point([(x+5,y+7),(x+9,y+7)], PAPER)


def floor_tile(variant):
    img, d = canvas(32,32)
    base = ["#d8cbb2", "#d5c8ae", "#dbceb6"][variant]
    d.rectangle((0,0,31,31), base)
    for x in (0,16):
        d.line((x,0,x,31), fill="#c4b79f")
        d.line((x+1,1,x+1,31), fill="#e0d4bb")
    for y in (0,16):
        d.line((0,y,31,y), fill="#c4b79f")
        d.line((1,y+1,31,y+1), fill="#e0d4bb")
    if variant:
        d.line((5,11,7,11), fill="#cfc2a9")
        d.point((23,23), "#e4d7bf")
    return img


def window(d, x, y, width):
    brick(d,(x,y,x+width,y+31),TRIM)
    brick(d,(x+2,y+2,x+width-2,y+27), "#b7c9bc", FRAME)
    d.rectangle((x+3,y+15,x+width-3,y+26), "#85a9a0")
    d.line((x+3,y+18,x+width-4,y+18), "#a8bfb0")
    d.polygon([(x+5,y+14),(x+13,y+10),(x+20,y+10),(x+27,y+14)], "#92ab95")
    d.polygon([(x+width-16,y+19),(x+width-11,y+12),(x+width-11,y+19)], LIGHT)
    d.line((x+width-17,y+20,x+width-9,y+20), "#687f73")
    for offset in (7,11):
        d.line((x+offset,y+9,x+offset+5,y+4), "#cbdacf")
    brick(d,(x+width//2,y+1,x+width//2+2,y+27), SAND, TRIM)
    brick(d,(x-1,y+28,x+width+1,y+31), LIGHT, TRIM)


def sign(d, x, y):
    pts=[(x+3,y),(x+107,y),(x+110,y+3),(x+110,y+20),(x+107,y+23),
         (x+3,y+23),(x,y+20),(x,y+3)]
    d.polygon(pts,DEEP,INK)
    d.rounded_rectangle((x+2,y+2,x+108,y+20),radius=2,fill="#f8e3b8",outline="#bb775e")
    d.rounded_rectangle((x+5,y+4,x+21,y+18),radius=2,fill=RED)
    cart(d,x+7,y+7)
    wordmark(d,x+25,y+4)


def room():
    img,d=canvas(400,259)
    # Southern shopfront steps out towards the street at the central vestibule.
    shell=[(1,2),(398,2),(398,228),(353,244),(225,244),(221,256),
           (178,256),(174,244),(46,244),(1,228)]
    d.polygon(shell,TRIM,INK)
    tiles=[floor_tile(i) for i in range(3)]
    paving=Image.new("RGBA",img.size)
    for y in range(56,259,32):
        for x in range(4,400,32):
            variant=(x//32*7+y//32*11)%9
            paving.paste(tiles[variant if variant<3 else 0],(x,y))
    mask=Image.new("L",img.size)
    ImageDraw.Draw(mask).polygon([(7,54),(392,54),(392,225),(351,239),(223,239),
        (218,253),(181,253),(176,239),(48,239),(7,225)],255)
    img.paste(paving,(0,0),mask)
    brick(d,(2,3,397,58),"#e3cdb0")
    d.rectangle((5,7,394,43), "#e9d5b9")
    for x in range(15,394,18):
        d.line((x,9,x,42), "#d8c3a8")
        d.line((x+1,9,x+1,42), "#eddcc4")
    brick(d,(4,43,395,55), "#cc927a", "#a77666")
    for x in range(11,392,9):
        d.line((x,46,x,53),"#bf8872")
    d.rectangle((5,43,394,44), "#eed5af")
    d.line((5,56,394,56), "#87786a")
    d.line((5,57,394,57), "#b49e83")
    d.line((7,59,392,59), "#c9b9a0")
    # Cap and inward-facing timber edge of each side wall.
    for left in (True,False):
        x=1 if left else 392
        brick(d,(x,4,x+6,226), "#cfb397")
        d.line((x+2,7,x+2,224), LIGHT)
        d.line((x+5,8,x+5,224), "#af937a")
    brick(d,(1,1,398,7), SAND)
    d.line((4,2,395,2),LIGHT)
    sign(d,131,10)
    window(d,91,9,34)
    # Rubber floor mat and the sill seen from the inside.
    d.rounded_rectangle((177,220,222,241), radius=2, fill=FRAME, outline="#62665a")
    d.rectangle((179,222,220,238), TEAL)
    for y in range(224,237,3):
        d.line((181,y,218,y), "#8ca99a")
    brick(d,(178,245,221,250),SAND,TRIM)
    d.line((179,246,220,246),PAPER)
    # The cutaway wall and jambs end at either edge of the walkable opening.
    for right in (False,True):
        def mirror(x): return 399-x if right else x
        def face(points,color,edge):
            d.polygon([(mirror(x),y) for x,y in points],color,edge)
        face([(1,220),(46,235),(173,235),(179,240),(179,250),(46,245),(1,230)],CORAL,INK)
        face([(1,218),(47,232),(173,232),(179,237),(176,240),(46,238),(1,223)],LIGHT,TRIM)
        x=mirror(176)
        brick(d,(x-2,233,x+2,249),SAND,INK)
    img.save(HERE/"room.png")


GOODS={
    "bag": ("#dfa85d","#faCF7C","#ad7953"),
    "box": ("#a3ae82","#cad0a3","#748568"),
    "bottle": ("#79a4ae","#bad1c9","#507c88"),
    "can": ("#ce8675","#e5ad93","#96695d"),
}


def goods(d, x, base, kind, muted=False):
    mid,hi,edge=GOODS[kind]
    if muted:
        mid,hi,edge={"bottle":("#85a5a3","#b9c7b6","#627d79"),
                     "can":("#bc8a76","#d5ae90","#8b7468")}[kind]
    y=base
    if kind=="bag":
        d.polygon([(x,y-11),(x+7,y-11),(x+7,y-8),(x+8,y-2),(x+7,y),
                   (x,y),(x-1,y-2),(x+1,y-8)], mid, edge)
        d.line((x+1,y-10,x+6,y-10),hi)
        d.polygon([(x+1,y-5),(x+4,y-7),(x+6,y-6),(x+3,y-3)],PAPER)
        d.line((x+1,y-1,x+6,y-1),CORAL)
    elif kind=="box":
        brick(d,(x,y-10,x+7,y),mid,edge)
        d.line((x+1,y-9,x+6,y-9),hi)
        d.rectangle((x+1,y-5,x+6,y-3),CREAM)
        d.line((x+3,y-5,x+4,y-6),edge)
    elif kind=="bottle":
        d.polygon([(x+2,y-12),(x+4,y-12),(x+4,y-9),(x+6,y-7),(x+6,y-1),
                   (x+5,y),(x+1,y),(x,y-1),(x,y-7),(x+2,y-9)],mid,edge)
        d.line((x+2,y-12,x+4,y-12),edge)
        d.line((x+1,y-7,x+1,y-5),hi)
        d.line((x+1,y-4,x+5,y-4),LIGHT)
    else:
        d.rounded_rectangle((x,y-8,x+6,y),radius=1,fill=mid,outline=edge)
        d.line((x+1,y-7,x+5,y-7),hi)
        d.line((x+2,y-3,x+4,y-4),CREAM)
        d.line((x+1,y-1,x+5,y-1),hi)


def checkout():
    img,d=canvas(114,52)
    brick(d,(4,30,109,51),TRIM)
    d.rounded_rectangle((2,17,111,47),radius=3,fill=CREAM,outline=INK)
    brick(d,(6,32,82,43),TEAL,FRAME)
    d.line((8,33,80,33),GLINT)
    for x in (11,15,19):
        d.line((x,37,x,40),FRAME)
    brick(d,(86,31,106,44),SAND,TRIM)
    brick(d,(92,34,101,36),STEEL,INK)
    d.rounded_rectangle((0,12,113,29),radius=3,fill=CORAL,outline=INK)
    d.rounded_rectangle((1,11,112,24),radius=3,fill=LIGHT,outline=TRIM)
    d.line((4,12,108,12),PAPER)
    d.line((3,25,110,25),"#e3a28b")
    # The scanner is flush with the worktop. The register is a separate fixture.
    brick(d,(38,14,47,19),DARK,STEEL)
    d.line((40,18,44,15),CORAL)
    img.save(HERE/"checkout.png")


def shelf():
    img,d=canvas(108,43)
    for x in (2,100):
        brick(d,(x,17,x+5,42),TEAL,FRAME)
    brick(d,(4,18,102,38),"#a18f75",TRIM)
    for x in range(8,48,10): goods(d,x,37,"box")
    for x in range(59,100,8): goods(d,x,37,"can")
    brick(d,(1,36,106,40),CREAM,INK)
    d.line((3,37,104,37),LIGHT)
    brick(d,(1,10,106,22),LIGHT,TRIM)
    for start,kind,count,step in [(5,"bag",3,10),(40,"box",3,9),(70,"bottle",2,8),(89,"can",2,8)]:
        for i in range(count):
            goods(d,start+i*step+1,13,kind)
        for i in range(count):
            goods(d,start+i*step,18,kind)
    brick(d,(1,19,106,23),CREAM,INK)
    for x in (10,45,73,93):
        brick(d,(x,20,x+6,22),CORAL,DEEP)
    for x in (0,103):
        brick(d,(x,12,x+4,39),TEAL,FRAME)
        d.line((x+1,14,x+1,36),GLINT)
    img.save(HERE/"stocked_shelf.png")


def cooler():
    img,d=canvas(88,79)
    for x in (6,75): brick(d,(x,73,x+6,78),STEEL,DARK)
    d.rounded_rectangle((0,1,87,76),radius=3,fill=CREAM,outline=INK)
    d.rounded_rectangle((1,0,86,11),radius=3,fill=LIGHT,outline=TRIM)
    d.line((4,2,82,2),PAPER)
    d.rectangle((2,10,85,12),CORAL)
    # Small printed ice crystal and inset flutes in the enamel header.
    d.line((9,3,9,8),TEAL)
    d.line((7,4,11,7),TEAL)
    d.line((7,7,11,4),TEAL)
    for x in range(63,80,3):
        d.line((x,4,x,6),SAND)
    for left in (4,45):
        brick(d,(left,15,left+37,65),TEAL,FRAME)
        brick(d,(left+2,17,left+35,62),"#77918a",DARK)
        for row,bottom in enumerate((31,46,60)):
            kind="bottle" if row==0 or row==1 and left==4 else "can"
            for x in range(left+4,left+31,8):
                goods(d,x,bottom,kind,True)
            d.line((left+3,bottom+1,left+34,bottom+1),GLINT)
        d.line((left+4,23,left+8,19),"#b9c9ba")
        d.line((left+8,23,left+11,20),"#acbfb4")
        x=left+33 if left==4 else left+2
        brick(d,(x,34,x+2,46),CREAM,FRAME)
    brick(d,(9,68,78,73),SAND,TRIM)
    for y in (69,71):
        d.line((13,y,74,y),"#777b6d")
    img.save(HERE/"cooler.png")


def display(empty=False):
    img,d=canvas(91,31)
    brick(d,(3,2,87,17),GLASS,FRAME)
    for x in (8,42,66):
        d.line((x,8,x+4,4),GLINT)
    d.line((45,3,45,15),FRAME)
    brick(d,(1,12,89,29),CREAM,INK)
    if not empty:
        for x in (7,17,27): goods(d,x,15,"box")
        for x in (40,48,56): goods(d,x,15,"bottle")
        for x in (70,78): goods(d,x,15,"can")
    brick(d,(0,16,90,20),LIGHT,TRIM)
    d.rectangle((3,21,87,27),CORAL)
    d.line((4,27,86,27),DEEP)
    for x in (10,48,77): d.line((x,19,x+4,19),RED)
    img.save(HERE/("window_fixture.png" if empty else "window_display.png"))


if __name__=="__main__":
    room()
    checkout()
    shelf()
    cooler()
    display()
    display(empty=True)
