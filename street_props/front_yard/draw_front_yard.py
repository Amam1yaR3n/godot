"""Small fittings for house frontages in native map pixels."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def number_plate():
    plate = Image.new("RGBA",(11,9))
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle((0,0,10,8),1,fill="#605f50")
    d.rectangle((1,1,9,7),fill="#788674")
    plate.save(OUT/"plate.png")
    digits = ("75557","26227","71747","71717","55711",
              "74717","74757","71111","75757","75717")
    atlas = Image.new("RGBA",(30,5))
    for i, rows in enumerate(digits):
        for y, row in enumerate(rows):
            for x in range(3):
                if int(row) & (4 >> x):
                    atlas.putpixel((3*i+x,y),(235,221,187,255))
    atlas.save(OUT/"digits.png")


def twin_mail():
    image = Image.new("RGBA", (32,30))
    d = ImageDraw.Draw(image)
    d.rectangle((14,15,18,29),fill="#705d4b")
    d.rectangle((15,16,17,28),fill="#b09370")
    d.rectangle((3,15,28,18),fill="#77634f")
    d.line((4,16,27,16),fill="#c4a17b")
    for x in (4,17):
        d.rounded_rectangle((x,0,x+10,15),3,fill="#776a58")
        d.rounded_rectangle((x+1,1,x+9,13),3,fill="#dfcdb0")
        d.rounded_rectangle((x+1,6,x+9,14),2,fill="#62746c")
        d.line((x+3,7,x+7,7),fill="#aac1ac")
        d.line((x+4,12,x+6,12),fill="#cdac7c")
    for x,other in ((2,0),(29,31)):
        d.line((x,4,x,10),fill="#766651")
        d.rectangle((min(x,other),3,max(x,other),5),fill="#b9816d")
    image.save(OUT / "twin_mail.png")


def hose_reel():
    image = Image.new("RGBA",(18,21))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((4,0,11,7),1,fill="#ded0b5",outline="#756d5a")
    d.ellipse((0,2,14,15),fill="#b9ae93",outline="#625f50")
    d.ellipse((2,3,13,14),fill="#8b9b70",outline="#4e6653")
    d.ellipse((4,5,11,12),fill="#728569",outline="#516954")
    d.rectangle((6,7,8,9),fill="#d0b99a")
    d.line([(10,8),(13,10),(16,10)],fill="#766c57",width=2)
    d.point((16,10),fill="#c6a56c")
    d.line([(4,12),(2,15),(2,18)],fill="#526850",width=2)
    d.rectangle((1,17,3,20),fill="#8d7656")
    d.line((1,18,2,18),fill="#dac18a")
    image.save(OUT / "hose_reel.png")


def bin_enclosure():
    image = Image.new("RGBA",(38,43))
    d = ImageDraw.Draw(image)
    for x in (3,31):
        d.rectangle((x,1,x+3,31),fill="#786c59")
    for y in (3,9,15,21,27):
        d.rectangle((3,y,34,y+4),fill="#7c715f")
        d.rectangle((4,y+1,33,y+3),fill="#b2a58d")
    # Reuse the actual southern bin frame so the enclosed and street bins match.
    bin_sprite = Image.open(OUT.parent/"residential"/"bin.png").convert("RGBA")
    image.alpha_composite(bin_sprite.crop((0,0,bin_sprite.width//4,bin_sprite.height)),(0,0))
    for x in (2,32):
        d.rectangle((x,14,x+2,39),fill="#786d5a")
        d.line((x,15,x,34),fill="#c0b197")
        d.rectangle((x-1,26,x+3,41),fill="#7b6e5e")
        d.rectangle((x,27,x+2,39),fill="#a89a84")
        d.line((x,27,x+2,27),fill="#d0bda0")
    image.save(OUT / "bin_enclosure.png")


if __name__ == "__main__":
    number_plate()
    twin_mail()
    hose_reel()
    bin_enclosure()
