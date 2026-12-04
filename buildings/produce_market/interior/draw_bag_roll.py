"""Counter-mounted produce bag roll, full and nearly spent on the same axle."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, METAL = "#53665f", "#869b8c"
FILM, SHADE, FOLD = "#eee4cb", "#bcb7a5", "#918a78"


def dispenser(low):
    image = Image.new("RGBA",(22,18))
    d = ImageDraw.Draw(image)
    d.rectangle((1,9,20,11),fill=METAL,outline=EDGE)
    for x in (0,19):
        d.rounded_rectangle((x,5,x+2,13),1,fill=METAL,outline=EDGE)
        d.point((x+1,7),fill="#c1c8b4")
    d.line((2,7,19,7),fill="#746a53",width=2)
    top,bottom = (5,9) if low else (2,11)
    d.rounded_rectangle((3,top,18,bottom),2,fill=FILM,outline=FOLD)
    d.line((5,top+1,15,top+1),fill="#faf1d9")
    d.ellipse((14,top,19,bottom),fill=SHADE,outline=FOLD)
    d.line((17,6,17,8),fill="#9a7957")
    end = 13 if low else 16
    d.polygon([(4,bottom-1),(15,bottom-1),(15,end-2),(12,end),
               (4,end)], fill=FILM,outline=FOLD)
    d.line((5,bottom,13,bottom),fill=SHADE)
    d.line((5,bottom+1,5,end-1),fill="#faf1da")
    return image


if __name__ == "__main__":
    strip = Image.new("RGBA",(44,18))
    for i in range(2):
        strip.paste(dispenser(bool(i)),(i*22,0))
    strip.save(HERE/"bag_roll.png")
