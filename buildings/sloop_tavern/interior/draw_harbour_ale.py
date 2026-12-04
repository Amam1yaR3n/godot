"""Hand-sized half pint of amber ale in a dimpled glass tankard."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(19,18))
    d=ImageDraw.Draw(im)
    glass,edge="#cbb99b","#887968"
    d.rounded_rectangle((11,4,18,13),2,fill=glass,outline=edge)
    d.rectangle((14,7,15,10),fill=(0,0,0,0))
    d.line((15,5,16,5),fill="#f0dfc0")
    d.rounded_rectangle((1,2,13,17),3,fill=glass,outline=edge)
    d.rounded_rectangle((3,4,11,14),2,fill="#b57b48")
    d.line((3,7,3,12),fill="#e5b778")
    d.line((5,15,10,15),fill="#eed8ae")
    d.ellipse((0,0,14,6),fill="#e6d1a7",outline=edge)
    d.polygon([(2,4),(12,4),(11,6),(10,6),(10,8),(9,8),(8,6),(5,6)],
              fill="#eedbb2")
    d.point((5,2),fill="#fbebc6")
    d.point((9,3),fill="#ccb68f")
    im.save(HERE/"harbour_ale.png")


if __name__=="__main__":
    draw()
