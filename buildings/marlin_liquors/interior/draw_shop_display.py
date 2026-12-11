"""Walnut display fittings from the individual wine island and wrapping rack designs."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from art_tools.shop_room import counter_end_frames
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
edge, walnut, molding, brass = "#634b41", "#95674f", "#b48964", "#d9b779"

def counter():
    im = Image.new("RGBA",(47,32))
    d = ImageDraw.Draw(im)
    d.rectangle((0,7,46,30), fill=walnut)
    d.rectangle((3,11,43,26), outline="#795a49")
    d.rectangle((5,13,41,24), outline=molding)
    d.rectangle((0,27,46,30),fill="#795b45")
    d.line((0,28,46,28), fill=brass)
    d.rectangle((0,0,46,8),fill="#af977d")
    for y,c in [(0,edge),(1,"#d0b597"),(7,brass),(9,edge)]:
        d.line((0,y,46,y),fill=c)
    d.line((0,30,46,30), fill=edge)
    counter_end_frames(im, edge).save(HERE/"walnut_counter.png")

def island():
    im = Image.new("RGBA", (104, 49))
    d = ImageDraw.Draw(im)
    for x in (4, 94):
        d.rectangle((x, 35, x+5, 48), fill=walnut, outline=edge)
        d.line((x+1, 45, x+4, 45), fill=molding)
    d.rectangle((3, 13, 100, 44), fill=walnut, outline=edge)
    d.rectangle((6, 16, 97, 33), fill="#745a49", outline=edge)
    for left in (7, 37, 67):
        d.polygon([(left+2, 18), (left+27, 18), (left+29, 31),
                   (left, 31)], fill="#af885e", outline="#89694f")
        d.line((left+2, 30, left+27, 30), fill="#c49a6d")
        d.rectangle((left, 35, left+28, 42), fill="#926950", outline=edge)
        d.line((left+2, 36, left+26, 36), fill=molding)
        d.rectangle((left+11, 37, left+17, 39), fill=edge)
        d.line((left+12, 37, left+16, 37), fill=brass)
    d.polygon([(4, 4), (98, 4), (103, 11), (103, 14),
               (100, 16), (2, 16), (0, 14), (0, 11)], fill=molding, outline=edge)
    d.line((5, 5, 97, 5), fill="#d8b88a")
    d.line((2, 12, 101, 12), fill=brass)
    d.line((3, 14, 100, 14), fill="#88634c")
    im.save(HERE/"wine_island.png")


def wrap_rack():
    im = Image.new("RGBA", (82, 32))
    d = ImageDraw.Draw(im)
    d.rectangle((2, 4, 79, 29), fill="#8b6955", outline=edge)
    d.rectangle((5, 6, 76, 26), fill="#765b4d")
    for x in (1, 43, 77):
        d.polygon([(x, 5), (x+2, 2), (x+4, 5), (x+4, 28),
                   (x+2, 31), (x, 29)], fill=walnut, outline=edge)
        d.line((x+1, 7, x+1, 27), fill=molding)
    for y in (3, 16, 28):
        d.rectangle((3, y-1, 78, y+1), fill=molding, outline=edge)
        d.line((4, y, 77, y), fill=brass)
    im.save(HERE/"wrap_rack.png")


def ribbon_reel():
    im = Image.new("RGBA", (11, 14))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 8, 10, 12), fill="#ddc8a1", outline=edge)
    d.rounded_rectangle((1, 2, 9, 10), 2, fill="#97a28a", outline="#6f7d67")
    d.line((2, 4, 2, 8), fill="#b2b89a")
    d.polygon([(4, 8), (8, 8), (8, 13), (6, 11), (4, 13)],
              fill="#9ba88f", outline="#77856f")
    d.ellipse((0, 0, 10, 5), fill="#e0cba5", outline=edge)
    d.line((4, 2, 6, 2), fill="#8c745a")
    im.save(HERE/"ribbon_reel.png")


if __name__ == "__main__":
    counter()
    island()
    wrap_rack()
    ribbon_reel()
