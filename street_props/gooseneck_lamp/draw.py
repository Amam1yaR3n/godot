"""Native pixel layers for the enamel street lamp."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
art = Image.new("RGBA", (44, 72))
d = ImageDraw.Draw(art)
ink = "#474e47"
steel = "#728071"
lit = "#aab29a"
d.rectangle((6, 13, 9, 62), fill=ink)
d.line((6, 14, 6, 58), fill=lit)
d.line((7, 13, 7, 60), fill=steel)
bend = [(7,15),(7,10),(9,6),(13,3),(21,3),(25,6),(26,9),(26,13)]
d.line(bend, fill=ink, width=3)
d.line([(6,12),(7,8),(10,5),(14,2),(21,2),(24,4)], fill=lit)
d.rectangle((5, 14, 9, 16), fill=steel, outline=ink)
d.polygon([(15,20),(17,17),(22,14),(24,12),(28,12),(30,15),(34,17),(37,20),(36,22),(16,22)], fill="#6b9486", outline=ink)
d.line([(17,19),(22,16),(24,14)], fill="#b4c7a6")
d.line((17,21,35,21),fill="#dcd5a6")
d.rectangle((24,21,28,23), fill="#cabd90")
d.line((25,22,27,22),fill="#f4deb0")
d.rectangle((4,57,10,64),fill=steel,outline=ink)
d.line((5,58,8,58),fill=lit)
d.polygon([(4,63),(10,63),(12,65),(11,67),(3,67),(2,65)],fill=steel,outline=ink)
d.line((4,65,8,65),fill=lit)
art.save(HERE / "sprite.png")
shadow = Image.new("RGBA", art.size)
s = ImageDraw.Draw(shadow)
s.polygon([(4,66),(11,64),(30,67),(41,67),(42,69),(28,70)],fill=(64,64,55,44))
shadow.save(HERE / "shadow.png")
glow = Image.new("RGBA", art.size)
g = ImageDraw.Draw(glow)
g.line((17,21,35,21),fill="#f6d999")
g.rectangle((24,21,28,22),fill="#fff1bb")
g.line((25,23,27,23),fill="#ffdfa0")
glow.save(HERE / "glass.png")
