"""Stretcher-bond side-yard wall with a pier and a short north return."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
art = Image.new("RGBA", (86, 42))
d = ImageDraw.Draw(art)
outline = "#64564f"
mortar = "#b59a81"
bricks = ["#ab7660", "#b57f67", "#a36d59", "#b27b64", "#ae7862"]
def brickwork(x0, y0, x1, y1):
    d.rectangle((x0,y0,x1,y1),fill=mortar)
    for row, y in enumerate(range(y0,y1+1,4)):
        for i, x in enumerate(range(x0-5*(row%2),x1+1,10)):
            left, right = max(x,x0), min(x+8,x1)
            if left <= right:
                d.rectangle((left,y,right,min(y+2,y1)),fill=bricks[(i+2*row)%len(bricks)])
d.rectangle((66,2,73,26),fill=outline)
d.rectangle((67,3,71,24),fill="#9d9180")
d.line((67,3,67,23),fill="#c0af97")
for y in (8,16):
    d.line((68,y,71,y),fill="#847e71")
d.rectangle((1,18,73,36),fill=outline)
brickwork(2,20,66,34)
d.rectangle((1,15,67,19), fill="#8c8173",outline=outline)
d.line((2,19,63,19),fill="#918474")
d.line((3,16,63,16),fill="#b8a58e")
for x in (19,40,56):
    d.line((x,16,x,18),fill="#766d63")
d.rectangle((64,15,74,36),fill=outline)
brickwork(65,17,73,34)
d.rectangle((63,12,75,16),fill="#978979",outline=outline)
d.line((65,16,73,16),fill="#948474")
d.line((64,13,73,13),fill="#c4b199")
d.line((3,35,72,35),fill="#867565")
art.save(HERE / "sprite.png")
shadow = Image.new("RGBA",art.size)
s = ImageDraw.Draw(shadow)
s.polygon([(1,35),(66,29),(71,18),(80,20),(84,36),(79,40),(11,39)],fill=(74,64,51,43))
shadow.save(HERE / "shadow.png")
