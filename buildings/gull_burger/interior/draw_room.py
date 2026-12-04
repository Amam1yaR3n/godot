"""Gull Burger's Citrus Road dining room, drawn in native room pixels."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import lettering

EDGE, RED, RED_EDGE = "#71594d", "#b96855", "#854f45"
CREAM, GOLD, STEEL = "#efdbc0", "#e9bb67", "#8a9b92"


def canvas(w, h):
    image = Image.new("RGBA", (w, h))
    return image, ImageDraw.Draw(image)


def checks(d, x, y, width, unit, rows):
    for row in range(rows):
        for col in range((width+unit-1)//unit):
            left = x + col*unit
            d.rectangle((left,y+row*unit,min(x+width-1,left+unit-1),y+(row+1)*unit-1),
                        fill=(CREAM,RED)[(col+row)%2])


def shell():
    im,d = canvas(400,259)
    d.rectangle((18,11,381,238),fill="#dcccb4",outline=EDGE)
    for row,y in enumerate(range(67,234,18)):
        for col,x in enumerate(range(23,377,29)):
            r,b = min(x+28,376),min(y+17,233)
            d.rectangle((x,y,r,b),fill=("#e2d3bc","#dfcfb8","#e1d1b9")[(row+2*col)%3])
            d.line((x,y,r,y),fill="#d4c3ab")
            d.line((x,y,x,b),fill="#d6c5ac")
    d.rectangle((20,14,379,68),fill=CREAM,outline=EDGE)
    for row,y in enumerate(range(21,56,8)):
        d.line((23,y,376,y), fill="#dfc8a9")
        for x in range(30+row%2*12,376,25):
            d.line((x,y+1,x,y+7),fill="#e3cdad")
    checks(d,22,56,356,5,2)
    d.rectangle((21,66,378,69),fill="#a78d73",outline="#947e69")
    # The seaside view is framed by three panes and two enamel pendant shades.
    d.rectangle((31,23,148,59),fill="#9e927d",outline=EDGE)
    d.rectangle((34,26,145,54),fill="#b6cebf",outline="#6c8279")
    d.rectangle((35,44,144,53),fill="#84a79d")
    d.polygon([(35,42),(48,40),(61,39),(73,42),(87,43),(35,46)],fill="#97aa88")
    d.line((44,49,61,49),fill="#afc4b1")
    d.line((111,47,125,47),fill="#abc1af")
    for x in (71,110):
        d.rectangle((x,26,x+2,54),fill="#768b7f")
    d.rectangle((29,55,150,59),fill="#cba780",outline="#967c60")
    for x in (52,129):
        d.line((x,23,x,30),fill=EDGE)
        d.polygon([(x-5,36),(x-3,32),(x-1,30),(x+1,30),(x+4,33),(x+5,36)],
                  fill=RED,outline=RED_EDGE)
        d.line((x-4,36,x+4,36),fill=GOLD)
    # An enamel medallion carries the same double-bent gull as the street sign.
    d.rounded_rectangle((154,20,226,53),radius=3, fill=RED,outline=RED_EDGE)
    d.rounded_rectangle((156,22,224,51),radius=2, outline="#dbad76")
    bird=[(171,25),(178,27),(184,31),(190,34),(198,29),(204,28),(210,30),
          (202,31),(196,35),(200,36),(194,36),(188,39),(177,39),(182,35),(177,32)]
    d.polygon(bird,fill=GOLD,outline="#946541")
    d.line([(173,26),(178,28),(184,32)], fill="#f4d294")
    lettering(SimpleNamespace(pen=d,point=lambda x,y:(x,y)),169,43,"GULL BURGER",CREAM)
    # Kitchen pass and striped valance. The right bay is reserved for the griddle.
    d.rectangle((231,25,328,61),fill=STEEL,outline=EDGE)
    d.rectangle((234,28,325,56),fill="#837e6e",outline="#646b60")
    for x in range(238,325,13):
        d.line((x,30,x,51),fill="#8b897a")
    d.rectangle((235,50,324,56),fill="#aab0a0",outline="#707c72")
    d.line((237,51,323,51),fill="#d0ceba")
    d.rectangle((229,56,330,61),fill=STEEL,outline="#65746b")
    d.line((231,57,328,57),fill="#d2d1bd")
    for x in range(230,329,8):
        d.rectangle((x,22,min(x+7,329),26),fill=(RED,CREAM)[((x-230)//8)%2])
    d.line((230,21,329,21), fill=RED_EDGE)
    d.line((230,27,329,27), fill="#af8b71")
    for x in (18,375):
        d.rectangle((x,13,x+6,238),fill=RED,outline=EDGE)
        d.line((x+2,17,x+2,235),fill="#d49577")
    d.rectangle((18,10,381,16),fill=RED,outline=RED_EDGE)
    d.line((20,12,379,12),fill="#d58d73")
    for x,r in ((18,246),(293,381)):
        d.rectangle((x,225,r,239),fill="#b69379",outline=EDGE)
        d.line((x+1,227,r-1,227), fill=CREAM,width=2)
    for x,r in ((30,124),(128,217),(304,369)):
        d.rectangle((x,218,r,225),fill="#aabeb2",outline="#74867e")
        d.line((x+2,219,r-2,219),fill="#d2d6c0")
    d.rectangle((247,228,292,240),fill="#b6afa0",outline="#918778")
    d.line((248,230,291,230),fill=CREAM)
    d.rounded_rectangle((247,208,292,222),2,fill="#b78267",outline="#976c55")
    for y in (211,218):
        d.line((250,y,289,y),fill="#d0a382")
    im.save(HERE/"room.png")


def fixtures():
    im,d = canvas(212,32)
    d.rounded_rectangle((1,3,210,30),2,fill="#dcbea0",outline=EDGE)
    checks(d,3,16,206,5,2)
    d.rectangle((2,27,209,30),fill="#a89682",outline="#8e806e")
    d.rounded_rectangle((0,0,211,13),2,fill="#ead2ac",outline=EDGE)
    d.line((2,1,209,1),fill="#f7e5c6")
    d.line((1,11,210,11),fill="#bb9672")
    d.line((2,13,209,13),fill="#926e54")
    im.save(HERE/"service_counter.png")
    im,d = canvas(156,19)
    for x in (7,74,144):
        d.rectangle((x,10,x+4,17),fill=STEEL,outline="#65736c")
    d.rounded_rectangle((0,0,155,13),2,fill="#d5ae7d",outline=EDGE)
    d.line((2,1,153,1),fill="#ecd1a6")
    d.rectangle((1,10,154,13),fill="#bc8f6b",outline="#927157")
    im.save(HERE/"window_bar.png")
    im,d = canvas(21,21)
    d.ellipse((3,14,17,20),fill=STEEL,outline="#627268")
    d.rectangle((8,7,12,17),fill="#8b9890",outline="#64746c")
    d.line((9,11,9,16),fill="#b9bfac")
    d.ellipse((0,1,20,10),fill=RED_EDGE,outline=EDGE)
    d.ellipse((0,0,20,8),fill=RED,outline=RED_EDGE)
    d.line((4,2,12,2),fill="#da9778")
    im.save(HERE/"stool.png")


if __name__ == "__main__":
    shell()
    fixtures()
