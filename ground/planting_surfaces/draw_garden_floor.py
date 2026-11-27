"""Planting-bed surface variants, 32 native pixels per cell."""
from pathlib import Path

from PIL import Image, ImageDraw

from draw_surfaces import terrain

OUT = Path(__file__).parent


def wet_earth(d, rng):
    for _ in range(21):
        x, y = rng.randrange(1, 30), rng.randrange(1, 30)
        color = rng.choice(("#87745f", "#8e7861", "#a18a6f"))
        d.line((x, y, x + rng.randrange(1, 4), y), fill=color)
    for _ in range(2):
        x, y = rng.randrange(2, 27), rng.randrange(2, 29)
        d.line((x, y, x + 2, y), fill="#ae9882")


def damp():
    terrain("#958068", wet_earth, 2).save(OUT / "damp.png")


def pine_needles():
    def needles(d, rng):
        for i in range(22):
            x, y = rng.randrange(32), rng.randrange(32)
            dx, dy = rng.choice(((5,-2), (4,2), (2,-4), (-5,-1)))
            color = rng.choice(("#af9170", "#9a795d", "#b69a79"))
            d.line((x,y,x+dx,y+dy),fill=color)
            if i % 6 == 0:
                d.line((x,y,x+dx-2,y+dy+2),fill="#ae8d6a")
    base = terrain("#a18569", needles, 2)
    result = Image.new("RGBA", (160,96))
    result.paste(base,(0,0))
    mask = Image.new("L",(32,32))
    ImageDraw.Draw(mask).ellipse((1,8,30,23),fill=255)
    for row in range(3):
        cut = base.crop((96,row*32,128,row*32+32))
        cut.putalpha(mask)
        result.paste(cut,(128,row*32))
    result.save(OUT / "pine_needles.png")


def leaf_litter():
    from random import Random

    atlas = Image.new("RGBA", (96, 32))
    for col, count in enumerate((3, 6, 10)):
        rng = Random(514 + col)
        tile = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(tile)
        for i in range(count):
            x, y = rng.randrange(3, 27), rng.randrange(5, 26)
            lean = rng.choice((-1, 1))
            shade, face = rng.choice((("#9b8f70","#bfa57a"),("#ad9471","#d0ae83"),
                                      ("#9d9977","#c0b184")))
            d.line((x-lean,y+1,x+3*lean,y-1),fill=shade)
            d.line((x,y-1,x+2*lean,y-1),fill=face)
        atlas.paste(tile, (col*32,0))
    atlas.save(OUT / "leaf_litter.png")


def gravel_spill():
    from random import Random

    atlas = Image.new("RGBA", (96, 128))
    for col in range(3):
        for facing in range(4):
            tile = Image.new("RGBA", (32,32))
            d = ImageDraw.Draw(tile)
            rng = Random(761 + col)
            for _ in range(28):
                along = rng.randrange(32)
                depth = min(rng.randrange(13), rng.randrange(13))
                x, y = ((along,depth),(31-depth,along),(along,31-depth),
                        (depth,along))[facing]
                d.point((x,y),fill="#b5aa90")
                d.line((x,y-1,x+rng.randrange(1,3),y-1),
                       fill=rng.choice(("#d2c4a9","#c6b99e","#dccdb1")))
            atlas.paste(tile,(32*col,32*facing))
    atlas.save(OUT / "gravel_spill.png")


if __name__ == "__main__":
    damp()
    pine_needles()
    leaf_litter()
    gravel_spill()
