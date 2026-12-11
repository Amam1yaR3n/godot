from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import pixel_lettering


def draw():
    plaque = Image.new("RGBA", (92, 18))
    d = ImageDraw.Draw(plaque)
    d.rounded_rectangle((0,0,91,17),4, fill="#b4745e",outline="#805b4c")
    d.rounded_rectangle((2,2,89,15),3, outline="#daae85")
    d.line((5,1,86,1),"#e0bc9e")
    d.polygon([(7,8),(9,6),(13,5),(17,6),(19,8),(18,11),(15,13),(11,13),(7,11)],
              "#f5e1be", "#976e52")
    d.ellipse((10,6,16,11), fill="#e5ac58", outline="#c39056")
    d.point((12,7),"#f4d68f")
    pixel_lettering(d,30,6,"EGG & RYE","#fae8c7")
    for x in (4,87):
        d.point((x,8), "#815f4f")
    plaque.save(HERE / "wall_plaque.png")


if __name__ == "__main__":
    draw()
