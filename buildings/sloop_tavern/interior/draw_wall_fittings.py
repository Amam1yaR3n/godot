"""Brass porthole, cast sail emblem and the tavern's timber nameplate."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "art_tools"))
from urban_pixel import pixel_lettering


def draw():
    bronze, rim, gold = "#ab8858", "#74604e", "#e3c38b"
    window = Image.new("RGBA", (27, 25))
    d = ImageDraw.Draw(window)
    d.ellipse((1,0,25,24), fill=bronze, outline=rim)
    d.arc((2,1,24,22),182,285,fill=gold)
    d.arc((2,1,24,23),10,135,fill="#8d704f")
    d.ellipse((5,4,21,20),fill="#a3c5ba",outline="#6f7667")
    d.chord((6,5,20,19),0,180,fill="#779e97")
    d.line((8,12,18,12),fill="#c9d3b9")
    d.line((8,10,11,7),fill="#d8dfc6")
    d.line((13,16,17,16),fill="#a9c2b4")
    for x,y in ((7,4),(19,4),(7,20),(19,20)):
        d.point((x,y+1),rim)
        d.point((x,y),gold)
    for y in (8,13):
        d.rounded_rectangle((0,y,3,y+4),1,fill="#bb9b6a",outline=rim)
        d.line((1,y+1,1,y+2),fill=gold)
    d.rounded_rectangle((21,10,26,14),1,fill="#bc9860",outline=rim)
    d.point((24,12),rim)
    window.save(HERE/"brass_porthole.png")

    sail = Image.new("RGBA", (31, 22))
    d = ImageDraw.Draw(sail)
    d.line((14,1,14,17),rim,width=2)
    d.line((14,2,14,16),gold)
    d.polygon([(15,1),(22,2),(18,4),(15,3)],bronze,rim)
    d.polygon([(12,5),(12,14),(3,14),(6,10)],"#c8a167",rim)
    d.line([(5,13),(7,10),(11,6)],gold)
    d.polygon([(16,5),(21,8),(27,14),(16,14)],"#bf955a",rim)
    d.line([(17,6),(20,9),(22,12)],"#e7c587")
    d.polygon([(1,16),(29,16),(25,20),(7,20)],"#9e7952",rim)
    d.line((3,16,27,16),gold)
    for x in (9,14,19):
        d.point((x,18),"#ddb784")
    sail.save(HERE/"sail_emblem.png")

    plaque = Image.new("RGBA",(63,14))
    d = ImageDraw.Draw(plaque)
    d.rounded_rectangle((0,0,62,13),3,fill="#6c6060",outline="#9b8064")
    d.line((4,1,58,1),gold)
    pixel_lettering(d,14,4,"THE SLOOP","#e6cfa4")
    for x in (3,59):
        d.point((x,6),bronze)
    plaque.save(HERE/"wall_plaque.png")


if __name__ == "__main__":
    draw()
