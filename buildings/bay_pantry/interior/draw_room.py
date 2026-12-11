"""Saltmeadow Road grocery. Rebuild the native room shell and street-window fixture."""
from pathlib import Path
from types import SimpleNamespace
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import lettering

PINE, EDGE, MINT = "#708d7d", "#526b5e", "#adc2aa"
WOOD, JOIN, HONEY = "#b29270", "#806c58", "#d9b98c"


def shop_sign(d, x, y):
    outline = [(-29, 0), (-27, -3), (-10, -4), (-6, -8), (6, -8), (10, -4),
               (27, -3), (29, 0), (29, 10), (26, 12), (-26, 12), (-29, 10)]
    d.polygon([(x+dx,y+dy) for dx,dy in outline], fill="#d0ad78", outline=JOIN)
    d.polygon([(x+round(dx*.93),y+round(dy*.80)) for dx,dy in outline],
              fill="#486854", outline="#7f8064")
    d.ellipse((x-2,y-5,x+2,y-1), fill="#d6a25f")
    d.line((x,y-5,x+3,y-6), fill=MINT)
    lettering(SimpleNamespace(pen=d, point=lambda a,b: (a,b)), x-20, y+3, "BAY PANTRY", "#f7dfaa")


def room():
    image = Image.new("RGBA", (400,259))
    d = ImageDraw.Draw(image)
    d.rectangle((37,17,362,239), fill=WOOD, outline=JOIN)
    # Staggered board ends, with the grain kept below the contrast of the stock.
    boards = ["#d9b78e", "#dec097", "#dcbb94", "#e1c39a"]
    for row,y in enumerate(range(70,226,9)):
        bottom = min(y+8,225)
        for col,x in enumerate(range(42-(row*27)%73,359,73)):
            left, right = max(x,42), min(x+72,358)
            d.rectangle((left,y,right,bottom), fill=boards[(row+col)%4])
            d.line((left,bottom,right,bottom), fill="#cbab87")
            if left == x:
                d.line((x,y,x,bottom), fill="#c6a582")
            if right-left > 44 and (col+row)%3 == 0:
                d.line((left+9,y+4,left+23,y+4), fill="#d3b38b")
    d.rectangle((41,21,358,71), fill="#e8d4b1")
    for y in (29,39,49):
        d.line((42,y,357,y), fill="#d2bc9d")
        d.line((42,y+1,357,y+1), fill="#f0ddc0")
    d.rectangle((42,54,357,70), fill=PINE, outline=EDGE)
    for x in range(47,357,9):
        d.line((x,57,x,67), fill="#617e6e")
    d.line((43,55,356,55), fill=MINT)
    d.line((42,70,357,70), fill=JOIN, width=2)
    d.rectangle((38,17,361,21), fill=PINE, outline=EDGE)
    d.line((40,18,359,18), fill=MINT)
    for x in (37,357):
        d.rectangle((x,17,x+5,239),fill=WOOD,outline=JOIN)
        d.line((x+1,22,x+1,234), fill=HONEY)
    for l,r in ((38,265),(311,361)):
        d.rectangle((l,224,r,239), fill=PINE, outline=EDGE)
        d.line((l+1,226,r-1,226), fill=MINT)
        d.line((l+2,237,r-2,237), fill="#628071")
    d.rectangle((266,227,310,238),fill="#b29e80",outline=JOIN)
    d.line((268,230,308,230),fill="#e5d0aa",width=2)
    d.rounded_rectangle((268,204,308,218),2,fill="#8c9c83",outline=EDGE)
    d.rectangle((271,207,305,215),outline="#afba9b")
    image.save(HERE/"room.png")


def display_window():
    # Seen from the aisle, the transom and low sill frame the two merchandise bays.
    image = Image.new("RGBA", (128,37))
    d = ImageDraw.Draw(image)
    for x in (1, 120):
        d.rectangle((x, 3, x+6, 33), fill=PINE, outline=EDGE)
        d.line((x+2, 6, x+2, 29), fill=MINT)
    d.polygon([(0,4),(4,0),(123,0),(127,4),(127,8),(0,8)],
              fill="#dbc69e", outline=JOIN)
    d.line((4,2,123,2),fill="#eeddb9")
    d.line((2,7,125,7),fill="#b59873")
    for x in (7, 117):
        d.line((x,1,x-2,4,x-2,7),fill="#ad9471")
    d.polygon([(6,22),(120,22),(126,27),(126,31),(1,31),(1,27)],
              fill="#b58c67",outline=JOIN)
    d.line((5,26,122,26),fill="#d9b68b")
    d.rectangle((2,29,125,34),fill="#d6bf96",outline=JOIN)
    d.line((4,30,123,30),fill="#e8d5af")
    for x in (2,118):
        d.rectangle((x,29,x+6,36),fill="#c8ad87",outline=JOIN)
        d.point((x+3,32),fill="#9e825f")
    image.save(HERE/"display_window.png")


if __name__ == "__main__":
    room()
    display_window()
