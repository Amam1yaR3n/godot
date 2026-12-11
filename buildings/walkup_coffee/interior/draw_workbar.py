"""Copper Cup fittings drawn at room scale from the individual references in art/."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from art_tools.cash_register import compact_register
from art_tools.shop_room import counter_end_frames
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
edge, copper, light = "#785e4d", "#bd8965", "#e0b389"
green, trim, cream = "#6a877b", "#49675d", "#ecd8b4"

def bay(kind):
    im = Image.new("RGBA", (47, 32))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 46, 7), fill="#e6d4b2")
    for y, color in ((0, edge), (1, "#f3e4c7"), (6, "#d2b999"),
                     (7, copper), (8, edge)):
        d.line((0, y, 46, y), fill=color)
    d.rectangle((0, 9, 46, 28), fill="#b68c64")
    d.line((0, 9, 46, 9), fill="#d7ac7e")
    d.rectangle((0, 29, 46, 30), fill=edge)
    d.line((1, 29, 45, 29), fill="#bd966c")
    if kind == "grind":
        d.rectangle((3, 11, 43, 27), fill="#685c4d", outline="#8d7357")
        d.line((4, 25, 42, 25), fill="#b19471")
        d.line((4, 26, 42, 26), fill=light)
    else:
        divisions = ((3, 22), (24, 43)) if kind in ("press", "samples") else ((3, 43),)
        for left, right in divisions:
            d.rectangle((left, 11, right, 27), fill=trim)
            d.rectangle((left+1, 12, right-1, 26), fill=green)
            d.rectangle((left+3, 14, right-3, 24), fill="#587568", outline="#849586")
            mid = (left+right)//2
            d.line((mid-3, 14, mid+3, 14), fill=edge, width=2)
            d.line((mid-2, 14, mid+2, 14), fill="#e2ba83")
    counter_end_frames(im, edge).save(HERE/(kind+"_bay.png"))


def stores():
    rail = Image.new("RGBA", (77, 28))
    d = ImageDraw.Draw(rail)
    for x in (4, 69):
        d.polygon([(x, 6), (x+3, 6), (x+3, 20), (x+6, 21),
                   (x+2, 27), (x, 27)], fill=copper, outline=edge)
        d.point((x+1, 26), fill=light)
    for y in (10, 22):
        d.polygon([(3, y), (73, y), (76, y+2), (76, y+4),
                   (0, y+4), (0, y+2)], fill="#dbb090", outline=edge)
        d.line((2, y+2, 74, y+2), fill="#f1ce9e")
        d.line((2, y+3, 74, y+3), fill="#ac795d")
    rail.save(HERE/"cup_rail.png")

    tin = Image.new("RGBA", (11, 12))
    d = ImageDraw.Draw(tin)
    d.rounded_rectangle((1, 2, 10, 11), radius=2, fill=trim, outline="#535f53")
    d.rectangle((2, 4, 8, 9), fill="#718d7c")
    d.rounded_rectangle((0, 0, 10, 4), radius=2, fill=copper, outline=edge)
    d.line((2, 1, 7, 1), fill="#edc49b")
    d.line((1, 3, 1, 6), fill="#ba946f")
    d.rectangle((4, 6, 8, 9), fill="#dec9a0")
    d.line((5, 8, 7, 7), fill="#896c50")
    tin.save(HERE/"coffee_canister.png")

    mug = Image.new("RGBA", (12, 9))
    d = ImageDraw.Draw(mug)
    d.rounded_rectangle((7, 2, 11, 6), radius=2, outline="#877968")
    d.line((9, 3, 10, 3), fill=cream)
    d.polygon([(0, 2), (2, 0), (6, 0), (8, 2), (8, 5),
               (6, 8), (2, 8), (0, 5)], fill=cream, outline="#94816c")
    d.line((2, 1, 6, 1), fill="#f4e5c8")
    d.line((2, 2, 6, 2), fill="#715744")
    d.point((1, 4), fill="#f6e8cc")
    d.line((2, 7, 5, 7), fill="#ceba99")
    mug.save(HERE/"demitasse.png")


def till():
    closed = compact_register(0, trim=copper)
    opened = compact_register(1, trim=copper)
    empty = compact_register(1, empty=True, trim=copper)
    frames = Image.new("RGBA", (3 * closed.width, closed.height))
    frames.paste(closed, (0, 0))
    frames.paste(opened, (closed.width, 0))
    frames.paste(empty, (2 * closed.width, 0))
    frames.save(HERE/"brass_till.png")


if __name__=="__main__":
    for name in ('brew','press','grind','samples','till'):
        bay(name)
    stores()
    till()
