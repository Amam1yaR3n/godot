"""Native room, dispensing counter and single-dose packages for Palm RX."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from draw_pharmacy import BRASS, CREAM, DEEP, GROUT, INK, JADE, MINT, WALNUT, bottle, carton, sign


def cross(p, x, y, radius, arm, fill, edge):
    contour = [(-arm,-radius),(arm,-radius),(arm,-arm),(radius,-arm),(radius,arm),
               (arm,arm),(arm,radius),(-arm,radius),(-arm,arm),(-radius,arm),
               (-radius,-arm),(-arm,-arm)]
    p.polygon([(x + dx, y + dy) for dx, dy in contour], fill, edge)


def drawer(p, x, y, w, h):
    p.rectangle((x,y,x+w,y+h), "#a97e59", WALNUT)
    p.line((x+1,y+1,x+w-1,y+1), fill="#c5986c")
    mid = x + w // 2
    p.rectangle((mid-2,y+2,mid+2,y+3), fill=BRASS)
    p.line((mid-2,y+4,mid+2,y+4), fill="#846346")


def alcove(p):
    outline = [(30,88),(30,44),(34,44),(34,38),(46,38),(46,29),
               (105,29),(105,38),(118,38),(118,44),(122,44),(122,88)]
    p.polygon(outline, fill="#d6c4a5", outline=INK)
    p.rectangle((34,44,118,86), "#85674f", WALNUT)
    p.rectangle((48,31,103,43), "#8f6d50", WALNUT)
    for x in range(54,94,10):
        p.line((x,34,x+7,40), fill="#b18a62")
        p.line((x+7,34,x,40), fill="#b18a62")
    for base in (59,74):
        p.rectangle((38,base-13,115,base), "#685a4c", WALNUT)
        p.line((37,base+1,116,base+1), fill="#d1b085")
        p.line((37,base+2,116,base+2), fill=WALNUT)
    for x,w,h in [(42,7,10),(52,8,12),(64,6,9),(80,7,11),(91,5,9),(101,6,10)]:
        bottle(p,x,59,w,h)
    for x in (42,53):
        bottle(p,x,74,7,10)
    for x,w in ((66,10),(79,13),(97,12)):
        carton(p,x,74,w,8,JADE)
    for x in (37,63,89):
        drawer(p,x,78,25,7)


def room():
    im = Image.new("RGBA", (400,259))
    p = ImageDraw.Draw(im)
    p.rectangle((15,17,385,239), "#c5b9a0", INK)
    p.rectangle((19,83,381,229), "#c5c3ac", DEEP)
    for row,y in enumerate(range(88,225,12)):
        for col,x in enumerate(range(24,377,19)):
            p.rectangle((x,y,min(376,x+17),min(223,y+10)),
                        fill=("#dbd0b7","#c1c3aa")[(row+col)%2])
    for y in range(24,82,6):
        for x in range(19-(y//6%2)*8,382,16):
            p.rectangle((max(x,19),y,min(381,x+14),y+4),fill="#e8d9bd")
    p.rectangle((17,18,383,24), "#a88466", WALNUT)
    p.line((19,20,382,20),fill="#ddc39b")
    p.rectangle((20,67,381,82), MINT, DEEP)
    for x in range(32,381,14):
        p.line((x,69,x,80), fill="#86a58e")
    p.line((20,68,381,68), fill=BRASS)
    p.line((21,83,380,83), fill=WALNUT)
    alcove(p)
    cross(p,200,32,11,4,CREAM,DEEP)
    cross(p,200,32,8,2,JADE,DEEP)
    sign(p,160,46)
    for x in (15,381):
        p.rectangle((x,17,x+4,239), "#b0987b", INK)
        p.line((x+1,19,x+1,236), fill="#dbc9ae")
    for left,right in ((16,256),(317,384)):
        p.rectangle((left,224,right,239), "#84a58f", DEEP)
        p.line((left+1,226,right-1,226), fill="#b9c8aa")
    p.rectangle((257,229,316,239), "#cbb99b", "#9c8973")
    p.line((258,234,315,234), fill=CREAM)
    p.rounded_rectangle((263,206,311,219), radius=2, fill="#a3775f", outline=WALNUT)
    p.rectangle((265,208,309,217), outline="#c7a17d")
    cross(p,287,212,3,1,"#dfc19a",None)
    im.save(HERE / "room.png")


def counter():
    im = Image.new("RGBA",(139,48))
    p = ImageDraw.Draw(im)
    p.rectangle((3,13,135,46), "#a07c60", WALNUT)
    p.rectangle((7,16,80,41), "#718079", "#594e45")
    for y in (26,38):
        for x,w in ((12,11),(26,13),(44,9),(57,15)):
            carton(p,x,y,w,7,JADE)
        p.line((9,y+1,78,y+1), fill="#ceab82")
        p.line((9,y+2,78,y+2), fill=WALNUT)
    p.line((9,23,14,18), fill="#b2bdb0")
    for y in (16,25,34):
        drawer(p,84,y,43,8)
    p.rectangle((2,43,136,47), "#aa8868", WALNUT)
    p.line((4,44,134,44), fill="#cfad86")
    for x in (3,130):
        p.rectangle((x,14,x+5,42), "#dfceb0", "#977c60")
        p.line((x+1,16,x+4,16), fill=BRASS)
    p.rounded_rectangle((0,0,138,14),radius=2,fill="#6c9380",outline=DEEP)
    p.rectangle((2,1,136,9),fill="#ecdab7",outline=MINT)
    p.line((2,11,136,11),fill="#9bb39b")
    im.save(HERE / "counter.png")


def medicines():
    pen = Image.new("RGBA",(19,8))
    p = ImageDraw.Draw(pen)
    p.rounded_rectangle((0,1,18,6),radius=2,fill="#e8d8ba",outline=INK)
    p.rectangle((2,1,6,6),fill="#c78b46",outline="#8a623f")
    p.line((2,2,5,2),fill="#f1bc70")
    p.line((14,2,14,5),fill=JADE)
    p.line((16,2,16,5),fill=JADE)
    p.line((9,3,11,3),fill=DEEP)
    p.line((10,2,10,4),fill=DEEP)
    pen.save(HERE / "adrenaline.png")
    foil = Image.new("RGBA",(14,11))
    p = ImageDraw.Draw(foil)
    p.polygon([(2,0),(13,0),(12,9),(11,10),(0,10),(1,2)], fill="#d8ceb9",outline="#736d60")
    p.line((3,1,12,1),fill=CREAM)
    p.line((2,8,10,8),fill="#b4ac96")
    p.ellipse((4,2,10,7), fill="#81a68a",outline=DEEP)
    p.line((6,3,8,3),fill="#d5e1b8")
    foil.save(HERE / "treatment.png")


if __name__ == "__main__":
    room()
    counter()
    medicines()
