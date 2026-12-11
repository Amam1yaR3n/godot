"""Griddle body, steel turner and individual grilled patty."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
size = (39,18)
body = Image.new("RGBA",size)
d = ImageDraw.Draw(body)
edge, steel, light = "#56615a","#a7afa0","#d1cfb8"
d.rounded_rectangle((1,1,37,16),2, fill=steel,outline=edge)
d.rectangle((3,1,35,4),fill="#939c90",outline=edge)
d.line((4,2,34,2),fill=light)
d.polygon([(3,4),(35,4),(37,10),(1,10)],fill="#59574f",outline="#48483f")
d.rectangle((0,10,38,13),fill=steel,outline=edge)
d.line((3,11,27,11),fill="#6c756b")
d.line((2,14,29,14),fill=light)
for x in (31,35):
    d.point((x,14),fill="#5f645b")
for x in (3,32):
    d.line((x,17,x+3,17),fill=edge)
body.save(HERE / "griddle.png")

spatula = Image.new("RGBA", (10, 10))
d = ImageDraw.Draw(spatula)
d.polygon([(0,7),(4,4),(6,6),(4,9),(0,9)], "#b9c3b9", "#77847e")
d.line((1,8,4,6), "#e5e2ce")
d.line((5,5,8,1), "#6b6053", width=2)
d.line((6,4,9,1), "#c49364", width=2)
d.point((8,1), "#e2bd92")
spatula.save(HERE / "griddle_spatula.png")

patty = Image.new("RGBA", (10, 6))
d = ImageDraw.Draw(patty)
d.polygon([(0,2),(2,0),(6,0),(8,1),(9,3),(8,4),(6,5),(2,5),(0,4)],
          "#9e6047", "#684737")
d.line([(1,2),(3,1),(6,1)], "#c78560")
d.line((2,3,4,2), "#89533e")
d.line((5,3,7,2), "#89533e")
patty.save(HERE / "griddle_patties.png")
