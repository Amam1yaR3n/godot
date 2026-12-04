"""Native griddle and removable patties, on a common 39 by 18 canvas."""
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
d.polygon([(28,7),(31,7),(32,9),(27,9)],fill="#c4c4b4",outline="#8b9287")
d.line((31,7,34,3),fill="#bf9466",width=2)
d.point((34,3),fill="#d7b78b")
body.save(HERE/"griddle.png")

load = Image.new("RGBA",size)
d = ImageDraw.Draw(load)
for x,y in ((5,4),(16,5)):
    d.ellipse((x,y,x+8,y+4),fill="#a6684d",outline="#694c40")
    d.line((x+2,y+1,x+5,y+1),fill="#c68a67")
    d.point((x+4,y+3),fill="#85573f")
load.save(HERE/"griddle_patties.png")
