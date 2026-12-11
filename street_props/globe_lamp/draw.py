"""Opal-glass pedestrian lamp with a cast-metal foot."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (44, 76)


def draw():
    im=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(im)
    ink="#455a54"
    d.rectangle((10,18,13,61),fill=ink)
    d.line((11,18,11,61),fill="#849b89")
    d.line((12,19,12,61),fill="#637d71")
    d.polygon([(9,56),(14,56),(14,60),(16,63),(17,67),(15,69),
               (8,69),(6,67),(7,62),(9,60)],fill="#62796c",outline=ink)
    d.line((8,64,10,60),fill="#95a38c")
    d.line((8,66,15,66),fill="#b8a17a")
    d.rectangle((9,18,14,22),fill="#978064",outline="#655e51")
    d.polygon([(6,15),(17,15),(16,19),(13,20),(10,20),(8,19)],
              fill="#b69c73",outline="#706452")
    d.ellipse((4,1,19,17),fill="#d7cbb4",outline="#736d60")
    d.ellipse((5,2,17,15),fill="#ede1c8")
    d.ellipse((7,4,11,7),fill="#fff2d8")
    # Part of a concert handbill remains folded around the shaft.
    d.rectangle((10,39,13,44),fill="#adad94")
    d.line((10,39,12,39),fill="#d3c7a7")
    d.line((11,41,13,41),fill="#ad8170")
    d.point((13,44),fill=ink)
    im.save(HERE/"sprite.png")
    emission=Image.new("RGBA",SIZE)
    ImageDraw.Draw(emission).ellipse((5,2,18,16),fill="#ffe2ad")
    emission.save(HERE/"glass.png")
    shadow=Image.new("RGBA",SIZE)
    d=ImageDraw.Draw(shadow)
    d.line((11,67,35,72),fill=(62,64,55,55),width=3)
    d.ellipse((30,68,43,75),fill=(62,64,55,50))
    d.ellipse((6,65,18,70),fill=(62,64,55,64))
    shadow.save(HERE/"shadow.png")


if __name__ == "__main__":
    draw()
