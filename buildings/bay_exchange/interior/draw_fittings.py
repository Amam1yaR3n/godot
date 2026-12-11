"""Draw Bay Exchange fixtures at their in-game resolution."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
INK = "#303d39"
DARK = "#425853"
GREEN = "#64857b"
JADE = "#94ac98"
IVORY = "#e6d6b4"
CREAM = "#f4e6c8"
COPPER = "#b77f60"
BRONZE = "#785749"
STEEL = "#778b87"


def canvas(w, h):
    image = Image.new("RGBA", (w, h))
    return image, ImageDraw.Draw(image)


def strip(name, frames):
    w, h = frames[0].size
    atlas = Image.new("RGBA", (w * len(frames), h))
    for i, frame in enumerate(frames):
        atlas.paste(frame, (i * w, 0))
    atlas.save(HERE / (name + ".png"))


def entrance():
    trim, p = canvas(100, 62)
    p.rounded_rectangle((0, 0, 99, 8), 2, IVORY, INK)
    p.line((3, 1, 96, 1), CREAM)
    p.rectangle((2, 8, 5, 59), "#baa88d", INK)
    p.rectangle((94, 8, 97, 59), IVORY, INK)
    p.rectangle((1, 58, 98, 61), STEEL, INK)
    p.line((5, 59, 94, 59), JADE)
    trim.save(HERE / "entry_trim.png")
    leaf, d = canvas(44, 50)
    d.rectangle((0, 0, 43, 49), DARK, INK)
    d.rectangle((2, 2, 41, 47), (118, 155, 143, 192), GREEN)
    d.polygon([(4, 15), (14, 4), (21, 4), (4, 24)], (188, 210, 185, 198))
    d.rectangle((1, 29, 42, 31), JADE, DARK)
    d.rectangle((37, 24, 40, 36), COPPER, BRONZE)
    d.line((38, 25, 38, 34), "#e6ab83")
    frames = []
    for shift in (0, 4, 12, 21, 30, 38, 43):
        img, _ = canvas(88, 50)
        img.paste(leaf, (-shift, 0))
        img.paste(leaf.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (44 + shift, 0))
        frames.append(img)
    strip("entry_leaves", frames)


def rate_board():
    image, d = canvas(120, 44)
    d.rounded_rectangle((0, 0, 119, 43), 3, BRONZE, INK)
    d.rounded_rectangle((1, 1, 118, 40), 2, COPPER)
    d.line((4, 1, 115, 1), "#e6b38f")
    d.rounded_rectangle((3, 3, 116, 39), 1, "#304742", DARK)
    font = ImageFont.load_default_imagefont()
    d.fontmode = "1"
    for i in range(3):
        d.rectangle((6+i*3, 9-i*2, 7+i*3, 11), IVORY)
    for x, label in ((17, "CCY"), (48, "BUY"), (84, "SELL")):
        d.text((x, 3), label, "#d8c49e", font=font)
    for row, values in enumerate((("EUR","1.08","1.12"),("GBP","1.25","1.31"),("JPY",".0064",".0068"))):
        y = 13 + row * 9
        for x, w, value in zip((6,44,80), (34,32,33), values):
            d.rectangle((x, y, x+w, y+8), "#293e39", "#40564f")
            d.text((x+3, y-2), value, "#e4dfbd", font=font)
    image.save(HERE / "rates.png")


def teller_counter():
    image, d = canvas(116, 41)
    d.rectangle((0, 8, 115, 40), GREEN, INK)
    d.rectangle((1, 18, 114, 35), "#728f80")
    for x in range(7, 113, 9):
        d.line((x, 20, x, 33), "#536f64")
        d.line((x+1, 21, x+1, 33), "#91a48d")
    d.rectangle((1, 36, 114, 39), COPPER, BRONZE)
    d.line((2, 36, 113, 36), "#d2ab80")
    image.save(HERE / "counter_base.png")
    image, d = canvas(116, 15)
    d.rectangle((0, 0, 115, 14), "#c1ad93", BRONZE)
    d.rectangle((1, 1, 114, 10), IVORY)
    d.line((2, 11, 113, 11), CREAM)
    d.rectangle((44, 5, 71, 10), "#bba88d", "#867461")
    d.rectangle((46, 6, 69, 8), "#847767")
    d.line((46, 9, 69, 9), CREAM)
    image.save(HERE / "counter_top.png")
    image, d = canvas(116, 30)
    d.polygon([(4,2),(111,2),(111,27),(71,27),(71,24),(67,20),(48,20),
               (45,23),(45,27),(4,27)], fill=(148,185,175,86), outline="#738f87")
    for x in (18, 85):
        d.polygon([(x,14),(x+9,4),(x+12,4),(x+2,14)], fill=(210,224,197,92))
    for x in (2, 111):
        d.rounded_rectangle((x, 0, x+2, 28), 1, COPPER, BRONZE)
        d.rectangle((x-1, 27, x+3, 29), "#b99b73", BRONZE)
    image.save(HERE / "counter_glass.png")
    for name, width in (("counter_join", 3), ("counter_end", 5)):
        trim, p = canvas(width, 40)
        p.rectangle((0, 0, width-1, 39), COPPER, BRONZE)
        p.line((1, 1, 1, 38), "#d9b793")
        trim.save(HERE / (name + ".png"))


def counting_machine():
    frames = []
    for phase in range(5):
        image, d = canvas(29, 26)
        d.rounded_rectangle((2, 6, 26, 23), 3, GREEN, INK)
        d.polygon([(3,14),(5,7),(8,5),(21,5),(24,7),(26,14)], IVORY, "#786f5b")
        d.rectangle((8, 3, 20, 7), "#dcac92", BRONZE)
        d.line((9, 4, 19, 4), "#f1cbb3")
        for x in (6, 21):
            d.rectangle((x, 1, x+2, 7), "#62665c", INK)
        d.rectangle((10, 9, 18, 12), "#504c3e", "#82725a")
        for x in (11, 14, 16):
            d.line((x, 10, x, 11), "#d8ab62")
        d.rectangle((6, 15, 23, 21), "#353e39", INK)
        for x in (8, 12, 16, 20):
            d.line((x, 16, x, 18), "#60675d")
        y = (20, 16, 18, 19, 21)[phase]
        d.polygon([(8,y),(19,y),(21,y+2),(7,y+2)], "#d3a58c", BRONZE)
        d.line((9, y+1, 18, y+1), "#ead0b0")
        d.line([(5,20),(5,24),(23,24),(23,20)], INK, width=2)
        d.line((8,23,20,23), STEEL)
        frames.append(image)
    strip("machine", frames)


def slip_tray():
    image, d = canvas(28, 15)
    d.polygon([(2,0),(25,0),(27,4),(27,12),(25,14),(2,14),(0,12),(0,4)],
              COPPER, BRONZE)
    d.rectangle((2,2,25,10), DARK, INK)
    d.line([(1,10),(7,10),(9,12),(18,12),(20,10),(26,10)], "#e1ae89")
    image.save(HERE / "tray.png")
    paper, d = canvas(28, 15)
    d.polygon([(5,3),(21,2),(23,9),(6,10)], "#c6bba3", "#847e6a")
    d.polygon([(6,2),(22,3),(21,9),(5,8)], CREAM, "#9b9680")
    d.line((8,4,14,4), GREEN)
    d.line((8,6,18,7), "#bcad93")
    paper.save(HERE / "slips.png")


def safe():
    frames = []
    notes = Image.open(HERE.parents[1] / "city_bank/interior/vault_cash_bundle.png")
    for state in range(3):
        image, d = canvas(55, 41)
        for x in (6, 31):
            d.rectangle((x,35,x+5,39), DARK, INK)
        d.rounded_rectangle((2,1,40,36), 3, DARK, INK)
        d.polygon([(3,7),(5,2),(36,2),(39,7)], GREEN)
        d.line((6,3,34,3), JADE)
        d.rounded_rectangle((5,8,37,33), 2, "#313e3b", INK)
        if state == 0:
            d.rounded_rectangle((6,9,36,32), 2, GREEN, DARK)
            d.line((8,10,33,10), JADE)
            d.ellipse((19,15,29,25), COPPER, BRONZE)
            d.ellipse((21,17,27,23), IVORY, "#aa9168")
            d.point((24,18), BRONZE)
            d.rectangle((9,19,16,21), "#d3ad73", BRONZE)
        else:
            d.rectangle((8,12,32,29), "#43534c", INK)
            d.line((9,27,32,27), STEEL)
            if state == 1:
                image.alpha_composite(notes, (11,15))
            else:
                d.line([(10,12),(13,15),(11,18),(15,20)], "#797969")
                d.line([(19,31),(23,29),(25,32)], INK)
            d.polygon([(36,9),(47,13),(47,36),(36,31)], GREEN, INK)
            d.line((38,12,44,15), JADE)
            d.line((45,16,45,32), DARK)
        for y in (12,26):
            d.rectangle((34,y,37,y+3), STEEL, INK)
            d.point((35,y+1), IVORY)
        frames.append(image)
    strip("safe", frames)


def vault():
    trim, d = canvas(82, 77)
    d.rounded_rectangle((1,0,80,76), 3, "#53625b", INK)
    d.rectangle((8,8,73,71), (0,0,0,0))
    d.line((5,2,76,2), JADE)
    d.line([(8,70),(8,8),(73,8),(73,70)], "#374641", width=2)
    d.rectangle((1,71,80,76), STEEL, INK)
    d.line((4,72,77,72), "#b7bcaa")
    for x in (4,76):
        for y in (6,65):
            d.ellipse((x-1,y-1,x+1,y+1), "#abb5a3", DARK)
    trim.save(HERE / "vault_trim.png")
    frames = []
    for i in range(9):
        angle = i * pi / 16
        def point(x,y):
            return (round(9 + x*cos(angle)), round(8+y + x*sin(angle)*0.55))
        def plate(coords, fill, outline=None):
            d.polygon([point(x,y) for x,y in coords], fill, outline)
        image, d = canvas(82, 111)
        corners = [(0,0),(63,0),(63,62),(0,62)]
        face = [point(x,y) for x,y in corners]
        edge = [(x+round(5*sin(angle)),y-3) for x,y in face]
        d.polygon([face[0],face[1],edge[1],edge[0]], STEEL, INK)
        d.polygon([face[1],face[2],edge[2],edge[1]], DARK, INK)
        plate(corners, "#879795", INK)
        plate([(2,2),(15,2),(15,5),(7,13),(2,13)], "#627774", DARK)
        plate([(61,60),(49,60),(49,57),(57,49),(61,49)], "#627774", DARK)
        for x,y in ((6,5),(58,5),(6,56),(58,56)):
            d.point(point(x,y), IVORY)
        ring = [point(33 + 12*cos(k*pi/16),31 + 12*sin(k*pi/16)) for k in range(32)]
        d.line(ring+[ring[0]], BRONZE, width=4)
        d.line(ring+[ring[0]], "#ccaa72", width=2)
        center = point(33,31)
        for dx,dy in ((-10,-6),(10,-6),(0,12)):
            d.line([center, point(33+dx,31+dy)], "#bd9968", width=2)
        d.ellipse((center[0]-2,center[1]-2,center[0]+2,center[1]+2), COPPER, BRONZE)
        for y in (17,48):
            d.rectangle((7,y,11,y+7), STEEL, INK)
            d.line((8,y+1,8,y+5), JADE)
        frames.append(image)
    strip("vault_leaf", frames)


def cash_rack():
    image, d = canvas(54, 40)
    for x in (3,47):
        d.rectangle((x,1,x+3,34), STEEL, INK)
    for y in (25,4):
        d.polygon([(3,y),(50,y),(53,y+6),(0,y+6)], IVORY, "#6f7263")
        d.rectangle((1,y+6,52,y+9), "#b19f80", "#746e5e")
        d.line((3,y+6,50,y+6), CREAM)
    for x in (0,50):
        d.rounded_rectangle((x,8,x+3,39), 1, STEEL, INK)
        d.line((x+1,10,x+1,36), "#a9b5a4")
    image.save(HERE / "rack.png")


if __name__ == "__main__":
    entrance()
    rate_board()
    teller_counter()
    counting_machine()
    slip_tray()
    safe()
    vault()
    cash_rack()
