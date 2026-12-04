"""Shop weighing pan. Both states share the brass link, steel bails and bowl."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EDGE, STEEL, LIGHT = "#53645e", "#93a199", "#d0d3bd"


def pan(loaded):
    image = Image.new("RGBA",(23,18))
    d = ImageDraw.Draw(image)
    d.ellipse((9,0,13,4),outline=EDGE)
    d.point((10,1),fill=LIGHT)
    d.line((10,4,1,12),fill=EDGE)
    d.line((12,4,21,12),fill=EDGE)
    d.ellipse((0,10,22,16),fill=STEEL,outline=EDGE)
    d.ellipse((3,11,19,14),fill="#75887f")
    if loaded:
        for x,y in ((8,6),(3,8),(13,8)):
            d.ellipse((x,y,x+6,y+6),fill="#e1a05f",outline="#966a46")
            d.line((x+1,y+2,x+2,y+1),fill="#f0be79")
    d.polygon([(0,12),(4,14),(18,14),(22,12),(21,15),(17,17),(5,17),(1,15)],
              fill=STEEL,outline=EDGE)
    d.line((5,15,17,15),fill=LIGHT)
    return image


if __name__ == "__main__":
    strip = Image.new("RGBA",(46,18))
    for i in range(2):
        strip.paste(pan(bool(i)),(i*23,0))
    strip.save(HERE/"scale_pan.png")
