"""Native shell of the Cape Retail Walk supermarket."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import lettering

FLOOR, JOINT = "#d6ccba", "#c5bcab"
GREEN, DEEP, SAGE = "#8fa287", "#5d7463", "#bac6a6"
CREAM, GOLD = "#efe1ba", "#bda780"


def draw():
    image = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(image)
    shell = [(6,44),(33,14),(394,14),(394,240),(6,240)]
    d.polygon(shell, fill=FLOOR, outline="#867d6b")
    for y in range(70,233,25):
        d.line((11,y,389,y),fill=JOINT)
    for x in range(17,390,30):
        d.line((x,70,x,232),fill=JOINT)
    # Two continuous floor inlays run from the thresholds to the perimeter lanes.
    for shift,tone in [(0,"#8f9e83"),(3,"#a7b39a")]:
        d.line([(177-shift,229),(177-shift,76+shift),(39+shift,76+shift),
                (17+shift,98+shift),(17+shift,222-shift),(163,222-shift)],fill=tone)
        d.line([(222+shift,229),(222+shift,76+shift),(376-shift,76+shift),
                (383-shift,84+shift),(383-shift,222-shift),(237,222-shift)],fill=tone)
    d.polygon([(8,45),(34,16),(391,16),(391,68),(35,68),(8,97)],
              fill="#e7d8be",outline="#9a947f")
    for i,y in enumerate(range(24,68,8)):
        d.line((35,y,389,y),fill="#cfc3ae")
        for x in range(39+12*(i%2),390,24):
            d.line((x,y+1,x,y+6),fill="#d9cbb6")
        d.line((10,y+27,34,y),fill="#c5baa7")
    d.line([(8,94),(33,67),(390,67)],fill=DEEP,width=3)
    d.line([(8,91),(33,64),(390,64)],fill="#9da98d",width=2)
    d.polygon([(6,43),(32,14),(393,14),(393,21),(35,21),(10,50),(6,50)],
              fill=GREEN,outline=DEEP)
    d.line([(8,44),(33,16),(390,16)],fill=SAGE)
    for x in (57,117,276,353):
        d.rectangle((x,17,x+8,23),fill=GREEN,outline=DEEP)
    plaque = [(157,30),(166,30),(170,26),(187,26),(193,20),(205,20),(212,26),
              (229,26),(234,30),(243,30),(246,33),(246,45),(153,45),(153,33)]
    d.polygon(plaque,fill=CREAM,outline=DEEP)
    d.line((156,43,243,43),fill=GOLD)
    d.ellipse((195,23,204,29),fill="#bf7359",outline="#97614c")
    d.line([(195,22),(198,24),(201,23),(203,21)],fill=DEEP)
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),176,34,"FRESH MARKET","#526e56")
    for x in (6,389):
        d.rectangle((x,46 if x==6 else 15,x+4,239),fill="#bcb6a1",outline="#8b8c79")
        d.line((x+1,49 if x==6 else 22,x+1,231),fill="#e8dcc0")
    for left,right in ((7,167),(232,392)):
        d.rectangle((left,224,right,240),fill="#d2c4a9",outline="#908b76")
        d.line((left+1,226,right-1,226),fill="#f0e3c7")
        d.line((left+2,237,right-2,237),fill=GREEN,width=2)
        for x in range(left+11,right-22,33):
            d.rectangle((x,218,x+29,226),fill="#a2b8a8",outline=DEEP)
            d.line((x+2,220,x+26,220),fill="#cfdbbf")
    d.rectangle((168,229,231,239),fill="#b6b8a7",outline="#818c7a")
    for y in (231,235):
        d.line((170,y,229,y),fill="#e0deca")
    d.rounded_rectangle((174,211,225,225),2,fill="#90a68e",outline=DEEP)
    for y in (214,217,220,223):
        d.line((177,y,222,y),fill="#adba9e")
    image.save(HERE/"room.png")


if __name__ == "__main__":
    draw()
