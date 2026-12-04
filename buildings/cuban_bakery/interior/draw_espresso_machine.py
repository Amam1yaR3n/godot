"""Draw the twin-group espresso machine and its counter service cups."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (37, 31))
d = ImageDraw.Draw(image)
edge, green, shine = "#5c685c", "#9eae94", "#c6d1b4"
steel, well = "#b0b2a2", "#585c55"


def cup(x, y):
    d.rounded_rectangle((x+5,y+1,x+7,y+3), 1, outline="#b6aa91")
    d.polygon([(x,y+1),(x+5,y+1),(x+5,y+3),(x+4,y+4),(x+1,y+4)], "#ead7b6")
    d.line((x,y,x+5,y), "#f4e5c8")
    d.line((x+1,y+1,x+4,y+1), "#c8b89e")


for x in (3, 30):
    d.rectangle((x,28,x+3,30), edge)
d.rounded_rectangle((1,7,35,28), 2, fill=green, outline=edge)
d.rectangle((4,14,32,25), well)
d.rectangle((6,16,30,22), "#697268")
d.rounded_rectangle((0,6,36,15), 2, fill=green, outline=edge)
d.line((2,8,34,8), shine)
d.line((3,14,33,14), "#829782")
d.ellipse((16,9,20,13), fill="#e9dec1", outline="#778575")
d.line((18,11,19,10), "#b7846a")
for x in (7,27,30):
    d.line((x,11,x+1,11), "#ede1c4")
# Top warming rail and shallow tray are behind the stacked ceramic.
d.rounded_rectangle((5,3,31,7), 1, fill=steel, outline=edge)
d.line((7,5,29,5), "#859185")
cup(9,2)
cup(9,0)
cup(21,2)
# Heads belong to the upper fascia; portafilter handles point out to the side.
for x in (8,22):
    d.rectangle((x,15,x+7,17), steel, outline="#788478")
    d.line((x+2,18,x+4,18), "#c4c4af")
    d.line((x+5,18,x+8,19), "#474e49", width=2)
d.rounded_rectangle((0,24,36,29), 2, fill=steel, outline=edge)
d.line((2,27,34,27), "#d2ceba")
for x in (4,12,20,28):
    d.line((x,25,x+3,25), "#7d897f")
cup(8,20)
cup(22,20)
image.save(Path(__file__).with_name("espresso_machine.png"))
