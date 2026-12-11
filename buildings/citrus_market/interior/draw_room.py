"""Old Market's tiled hall, slatted citrus island and front display windows."""
from pathlib import Path
from types import SimpleNamespace
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering

SAGE, DARK, TRIM = "#8d9c78", "#626f58", "#8d775f"
CREAM, LIGHT, ORANGE = "#e6cfac", "#f3e2bf", "#dc984e"


def badge(d, x, y):
    d.ellipse((x-9,y-6,x+9,y+8), fill=ORANGE,outline="#956b41")
    d.line([(x-6,y-2),(x-4,y-4),(x-2,y-4)],fill="#f2bd73")
    d.polygon([(x,y-6),(x-5,y-7),(x-9,y-12),(x-3,y-11),(x+1,y-8)],
              fill=SAGE,outline=DARK)
    d.polygon([(x,y-6),(x+2,y-11),(x+8,y-12),(x+5,y-8)],fill="#83916a",outline=DARK)


def room():
    image = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(image)
    d.rectangle((10,9,389,241),fill="#d8c4a3",outline=TRIM)
    for row,y in enumerate(range(64,237,16)):
        for col,x in enumerate(range(15,386,22)):
            r,b=min(x+21,385),min(y+15,236)
            d.rectangle((x,y,r,b),fill=("#e0ccac","#e2cfb0","#dfcaab")[(row+2*col)%3])
            d.line((x,y,r,y),fill="#cfb99b")
            d.line((x,y,x,b),fill="#d1bda1")
    d.rectangle((12,13,387,65),fill=CREAM,outline=TRIM)
    # Warm subway tiles in the deli, tongue-and-groove wainscoting in the produce aisle.
    for y in range(19,61,9):
        d.line((15,y,385,y),fill="#dbc2a0")
        for x in range(17+((y//9)%2)*10,385,22):
            d.line((x,y+1,x,y+8),fill="#ddc6a5")
    d.rectangle((14,51,218,66),fill=SAGE,outline=DARK)
    for x in range(18,218,10):
        d.line((x,54,x,64),fill="#7d8d70")
    d.line((15,52,217,52),fill="#b5be98")
    d.line((218,62,385,62),fill="#cc985f",width=2)
    d.rounded_rectangle((151,16,216,50),3,fill="#f3e3c4",outline=TRIM)
    d.rounded_rectangle((153,18,214,48),2,outline="#c4ad86")
    badge(d,183,31)
    lettering(SimpleNamespace(pen=d,point=lambda x,y:(x,y)),158,41,"CITRUS MARKET",DARK)
    # The orange valance follows the deli window on the street facade.
    for i,x in enumerate(range(224,372,10)):
        r=min(x+9,372)
        color=("#d59557","#efcf9f")[i%2]
        d.rectangle((x,19,r,25),fill=color)
        d.rounded_rectangle((x,23,r,30),2,fill=color,outline=("#b88253","#c9ab85")[i%2])
    d.line((224,19,372,19),fill="#9e7856")
    d.rounded_rectangle((15,10,386,15),1,fill=SAGE,outline=DARK)
    d.line((17,11,384,11),fill="#b3bc99")
    for x in (10,383):
        d.rectangle((x,9,x+6,240),fill="#a29072",outline="#756750")
        d.line((x+2,15,x+2,236),fill="#dbc7a4")
    for left,right in ((10,171),(230,389)):
        d.rectangle((left,226,right,241),fill=SAGE,outline=DARK)
        d.line((left+2,228,right-2,228),fill="#c4c8a7")
    for left,right in ((22,85),(88,153),(247,306),(309,376)):
        d.rectangle((left,218,right,226),fill="#a9bdb0",outline="#778b7c")
        d.line((left+2,220,right-2,220),fill="#d8d9bf")
    d.rectangle((172,229,229,240),fill="#adae9e",outline="#878875")
    for x in (174,224):
        d.line((x,231,x,238),fill="#ceceba",width=2)
    d.rounded_rectangle((177,209,224,223),2,fill="#97a088",outline="#74816b")
    for y in (212,219):
        d.line((181,y,220,y),fill="#acb398")
    image.save(HERE/"room.png")


def fruit_island():
    image=Image.new("RGBA",(113,34))
    d=ImageDraw.Draw(image)
    for x in (5, 99):
        d.rectangle((x, 24, x+8, 33), fill="#a6805e", outline=TRIM)
        d.line((x+1, 29, x+7, 29), fill="#bc9670")
    d.rectangle((3, 10, 109, 29), fill="#839178", outline=DARK)
    for x in range(7, 108, 10):
        d.line((x, 13, x, 27), fill="#667a65")
        d.line((x+1, 15, x+1, 25), fill="#929f87")
    d.line((5, 28, 107, 28), fill="#677961")
    d.polygon([(4,0),(108,0),(112,7),(112,11),(109,14),
               (3,14),(0,11),(0,7)], fill="#cba575", outline=TRIM)
    d.line((5,1,106,1), fill="#e6c493")
    d.line((3,8,109,8), fill="#e0bb87")
    d.line((2,11,110,11), fill="#aa8057")
    for x in (16, 61, 87):
        d.line((x,5,x+8,5), fill="#c09868")
    image.save(HERE/"fruit_island.png")


if __name__ == "__main__":
    room()
    fruit_island()
