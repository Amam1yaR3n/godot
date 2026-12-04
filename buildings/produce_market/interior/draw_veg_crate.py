"""Native layers for a 28-pixel reusable produce crate. Frames are empty, cabbage, greens and carrots."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (28, 19)
JADE, RIM, EDGE = "#789789", "#acb9a1", "#465f57"


def shell():
    back = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(back)
    d.rounded_rectangle((0,4,27,17), 2, fill=JADE, outline=EDGE)
    d.rectangle((2,6,25,13), fill="#576d60", outline="#638072")
    d.line((3,5,24,5), fill=RIM)
    front = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(front)
    d.rounded_rectangle((1,12,26,18), 1, fill=JADE, outline=EDGE)
    d.line((1,12,26,12), fill=EDGE)
    d.line((2,13,25,13), fill=RIM)
    for x in (4,11,18):
        d.line((x,15,x+4,15), fill="#4c675e")
    back.save(HERE/"veg_crate_back.png")
    front.save(HERE/"veg_crate_lip.png")


def cabbage(d):
    for x,y in ((2,3),(10,1),(17,4)):
        d.ellipse((x,y,x+9,y+9),fill="#a6b97c",outline="#61784e")
        d.polygon([(x+1,y+4),(x+4,y+6),(x+6,y+9),(x+2,y+8)],fill="#859d64")
        d.line([(x+4,y+7),(x+7,y+4),(x+8,y+4)], fill="#71885a")
        d.line([(x+2,y+3),(x+4,y+2),(x+6,y+2)],fill="#c5cc95")


def greens(d):
    for x,y in ((2,3),(9,2),(16,3)):
        for dx,dy in ((0,2),(3,-1),(6,1)):
            a,b=x+dx,y+dy
            d.polygon([(a,b+2),(a+1,b),(a+3,b),(a+4,b+3),(a+2,b+6),
                       (x+4,y+9)], fill="#67885d", outline="#47684d")
            d.line((a+1,b+2,a+2,b+3),fill="#93a777")
        d.line((x+4,y+7,x+5,y+10),fill="#bac49b",width=2)


def carrots(d):
    for x,y in ((5,3),(13,2),(2,8),(11,7)):
        d.polygon([(x,y+5),(x+7,y),(x+9,y+1),(x+9,y+3),(x+3,y+5)],
                  fill="#d99b5e",outline="#a26c47")
        d.line((x+3,y+4,x+7,y+2),fill="#edb87a")
        d.line((x+9,y+1,x+12,y),fill="#617c51")
        d.line((x+10,y+1,x+13,y+2),fill="#7d945e")


if __name__ == "__main__":
    shell()
    strip = Image.new("RGBA", (SIZE[0]*4, SIZE[1]))
    for frame, draw in enumerate((cabbage,greens,carrots), start=1):
        crop = Image.new("RGBA", SIZE)
        draw(ImageDraw.Draw(crop))
        strip.paste(crop,(frame*SIZE[0],0))
    strip.save(HERE/"veg_crate_goods.png")
