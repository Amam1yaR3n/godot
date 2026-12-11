"""Reusable crate and individual vegetables, drawn at their display resolution."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = (28, 19)
JADE, RIM, EDGE = "#789789", "#acb9a1", "#465f57"


def shell():
    back = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(back)
    d.rounded_rectangle((0,4,27,17), 2, fill=JADE, outline=EDGE)
    d.rectangle((2,6,25,13), fill="#576d60", outline="#638072")
    d.line((3,5,24,5), fill=RIM)
    front = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(front)
    d.rounded_rectangle((1,12,26,18), 1, fill=JADE, outline=EDGE)
    d.line((1,12,26,12), fill=EDGE)
    d.line((2,13,25,13), fill=RIM)
    for x in (4,11,18):
        d.line((x,15,x+4,15), fill="#4c675e")
    back.save(HERE/"veg_crate_back.png")
    front.save(HERE/"veg_crate_lip.png")


def cabbage():
    image = Image.new("RGBA", (22, 22))
    d = ImageDraw.Draw(image)
    edge, fold, leaf, light = "#536a47", "#788d58", "#a5b976", "#c6cf94"
    d.polygon([(1,8),(3,5),(6,5),(8,2),(12,1),(16,3),(17,5),(20,6),
               (21,10),(20,16),(16,20),(10,21),(4,19),(1,15),(0,12)], fill=leaf, outline=edge)
    d.polygon([(5,9),(5,7),(9,3),(13,3),(16,5),(16,8),(12,9),(9,12)],
              fill=light, outline=fold)
    d.polygon([(1,9),(4,8),(8,10),(12,14),(15,17),(13,20),(8,19),
               (4,17),(2,14)], fill="#94aa6e", outline=fold)
    d.line([(3,10),(5,13),(9,15),(12,17)],fill=light)
    d.polygon([(20,7),(20,12),(17,16),(12,19),(11,17),(13,12),(16,9)],
              fill="#80985e", outline=edge)
    d.line([(13,16),(15,13),(18,11)],fill="#b2c382")
    d.line([(7,7),(9,5),(11,5)],fill="#d8dca7")
    return image


def bok_choy():
    image = Image.new("RGBA",(22,25))
    d = ImageDraw.Draw(image)
    edge, vein, stalk = "#425f46", "#91a86b", "#c2cb95"
    d.polygon([(4,1),(8,0),(12,2),(13,5),(11,10),(12,15),(8,13),
               (4,10),(2,6),(2,3)],fill="#6e9158",outline=edge)
    d.line([(5,3),(8,6),(9,10),(13,16)], fill=vein)
    d.polygon([(13,5),(17,2),(19,2),(21,5),(20,9),(17,12),(16,16),
               (13,17),(12,13)],fill="#628550",outline=edge)
    d.line([(18,5),(16,9),(15,14)],fill=vein)
    d.polygon([(1,9),(4,7),(8,8),(11,11),(12,14),(17,17),(19,20),
               (18,23),(16,24),(12,22),(9,18),(4,16),(1,14),(0,11)],
              fill="#718f54", outline=edge)
    d.polygon([(4,10),(8,12),(11,15),(14,17),(14,12),(16,10),(16,16),
               (19,20),(17,23),(14,22),(11,18),(8,15)],fill=stalk)
    d.line([(10,15),(14,19),(16,20)],fill="#e0ddad")
    d.line((16,23,19,20),fill="#9c996a")
    return image


def carrot():
    image = Image.new("RGBA",(30,17))
    d = ImageDraw.Draw(image)
    d.polygon([(17,7),(18,4),(18,1),(20,0),(22,1),(22,4),(25,1),
               (27,2),(26,5),(29,4),(29,7),(24,9),(20,8),(18,10)],
              fill="#809351",outline="#526741")
    d.line([(20,7),(23,5),(25,3)],fill="#adba70")
    d.polygon([(0,16),(3,13),(5,11),(8,10),(11,7),(14,5),(17,4),
               (20,5),(21,8),(20,10),(17,12),(12,13),(7,14),(3,16)],
              fill="#d58c4a",outline="#945e3e")
    d.line([(4,14),(9,12),(13,9),(16,8),(18,6)],fill="#edaa65")
    d.line((14,7,15,8),fill="#f4bf79")
    d.line((17,10,19,9),fill="#b57246")
    d.point((8,11),fill="#a76e43")
    return image


if __name__ == "__main__":
    shell()
    goods = Image.new("RGBA",(74,25))
    for x, item in ((0,cabbage()),(22,bok_choy()),(44,carrot())):
        goods.paste(item,(x,0))
    goods.save(HERE/"veg_crate_goods.png")
