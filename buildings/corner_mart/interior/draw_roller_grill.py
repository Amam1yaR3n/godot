"""Countertop roller grill, with a clear sneeze guard and red enamel case."""
from pathlib import Path
from PIL import Image, ImageDraw

image = Image.new("RGBA", (38, 25))
d = ImageDraw.Draw(image)
metal, dark, light = "#98a49c", "#61716a", "#d5d9c8"
enamel, rim = "#b87964", "#855d50"
for x in (3,31):
    d.rectangle((x,22,x+3,24),fill="#71746a",outline=dark)
d.rounded_rectangle((0,13,37,23),2,fill=enamel,outline=rim)
d.polygon([(1,15),(3,6),(33,6),(36,15),(36,17),(1,17)],fill=metal,outline=dark)
d.rectangle((4,6,32,15),fill="#718179",outline=dark)
for y in (7,10,13):
    d.line((5,y,31,y),fill=light)
    d.rounded_rectangle((8,y-1,27,y+1),1,fill="#c18362",outline="#915d49")
    d.line((11,y-1,23,y-1),fill="#d6a07b")
d.rectangle((8,18,28,22),fill="#e3ca9f")
for x in (11,24):
    d.ellipse((x,18,x+3,21),fill="#d3bc97",outline="#896f57")
    d.point((x+1,19),fill="#715d4f")
d.line((17,20,19,20),fill="#ad7058")
# Transparent canopy over the back and sides. The grill stays visible through it.
glass = Image.new("RGBA", image.size)
ImageDraw.Draw(glass).polygon([(4,1),(32,1),(34,12),(2,12)], fill=(191,214,204,35))
image.alpha_composite(glass)
for x,end in ((3,1),(33,35)):
    d.line((x,1,end,15),fill=dark,width=2)
    d.line((x,2,end,13),fill=metal)
d.rectangle((3,0,33,2),fill=metal,outline=dark)
d.line((5,1,31,1),fill=light)
d.line((6,5,8,3),fill="#cedcce")
d.line((28,5,30,3),fill="#c7d5c8")
image.save(Path(__file__).with_name("roller_grill.png"))
