"""Coast red wine with a burgundy capsule and a marlin paper label."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(12,26))
    d=ImageDraw.Draw(im)
    outline="#4c5d50"
    d.polygon([(4,1),(7,1),(7,8),(8,10),(10,12),(11,14),(11,23),
               (10,25),(1,25),(0,23),(0,14),(1,12),(3,10),(4,8)],
              fill="#687960",outline=outline)
    d.line([(2,14),(3,12),(4,11)],fill="#a4ad89")
    d.line((2,15,2,22),fill="#8f9c7c")
    d.line((9,13,10,22),fill="#596856")
    d.rectangle((4,1,7,6),fill="#925c5b",outline="#705153")
    d.rectangle((3,0,8,2),fill="#a66d65",outline="#705153")
    d.line((4,1,5,1),fill="#ba897d")
    d.rectangle((1,15,10,21),fill="#dec9a5")
    d.line((2,21,9,21),fill="#b69c79")
    d.line([(2,17),(4,18),(6,17),(8,18),(5,19),(4,18),(2,19)],fill="#b18d5d")
    im.save(HERE/"coast_red.png")


if __name__=="__main__":
    draw()
