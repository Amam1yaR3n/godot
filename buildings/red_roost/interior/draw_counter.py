"""Continuous customer-facing counter, using the shopfront tile and sill colors."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (240, 31))
d = ImageDraw.Draw(image)
d.rectangle((3,7,236,30), "#8e8172", outline="#756b5e")
d.rectangle((1,5,238,27), "#e2ccae", outline="#917967")
for x in range(20,238,24):
    d.line((x,11,x,25), "#cfb79d")
d.rectangle((2,8,237,11), "#ad6559")
d.line((3,12,236,12), "#f1d9b5")
d.line((3,26,236,26), "#b69c83")
d.rounded_rectangle((0,0,239,7),2,fill="#b3b5a9",outline="#777b70")
d.rectangle((2,1,237,4), "#d3d1bd")
d.line((2,1,236,1), "#e7dfc8")
d.line((2,5,237,5), "#bfc1b2")
image.save(Path(__file__).with_name("counter.png"))
