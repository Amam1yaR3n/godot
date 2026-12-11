"""Two layouts for the copper cup and enamel lettering above different counters."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import pixel_lettering


def draw_cup(d, x, y):
    d.rounded_rectangle((x+12,y,x+18,y+6),2,outline="#926547",width=2)
    d.polygon([(x,y),(x+12,y),(x+12,y+4),(x+10,y+7),(x+3,y+7),(x,y+4)],
              "#b47a51", "#84583f")
    d.line((x+2,y+1,x+10,y+1), "#e2b183")
    d.line((x+2,y+2,x+2,y+4), "#d69b6a")
    d.line((x-2,y+8,x+15,y+8), "#a98262")


def draw(height, title_at, cup_at, filename):
    plaque = Image.new("RGBA", (82, height))
    d = ImageDraw.Draw(plaque)
    d.rounded_rectangle((0,0,81,height-1),4,fill="#b98862",outline="#765a49")
    d.rounded_rectangle((2,2,79,height-4),3,fill="#efd8b5",outline="#aa805d")
    d.line((5,1,75,1), "#e2b588")
    for x in (5,76):
        d.point((x,(height-1)//2), "#9c8063")
    pixel_lettering(d,*title_at,"COPPER CUP","#79543f")
    draw_cup(d,*cup_at)
    plaque.save(HERE / filename)


if __name__ == "__main__":
    draw(26,(21,5),(33,13),"wall_plaque.png")
    draw(18,(32,6),(10,4),"horizontal_plaque.png")
