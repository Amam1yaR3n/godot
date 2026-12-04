"""Guava cocktail in a shallow coupe with a lime wedge."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(20,20))
    d=ImageDraw.Draw(im)
    glass,edge="#dbc9b6","#95817a"
    d.ellipse((5,16,14,19),fill=glass,outline=edge)
    d.line((8,17,12,17),fill="#f2dbc7")
    d.rectangle((9,10,10,17),fill=glass,outline=edge)
    d.point((9,14),fill="#edd6c5")
    d.polygon([(0,6),(2,8),(5,11),(8,13),(11,13),(16,10),(18,7),(18,5)],
              fill="#c17e7d",outline=edge)
    d.ellipse((0,2,18,9),fill="#e4a492",outline=glass)
    d.line((3,5,6,4),fill="#f5c4a5")
    d.polygon([(13,1),(16,0),(19,2),(19,6),(17,5),(15,4)],
              fill="#b0b57a",outline="#7b8968")
    d.line((16,1,18,3),fill="#d7d49a")
    im.save(HERE/"ibis_coupe.png")


if __name__=="__main__":
    draw()
