"""Sea-green maitre d' station, with brass bell and open reservation book."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(60,37))
d=ImageDraw.Draw(im)
edge,green,gold="#536d61","#779686","#c5a273"
d.rounded_rectangle((1,7,58,36),5,fill=gold,outline="#8e795a")
d.rounded_rectangle((1,6,58,32),4,fill=green,outline=edge)
for x in (4,8,13,48,53,56):
    d.line((x,13,x,29 if x in (4,56) else 31),fill="#638475")
d.rounded_rectangle((16,17,44,30),2,fill="#648476",outline=gold)
d.polygon([(24,22),(26,20),(28,21),(30,19),(32,20),(34,20),(36,22),(31,27),(29,27)],fill="#d4b177",outline="#a88d61")
for x in (27,30,33):
    d.line((x,21,30,26),fill="#e6c995")
d.rounded_rectangle((0,5,59,14),4,fill="#c8b697",outline="#978971")
d.rounded_rectangle((0,2,59,12),4,fill="#e4d5b8",outline="#a5967e")
d.line((4,4,53,4),fill="#f1e2c5")
out = Path(__file__).resolve().parent
im.save(out / "host_desk.png")

book = Image.new("RGBA", (22, 13))
d = ImageDraw.Draw(book)
d.polygon([(0,10),(3,1),(9,0),(12,2),(15,1),(21,1),(19,11),
           (13,11),(10,12),(6,11)], "#ac7a5d", "#80604f")
d.polygon([(2,9),(4,2),(9,1),(11,3),(9,10),(6,9)], "#eedab4")
d.polygon([(10,10),(12,3),(15,2),(20,2),(18,9),(14,9)], "#f5e6c7")
for x,y in ((5,3),(4,6),(14,4),(13,7)):
    d.line((x,y,x+3,y), "#bcab8d")
d.line([(12,3),(10,10),(10,11)], "#a38968")
d.line((16,2,15,5), "#b97c64")
book.save(out / "reservation_book.png")

bell = Image.new("RGBA", (10, 10))
d = ImageDraw.Draw(bell)
d.ellipse((0,5,9,9), "#967445", "#796343")
d.ellipse((1,5,8,8), "#d0ab67", "#a18050")
d.pieslice((1,2,8,11),180,360, "#dab67a", "#997c4e")
d.line((2,5,3,4), "#f1d7a6")
d.line((5,1,5,3), "#92794d")
d.line((4,1,6,1), "#d3af70")
bell.save(out / "service_bell.png")
