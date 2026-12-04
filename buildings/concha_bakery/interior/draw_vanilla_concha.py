"""Vanilla concha with converging curved cuts in its baked sugar crust."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(20,15))
    d=ImageDraw.Draw(im)
    d.ellipse((0,3,19,14),fill="#c79669",outline="#98785f")
    d.ellipse((0,0,19,12),fill="#e9cd9b",outline="#a98865")
    d.arc((2,1,16,11),188,270,fill="#f1ddaf")
    groove="#c59870"
    for path in [[(6,1),(9,2),(12,4),(14,7),(15,10)],
                 [(2,4),(5,4),(9,5),(12,7),(14,10)],
                 [(1,8),(4,7),(7,7),(11,8),(13,10)]]:
        d.line(path,fill=groove)
    d.line((4,12,9,13),fill="#d3a476")
    im.save(HERE/"vanilla_concha.png")


if __name__=="__main__":
    draw()
