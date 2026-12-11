"""Gull Burger's Citrus Road dining room, drawn in native room pixels."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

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


def sea_window():
    window, d = canvas(122, 37)
    d.rectangle((2,0,119,36),fill="#9e927d",outline=EDGE)
    d.rectangle((5,3,116,31),fill="#b6cebf",outline="#6c8279")
    d.rectangle((6,21,115,30),fill="#84a79d")
    d.polygon([(6,19),(19,17),(32,16),(44,19),(58,20),(6,23)],fill="#97aa88")
    d.line((15,26,32,26),fill="#afc4b1")
    d.line((82,24,96,24),fill="#abc1af")
    for x in (42, 81):
        d.rectangle((x,3,x+2,31),fill="#768b7f")
    d.rectangle((0,32,121,36),fill="#cba780",outline="#967c60")
    return window


def shell(output=HERE/"room.png", window_left=29):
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
    im.alpha_composite(sea_window(), (window_left, 23))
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
    im.save(output)


def fixtures():
    lamp, d = canvas(18, 19)
    d.ellipse((5,0,12,3), fill="#83988d", outline="#5b7569")
    d.line((8,3,8,9),fill="#647c70")
    d.line((9,3,9,9),fill="#96a491")
    d.polygon([(0,14),(3,11),(6,10),(7,8),(10,8),(11,10),
               (14,11),(17,14),(17,16),(0,16)],fill="#78988a",outline="#577569")
    d.line((4,12,7,11),fill="#abc0a8")
    d.ellipse((0,14,17,18), fill="#e5d3af", outline="#718476")
    d.line((6,16,10,16),fill="#f0dfba")
    lamp.save(HERE/"pendant_shade.png")

    im,d = canvas(212,32)
    d.rounded_rectangle((2,6,209,31),2,fill="#e3cfb2",outline=EDGE)
    d.rectangle((3,26,208,30), fill="#a5a397",outline="#86867b")
    for left in (5,55,106,157):
        d.rectangle((left,17,left+47,25),fill="#e6d8c0",outline="#b7a991")
        d.point((left+3,20),fill="#b3a38c")
    checks(d,3,13,206,4,1)
    d.polygon([(0,8),(5,0),(206,0),(211,8),(210,12),(2,12)],
              fill="#e7d5b6",outline=EDGE)
    d.line((6,1,204,1),fill="#f7e5c6")
    d.line((3,9,208,9),fill="#f2debb")
    d.line((3,11,208,11),fill="#bca184")
    im.save(HERE/"service_counter.png")

    im,d = canvas(156,19)
    for x in (8,73,141):
        d.polygon([(x,8),(x+7,8),(x+6,14),(x+2,18),(x,18)],
                  fill=STEEL,outline="#65736c")
        d.line((x+2,11,x+2,15),fill="#b8c3b3")
    d.polygon([(0,5),(4,0),(151,0),(155,5),(155,10),(153,12),
               (2,12),(0,10)],fill="#caa175",outline=EDGE)
    d.line((4,1,151,1),fill="#eac69a")
    d.line((2,7,153,7),fill="#dfb885")
    d.line((3,10,152,10),fill="#ae8460")
    im.save(HERE/"window_bar.png")

    im,d = canvas(21,21)
    d.ellipse((2,14,18,20),fill="#9aa39b",outline="#65736c")
    d.arc((4,15,16,19),172,265,fill="#c7ccbc")
    d.rectangle((8,8,12,17),fill="#9da69d",outline="#6c7971")
    d.line((9,10,9,16),fill="#d3d4c1")
    d.ellipse((0,2,20,12),fill="#9e6356",outline="#835548")
    d.ellipse((0,0,20,9),fill="#c57c68",outline="#8e594d")
    d.arc((1,1,19,9),12,166,fill="#e4c29e")
    d.line((5,2,10,2),fill="#dd9f83")
    im.save(HERE/"stool.png")


if __name__ == "__main__":
    shell()
    fixtures()
