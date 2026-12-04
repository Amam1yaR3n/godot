"""Breakfast menu sample, also used when the visitor picks up a serving."""
from pathlib import Path
from PIL import Image, ImageDraw

im=Image.new("RGBA",(26,17))
d=ImageDraw.Draw(im)
d.ellipse((0,3,25,16),fill="#b4b09a",outline="#8f8773")
d.ellipse((0,2,25,14),fill="#ecdec0",outline="#a29b80")
d.arc((2,3,23,13),0,176,fill="#9aa386")
d.polygon([(10,5),(13,1),(15,0),(22,4),(23,7),(20,9),(16,9)],
          fill="#bd8d62",outline="#90694e")
d.line((14,2,16,2,20,4),fill="#d2a271")
d.polygon([(7,9),(12,4),(14,3),(21,7),(20,10),(13,13)],
          fill="#c89b6d",outline="#966c4e")
for x,y in ((14,5),(17,6),(16,9),(19,4)):
    d.point((x,y),fill="#a9805a")
d.polygon([(3,8),(4,6),(7,5),(9,4),(12,5),(13,7),(16,8),(16,10),
           (14,11),(13,13),(9,13),(7,12),(4,12),(2,10)],fill="#f0dfb4",outline="#bcaa87")
d.line((4,8,6,6,8,6),fill="#fff1d2")
d.ellipse((6,6,12,11),fill="#daaa59",outline="#c8954d")
d.line((8,7,10,7),fill="#f5c772")
im.save(Path(__file__).with_name("rye_eggs.png"))
