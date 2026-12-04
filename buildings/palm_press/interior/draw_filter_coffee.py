"""Palm Press ceramic tasting cup, black coffee and saucer at hand-item scale."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA",(19,14))
    d = ImageDraw.Draw(im)
    edge, green, jade = "#63776c","#90aa91","#aec1a4"
    d.ellipse((0,8,16,13),fill=green,outline=edge)
    d.arc((1,8,15,12),5,175,fill="#ded7b5")
    d.rounded_rectangle((12,3,18,8),2,fill=jade,outline=edge)
    d.rectangle((14,5,16,6),fill=(0,0,0,0))
    d.polygon([(2,3),(14,3),(13,8),(11,10),(9,11),(5,10),(3,8)],
              fill=green,outline=edge)
    d.line((3,5,4,8),fill=jade)
    d.ellipse((2,0,14,5),fill="#e7ddba",outline=edge)
    d.ellipse((4,2,12,4),fill="#735640")
    d.line((5,2,8,2),fill="#b4875f")
    for x,y in ((6,6),(8,6),(10,6),(7,7),(8,8),(9,7)):
        d.point((x,y),fill="#e5c58d")
    im.save(HERE/"filter_coffee.png")


if __name__=="__main__":
    draw()
