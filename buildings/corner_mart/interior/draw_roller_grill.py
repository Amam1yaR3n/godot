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
for y in (5,9,13):
    d.rounded_rectangle((4,y,32,y+2),1,fill=metal,outline=dark)
    d.line((6,y,30,y),fill=light)
d.rectangle((8,18,28,22),fill="#e3ca9f")
for x in (11,24):
    d.ellipse((x,18,x+3,21),fill="#d3bc97",outline="#896f57")
    d.point((x+1,19),fill="#715d4f")
d.line((17,20,19,20),fill="#ad7058")
root = Path(__file__).resolve().parent
image.save(root/"roller_grill.png")

# Draw one roasted link at its display density, including both tied ends.
link = Image.new("RGBA",(43,8))
d = ImageDraw.Draw(link)
d.polygon([(0,4),(1,2),(4,3),(6,1),(11,0),(32,0),(37,1),(39,3),
           (41,2),(42,3),(41,5),(39,5),(36,7),(8,7),(4,6),(2,5),(0,5)],
          fill="#bd7353",outline="#834f40")
d.line([(5,3),(9,2),(16,1),(28,1)],fill="#e4ab7c")
d.line([(8,6),(23,6),(35,5),(38,4)],fill="#aa624b")
for x in (15,24,30):
    d.line((x,3,x+1,4), fill="#a46247")
d.point((40,3),fill="#d49c70")
link.save(root/"grill_sausage.png")

# Transparent canopy over the back and sides. The grill stays visible through it.
glass = Image.new("RGBA", image.size)
ImageDraw.Draw(glass).polygon([(4,1),(32,1),(34,12),(2,12)], fill=(191,214,204,35))
d = ImageDraw.Draw(glass)
for x,end in ((3,1),(33,35)):
    d.line((x,1,end,15),fill=dark,width=2)
    d.line((x,2,end,13),fill=metal)
d.rectangle((3,0,33,2),fill=metal,outline=dark)
d.line((5,1,31,1),fill=light)
d.line((6,5,8,3),fill="#cedcce")
d.line((28,5,30,3),fill="#c7d5c8")
glass.save(root/"grill_guard.png")
