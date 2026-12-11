from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import pixel_lettering


def draw():
    plaque = Image.new("RGBA", (73, 34))
    d = ImageDraw.Draw(plaque)
    d.rounded_rectangle((0,0,72,33),3,fill="#b76955",outline="#805246")
    d.rounded_rectangle((2,2,70,30),3,outline="#dba877")
    d.line((4,1,67,1),"#dfab82")
    silhouette=[(15,5),(23,7),(29,10),(36,14),(44,9),(50,8),(57,10),
                (49,11),(43,15),(47,16),(40,16),(34,19),(22,19),(27,15),(22,12)]
    d.polygon(silhouette, "#e9b76d", outline="#93633f")
    d.line([(17,6),(23,8),(29,11)], "#f3d591")
    d.line([(36,15),(45,10),(50,9)], "#f3cf89")
    pixel_lettering(d,15,23,"GULL BURGER","#f5dfb7")
    plaque.save(HERE / "wall_plaque.png")


if __name__ == "__main__":
    draw()
