"""Native front views of the street-corner newspaper box and shop-door rack."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from pixel_outline import ink_silhouette

STEEL = "#405c57"
PAPER = "#f2dfbc"
PAPER_EDGE = "#b4a88c"


def newspaper_box():
    im = Image.new("RGBA", (25, 32))
    d = ImageDraw.Draw(im)
    # Footplate, pedestal, then the folded-steel cabinet above them.
    d.rectangle((5,27,19,31), fill=STEEL)
    d.rectangle((6,28,18,29), fill="#86978a")
    d.rectangle((6,30,18,30), fill="#637d70")
    d.rectangle((9,20,15,28), fill=STEEL)
    d.rectangle((10,22,13,27), fill="#598277")
    d.line((10,24,10,27), fill="#729589")
    d.polygon([(1,4),(23,4),(23,21),(21,23),(4,23),(1,21)], fill=STEEL)
    d.rectangle((2,5,22,21), fill="#628d7f")
    d.rectangle((3,6,18,20), fill="#91aa96")
    d.rectangle((4,7,17,19), fill="#3e5654")
    # Leave some dark interior above a cream folded edition behind the glass.
    d.rectangle((6,9,16,18), fill=PAPER_EDGE)
    d.rectangle((5,10,15,19), fill=PAPER)
    d.rectangle((6,11,14,12), fill="#506779")
    d.rectangle((6,14,10,17), fill="#b4b4a5")
    d.polygon([(6,17),(8,15),(10,16),(10,17)], fill="#787d74")
    d.point((9,14),fill="#73796e")
    for y in (14,16,18):
        d.line((12,y,14,y), fill="#9a9280")
    d.line((6,18,10,18), fill="#a79b87")
    d.line((5,9,7,7), fill="#a5bcb0")
    d.rectangle((19,7,21,12), fill="#706c55")
    d.rectangle((19,7,20,11), fill="#d2b178")
    d.line((20,8,20,10), fill="#5c5e52")
    d.line((19,15,19,18), fill="#dfc593")
    d.point((20,18), fill=STEEL)
    # Horizontal cap with a shallow projected top and a separate folded lip.
    d.polygon([(1,0),(23,0),(24,1),(24,4),(0,4),(0,1)], fill="#756e61")
    d.rectangle((1,1,23,2),fill="#d4c9ad")
    d.line((1,1,20,1),fill="#e5dbc1")
    d.line((1,3,23,3),fill="#b9b19a")
    ink_silhouette(im, STEEL, {"#756e61":["#756e61","#d4c9ad","#e5dbc1","#b9b19a"]})
    return im


def periodical_rack():
    im = Image.new("RGBA", (29, 28))
    d = ImageDraw.Draw(im)
    # Two rear feet show through the opening below the front pocket.
    for x in (3,24):
        d.rectangle((x,4,x+1,24), fill="#535e53")
    d.line((3,3,25,3),fill=STEEL)
    d.rectangle((1,23,27,24),fill="#566d5d")
    # Rear editions protrude above the wooden lip of the top pocket.
    d.rectangle((4,0,13,12), fill=PAPER_EDGE)
    d.rectangle((5,1,12,11), fill="#86a7a0")
    d.polygon([(5,6),(7,4),(8,4),(10,6),(12,6),(12,7),(5,7)],fill=PAPER)
    d.rectangle((15,1,24,12),fill=PAPER_EDGE)
    d.rectangle((16,2,23,11),fill=PAPER)
    d.line((20,7,20,4),fill="#6f8974")
    d.line([(16,5),(18,3),(20,4),(21,3),(23,4)],fill="#648471")
    d.rectangle((2,8,26,10),fill="#896e54")
    d.line((3,8,25,8),fill="#d0af82")
    # Three large cover motifs survive at 1x: setting sun, surf and vinyl.
    for x,y,color in ((2,11,"#bf7664"),(10,10,"#7594a0"),(19,11,"#c9a359")):
        d.rectangle((x,y,x+7,20),fill=PAPER_EDGE)
        d.line((x+1,y,x+6,y),fill=PAPER)
        d.rectangle((x+1,y+1,x+6,19),fill=color)
    d.line((4,13,7,13),fill="#edcdad")
    d.ellipse((4,15,8,19),fill="#efbd83")
    d.line((3,18,6,18),fill="#996b59")
    d.line((12,12,15,12),fill=PAPER)
    d.polygon([(11,17),(13,16),(15,14),(16,14),(16,16),(14,16),(12,18)],fill="#e4d7b6")
    d.line((14,18,16,16),fill="#507d81")
    d.ellipse((21,14,26,19),fill="#495651")
    d.point((24,16),fill="#d6b278")
    for x in (0,26):
        d.rectangle((x,10,x+2,27),fill=STEEL)
        d.line((x+1,11,x+1,25),fill="#779180")
    d.rectangle((1,19,27,21),fill="#766752")
    d.rectangle((2,19,26,20),fill="#c7a579")
    d.point((3,20),fill="#8e795f")
    d.point((25,20),fill="#8e795f")
    ink_silhouette(im, "#505e52", {"#847c68":[PAPER,PAPER_EDGE]})
    return im


if __name__ == "__main__":
    newspaper_box().save(HERE / "newspaper_box.png")
    periodical_rack().save(HERE / "periodical_rack.png")
