"""Under-canopy baffle filters above the fryer, from art/fryer_hood_concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw


def draw():
    hood = Image.new("RGBA", (46, 12))
    d = ImageDraw.Draw(hood)
    rim, dark = "#706c60", "#535c55"
    d.polygon([(0,5),(4,0),(41,0),(45,4),(45,6),(43,7),(2,7),(0,6)],
              "#b6b2a3", rim)
    d.line((5,1,40,1), "#d2ccba")
    d.line([(2,4),(5,2),(12,2)], "#dbd3be")
    d.polygon([(2,6),(43,6),(42,11),(4,11)], "#858a7e", dark)
    for left in (5,17,29):
        d.rectangle((left,7,left+10,10), fill="#a4aa96", outline=rim)
        for x in (left+2,left+5,left+8):
            d.line((x+1,7,x,9), fill=dark)
    d.line((1,5,44,5), "#ded7c3")
    d.line((2,6,43,6), rim)
    hood.save(Path(__file__).with_name("fryer_hood.png"))


if __name__ == "__main__":
    draw()
