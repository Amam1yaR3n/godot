"""GROVE shop shell and shallow shelf trays in native room coordinates."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from draw_market import DARK, HONEY, INK, JADE, TIMBER, fruit


def draw_room():
    image = Image.new("RGBA", (400, 259))
    d = ImageDraw.Draw(image)
    d.rectangle((18, 13, 381, 238), fill="#d3b995", outline=INK)
    # Honey-coloured floor, with quieter joins than the fruit stands.
    for row, y in enumerate(range(65, 238, 14)):
        for col, x in enumerate(range(23, 377, 23)):
            bounds = (x, y, min(x+22, 376), min(y+13, 237))
            d.rectangle(bounds, fill=("#e0c8a5", "#e3ccaa", "#dfc6a2")[(row*5+col*7)%3])
            d.line((x,y,bounds[2],y), fill="#cfb492")
            d.line((x,y,x,bounds[3]), fill="#d3bb99")
    d.rectangle((21, 16, 378, 65), fill="#ead4af")
    for y in (24, 32, 40):
        d.line((21, y, 378, y), fill="#d7bc96")
        d.line((21, y+1, 378, y+1), fill="#f1dcbb")
    d.rectangle((21, 48, 378, 67), fill="#81978a", outline="#566d61")
    for x in range(27, 377, 10):
        d.line((x,50,x,64), fill="#748c7e")
    for y, color in ((48, "#556e62"), (49,"#a6b3a0"), (65,"#64796b"), (67, "#53675b")):
        d.line((22,y,377,y),fill=color)
    # Rear window. The low island and water bands remain visible between mullions.
    d.rectangle((276,21,346,55), fill=JADE, outline=DARK)
    d.rectangle((279,24,343,51), fill="#bed3c8", outline="#5e7c73")
    d.polygon([(280,41),(289,37),(294,37),(301,40),(311,40),(322,35),
               (331,37),(342,33),(342,46),(280,46)], fill="#97ad92")
    d.rectangle((280,43,342,50), fill="#86aaa2")
    d.line((289,46,300,46), fill="#b3c9b9")
    d.line((323,48,335,48), fill="#acc2b2")
    for x in (301,322):
        d.rectangle((x,24,x+1,51), fill="#668578")
    d.line((279,34,343,34), fill="#739083")
    d.rectangle((274,53,348,56), fill=JADE, outline=DARK)
    # Posts, fascia, front curb and cut-down display glazing.
    for x in (18, 375):
        d.rectangle((x,14,x+6,238), fill="#ab8765", outline=INK)
        d.line((x+2,16,x+2,235),fill="#d2b48a")
    d.rectangle((18,10,381,16),fill="#a97c5f",outline=INK)
    d.line((20,12,379,12),fill="#d9b48a")
    for left,right in ((18,64),(113,381)):
        d.rectangle((left,227,right,239),fill="#778b7e",outline=DARK)
        d.rectangle((left,225,right,229),fill="#dfc39e",outline="#99846d")
    for left,right in ((155,248),(252,349)):
        d.rectangle((left,220,right,226), fill="#adc0ae",outline="#758c7d")
        d.line((left+2,221,right-2,221),fill="#d5dbc1")
    d.rectangle((65,229,112,239), fill="#b7ad98",outline="#897c69")
    d.line((66,231,111,231), fill="#ebd8b7")
    d.rounded_rectangle((68,208,109,222),radius=2,fill="#ae926d",outline="#887258")
    for y in (211,215,219):
        d.line((71,y,106,y),fill="#c4a881")
    image.save(HERE/"room.png")


def shelf_tray(name, kinds):
    image = Image.new("RGBA", (43, 16))
    d = ImageDraw.Draw(image)
    d.rectangle((0,5,42,15), fill=TIMBER, outline=INK)
    for row, y in enumerate((5,8)):
        for index,x in enumerate((6,14,22,30,36)):
            fruit(d, x+row, y, kinds[index], (index+row)%3)
    d.rectangle((0,10,42,15), fill=TIMBER, outline=INK)
    d.line((1,11,41,11), fill=HONEY)
    for x in (3,39):
        d.point((x,13), fill="#86684f")
    image.save(HERE/(name+".png"))


if __name__ == "__main__":
    draw_room()
    shelf_tray("citrus_tray", ["orange"]*3+["mango"]*2)
    shelf_tray("melon_tray", ["melon"]*2+["slice","banana","banana"])
