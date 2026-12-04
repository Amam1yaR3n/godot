"""Square amber rum decanter with a wood stopper and diamond label."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(16,22))
    d=ImageDraw.Draw(im)
    brown, edge="#b87f4f","#836751"
    d.polygon([(5,2),(10,2),(10,6),(13,6),(15,8),(15,19),(13,21),
               (2,21),(0,19),(0,8),(2,6),(5,6)],fill="#c3ac89",outline=edge)
    d.rectangle((2,9,13,18),fill=brown)
    d.line((2,10,2,16),fill="#ddab70")
    d.line((13,10,13,17),fill="#a87350")
    d.line((2,19,13,19),fill="#dfc49b")
    d.polygon([(7,9),(12,13),(8,18),(3,14)],fill="#ead4ac",outline="#a17d63")
    d.line([(5,14),(7,13),(9,14),(10,13)],fill="#ac7667")
    d.rectangle((5,1,10,3),fill="#ae8e69",outline=edge)
    d.line((6,1,9,1),fill="#cfab80")
    d.line((5,5,10,5),fill="#aa9479")
    d.line((2,8,5,7),fill="#ecdbb9")
    im.save(HERE/"amber_rum.png")


if __name__=="__main__":
    draw()
