"""Native shore details for bands between the dry sand and the swash."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

OUT = Path(__file__).parent


def shell_line():
    atlas = Image.new("RGBA", (96,32))
    for col, positions in enumerate((((4,18),(12,15),(26,13)),((9,19),(23,16)),
                                     ((4,15),(17,15),(22,13),(29,14)))):
        tile = Image.new("RGBA",(32,32))
        d = ImageDraw.Draw(tile)
        for i,(x,y) in enumerate(positions):
            if (col+i)%3 == 0:
                d.polygon([(x-2,y),(x-1,y-2),(x+1,y-2),(x+3,y),
                           (x+1,y+2),(x-1,y+2)],fill="#b7977c")
                d.line((x-1,y-1,x+1,y-1),fill="#f4dfbb")
                d.point((x,y),fill="#e5cba7")
            else:
                d.line((x-1,y+1,x+1,y),fill="#b39a83")
                d.line((x-1,y,x+1,y-1),fill="#edd5b1")
        atlas.paste(tile, (32*col,0))
    atlas.save(OUT / "shell_line.png")


def rooted_hummock():
    image = Image.new("RGBA", (47,25))
    d = ImageDraw.Draw(image)
    d.polygon([(1,20),(5,17),(10,16),(15,13),(24,12),(33,13),(42,17),
               (45,20),(38,22),(24,23),(10,22)],fill="#c5a985")
    d.polygon([(3,19),(8,17),(16,14),(24,12),(33,14),(40,17),(34,19),
               (23,21),(12,21)],fill="#e2c6a0")
    d.line([(8,18),(15,15),(22,14)],fill="#eed6ac")
    for x,y,spread in ((13,18,5),(28,16,8),(37,20,3)):
        for lean, rise in ((-2,.5),(1,.95),(4,1),(6,.6)):
            d.polygon([(x-1,y),(x+lean//2,y-round(spread*rise)+1),
                       (x+lean,y-round(spread*rise)),(x+1,y)],fill="#6e805d")
            d.point((x+lean//2,y-round(spread*rise)+1),fill="#9da978")
        d.line((x,y,x-3,y+2),fill="#a28d65")
    image.save(OUT / "rooted_hummock.png")


def sand_lip():
    from math import cos, pi

    atlas = Image.new("RGBA", (96,32))
    for col, center in enumerate((9,20,15)):
        tile = Image.new("RGBA",(32,32))
        d = ImageDraw.Draw(tile)
        rng = Random(354+col)
        for x in range(32):
            t = min(1,abs(x-center)/10)
            top = 28 - round((1+cos(t*pi))*2.5)
            d.line((x,top,x,31),fill="#eed7b2")
            d.point((x,top),fill="#ddc39d")
            if 3 < x < 28 and rng.random() < .24:
                d.point((x,top-rng.randrange(1,5)),fill="#e5cca7")
        atlas.paste(tile,(32*col,0))
    atlas.save(OUT / "sand_lip.png")


def seam_sand():
    # Plank tile (6, 5) has horizontal seams every eight pixels; butts alternate.
    atlas = Image.new("RGBA", (96, 32))
    d = ImageDraw.Draw(atlas)
    for x,y,length in ((5,8,12),(27,16,11),(20,24,9),(47,8,7),(54,24,13),
                       (69,16,14),(82,8,5),(2,24,6),(77,24,15)):
        d.line((x,y,x+length,y),fill="#e4cba6")
        d.line((x+2,y,x+length//2,y),fill="#f4dfb9")
        d.point((x+3,y-1),fill="#ecd2a9")
    for x,y in ((9,0),(55,16),(73,0)):
        d.line((x,y+3,x,y+6),fill="#e5cda8")
    atlas.save(OUT / "seam_sand.png")


def entry_mat():
    atlas = Image.new("RGBA", (32,64))
    d = ImageDraw.Draw(atlas)
    d.rounded_rectangle((3,3,28,48),1,fill="#526668")
    d.rectangle((5,4,26,47),fill="#8d9e99")
    for y in range(7,47,3):
        d.line((6,y,25,y),fill="#748b88")
    for x in (4,27):
        d.line((x,5,x,46),fill="#a5afa3")
    for y in (5,24,45):
        for x in (7,23):
            d.line((x,y,x+1,y),fill="#536a67")
    for x,y in ((6,46),(7,47),(24,45),(22,47)):
        d.point((x,y),fill="#d8bf99")
    atlas.save(OUT / "entry_mat.png")


if __name__ == "__main__":
    shell_line()
    rooted_hummock()
    sand_lip()
    seam_sand()
    entry_mat()
