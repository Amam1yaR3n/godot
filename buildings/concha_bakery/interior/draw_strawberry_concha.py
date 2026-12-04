"""Strawberry sugar crust cut into three nested scallops."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(22,15))
    d=ImageDraw.Draw(im)
    d.ellipse((1,4,20,14),fill="#d1a072",outline="#9b795f")
    shape=[(0,8),(2,5),(5,3),(9,1),(14,1),(18,3),(20,5),(21,8),(20,10),
           (18,12),(15,11),(12,13),(9,13),(6,11),(3,12),(1,10)]
    d.polygon(shape,fill="#d99e97",outline="#ac8277")
    d.line([(2,8),(5,6),(8,6),(10,4),(13,3),(17,4),(19,6)],fill="#edc39f")
    d.line([(2,10),(4,8),(7,8),(10,6),(14,6),(18,8)],fill="#edc39f")
    d.line([(7,11),(9,9),(12,8),(15,9),(17,11)],fill="#e9c09d")
    d.line((10,1,12,0),fill="#e6c2a3")
    d.point((10,2),fill="#ba8b7a")
    im.save(HERE/"strawberry_concha.png")


if __name__=="__main__":
    draw()
