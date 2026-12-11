from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import pixel_lettering


def draw():
    plaque = Image.new("RGBA", (100, 15))
    d = ImageDraw.Draw(plaque)
    d.rounded_rectangle((0,0,99,14),3,fill="#dfc9a4",outline="#715f50")
    d.rounded_rectangle((2,2,97,12),2,outline="#b3916d")
    pixel_lettering(d,22,5,"MARLIN LIQUORS","#795450")
    for x in (5,94):
        d.point((x,7),"#917258")
    plaque.save(HERE / "wall_plaque.png")

    fish = Image.new("RGBA", (53, 18))
    d = ImageDraw.Draw(fish)
    profile=[(0,8),(6,11),(3,6),(7,7),(10,9),(16,6),(19,0),(23,5),
             (33,5),(39,8),(52,5),(41,10),(35,12),(22,14),(17,17),
             (17,14),(8,13),(2,17),(4,12)]
    d.polygon(profile, "#748f84", "#526b64")
    d.line([(8,10),(18,9),(26,7),(33,7)], "#97ab94")
    d.line([(10,11),(20,12),(31,10),(39,8)], "#d0c89e")
    d.point((35,7), "#475b56")
    fish.save(HERE / "marlin_crest.png")


if __name__ == "__main__":
    draw()
