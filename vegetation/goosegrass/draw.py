"""Flattened goosegrass rosette. The overlapping sheaths share a pale heart."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

im = Image.new("RGBA", (27, 16))
d = ImageDraw.Draw(im)
edge, deep, green, silver = "#646e52", "#79815e", "#929e72", "#c3c2a2"
for contour, crease in [
    ([(11,8),(9,4),(6,2),(8,2),(11,4),(13,8)],[(8,3),(10,5)]),
    ([(11,8),(12,5),(16,1),(18,1),(16,4),(13,8)],[(13,6),(16,3)]),
    ([(11,8),(17,6),(22,6),(25,8),(21,8),(15,9)],[(15,8),(19,7),(23,7)]),
    ([(11,8),(7,8),(2,6),(4,5),(8,6)],[(4,6),(7,7)]),
    ([(11,8),(9,11),(3,13),(1,15),(2,12),(6,9)],[(4,12),(8,9)]),
    ([(11,8),(16,9),(20,13),(16,12),(13,10)],[(15,10),(18,12)]),
]:
    d.polygon(contour,fill=deep,outline=edge)
    d.line(crease,fill=green)
d.line([(8,8),(11,9),(14,8)], fill="#9caa85")
d.line([(10,6),(11,8),(13,7)],fill=silver)
d.point((10,8),fill="#d1cfaf")
im.save(HERE / "sprite.png")
