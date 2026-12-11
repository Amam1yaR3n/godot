"""Rooster ceramic and the two college pennants, drawn at their wall-mounted sizes."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def rooster_tile():
    image = Image.new("RGBA", (34, 31))
    d = ImageDraw.Draw(image)
    edge, red, cream = "#824f43", "#aa5546", "#f5ddbb"
    d.line([(6,7),(15,1),(17,1),(27,7)], "#86694e")
    d.point((16,0), "#755c4f")
    d.rounded_rectangle((0,6,33,30),3,fill="#b66a54",outline=edge)
    d.rounded_rectangle((2,8,31,28),2,fill=cream,outline="#cd9a77")
    for x in (6,26):
        d.line((x,6,x,9), "#937751")
        d.point((x,7), "#e1bd88")
    d.line((4,10,6,10), "#fff0ce")
    d.line((27,27,29,25), "#fff0ce")
    # The tail has three open notches, with space between beak and breast.
    bird=[(6,17),(5,15),(7,13),(10,13),(13,15),(15,18),(17,17),
          (19,14),(20,13),(19,12),(20,10),(22,12),(23,10),(24,12),
          (26,12),(25,14),(28,15),(25,16),(25,18),(23,17),(23,20),
          (21,22),(18,23),(14,23),(11,21),(10,19),(8,19),(7,21),
          (7,18),(10,17),(8,16),(6,17)]
    d.polygon(bird,fill=red)
    d.line([(5,20),(5,18),(7,16),(9,16)],fill=red)
    d.line([(16,19),(19,20),(21,18)],fill="#bd7257")
    d.point((23,14),cream)
    for x in (15,20):
        d.line((x,23,x-1,25,x+2,25),fill=edge)
    return image


def pennant(width, felt, stitch):
    image = Image.new("RGBA",(width,16))
    d = ImageDraw.Draw(image)
    d.polygon([(4,0),(width-1,7),(width-2,8),(4,15)],felt,"#846954")
    d.line((7,2,width-5,7),stitch)
    d.line((7,13,width-5,8),stitch)
    d.rectangle((3,0,6,15),fill="#ddc5a2",outline="#987d61")
    for y in (2,11):
        d.ellipse((0,y,4,y+3),outline="#96754e")
        d.point((1,y),"#d6b582")
    d.polygon([(9,4),(14,6),(16,5),(17,4),(19,4),(20,5),(18,6),
               (24,5),(21,8),(18,9),(19,11),(16,10),(14,12),(14,9),(11,8)],
              fill="#f0d7b2")
    return image


if __name__ == "__main__":
    rooster_tile().save(HERE/"rooster_tile.png")
    pennant(34,"#af6351","#d69f78").save(HERE/"scarlet_pennant.png")
    pennant(41,"#63857b","#a6b59b").save(HERE/"teal_pennant.png")
