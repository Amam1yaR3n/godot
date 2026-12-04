"""Editable clamshell parts, registered to one common base hinge and front lip."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, CREASE, PAPER, LIGHT = "#9c8266", "#bca183", "#e5cbaa", "#f5e3c5"


def layer():
    im = Image.new("RGBA",(28,23))
    return im, ImageDraw.Draw(im)


im,d = layer()
d.polygon([(2,13),(4,10),(24,10),(26,13),(27,18),(24,22),(3,22),(0,18)],
          fill=PAPER,outline=EDGE)
d.polygon([(3,14),(5,12),(22,12),(25,14),(25,17),(3,17)],fill="#cbb28f")
d.line((5,12,22,12),fill=CREASE)
im.save(HERE/"box_base.png")

im,d = layer()
d.polygon([(1,3),(4,0),(23,0),(26,3),(25,10),(23,12),(4,12),(2,9)],
          fill=LIGHT,outline=EDGE)
d.polygon([(4,4),(6,2),(22,2),(24,4),(23,9),(5,9)],fill=PAPER,outline=CREASE)
d.line((7,10,21,10),fill="#e9d4b6")
im.save(HERE/"box_open_lid.png")

im,d = layer()
d.polygon([(0,16),(3,18),(24,18),(27,16),(26,20),(23,22),(4,22),(1,20)],
          fill=PAPER,outline=EDGE)
d.line((4,19,23,19),fill=LIGHT)
d.line((12,18,15,18),fill="#957a62")
im.save(HERE/"box_lip.png")

im,d = layer()
d.polygon([(1,11),(4,6),(7,5),(21,5),(24,6),(27,11),(27,16),(24,18),(3,18),(0,16)],
          fill=LIGHT,outline=EDGE)
d.line([(2,14),(4,16),(23,16),(26,14)],fill=CREASE)
d.line((7,6,20,6),fill="#fbebcd")
d.rectangle((11,16,16,19),fill="#bb7058",outline="#925842")
im.save(HERE/"box_closed_lid.png")

im,d = layer()
d.polygon([(7,8),(10,9),(14,11),(17,9),(21,9),(18,10),(15,13),(11,13),(12,11)],
          fill="#c28e41")
d.line((8,8,12,10),fill="#e7b95e")
im.save(HERE/"box_seal.png")
