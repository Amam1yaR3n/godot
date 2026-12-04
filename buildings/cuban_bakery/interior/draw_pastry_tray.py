"""Display tray with two rows of guava pastries, drawn at shelf scale."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (48, 16))
d = ImageDraw.Draw(image)
d.rounded_rectangle((0,1,47,15), radius=2, fill="#a6a99b", outline="#66716a")
d.line((3,2,44,2), "#d7d4bc")
d.rectangle((2,3,45,13), "#858b7e")
# The live counter stocks its own product scenes on the same tray.
empty = image.copy()
ImageDraw.Draw(empty).line((2,14,45,14), "#d1d0bc")
empty.save(Path(__file__).with_name("empty_pastry_tray.png"))
for y, xs in ((0,(4,18,32)),(6,(3,17,32))):
    for i,x in enumerate(xs):
        d.rounded_rectangle((x,y,x+11,y+7), radius=1, fill="#c99864", outline="#9a775a")
        d.rounded_rectangle((x+1,y,x+10,y+3), radius=1, fill=("#e6bc80","#e9c88c","#e3b77d")[i])
        d.line((x+2,y+1,x+5,y+1), "#f2d69d")
        d.line((x+1,y+4,x+10,y+4), "#ebc690")
        d.line((x+1,y+5,x+10,y+5), "#ac6655")
        d.line((x+2,y+6,x+9,y+6), "#dcad78")
d.line((2,14,45,14), "#d1d0bc")
image.save(Path(__file__).with_name("pastry_tray.png"))
