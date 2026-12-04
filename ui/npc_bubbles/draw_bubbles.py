"""Bake all spoken lines and symbols on a shared pixel grid with a common tail."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CELL = (112, 36)
COLUMNS = 8
EDGE, CREAM, SHADE = "#58413b", "#fff3dd", "#e8cfb1"
INK = "#513832"


def bubble(width, height):
    image = Image.new("RGBA", CELL)
    draw = ImageDraw.Draw(image)
    cx = 59
    x = cx - width // 2
    y = CELL[1] - height - 6
    right, base = x + width - 1, y + height - 1
    draw.polygon([(x+5,y), (right-5,y), (right-2,y+2), (right,y+5),
                  (right,base-5), (right-2,base-2), (right-5,base), (61,base),
                  (55,base+6), (53,base+6), (53,base), (x+5,base),
                  (x+2,base-2), (x,base-5), (x,y+5), (x+2,y+2)], fill=EDGE)
    draw.polygon([(x+5,y+2), (right-5,y+2), (right-2,y+5),
                  (right-2,base-5), (right-5,base-2), (60,base-2),
                  (55,base+3), (55,base-2), (x+5,base-2), (x+2,base-5),
                  (x+2,y+5)], fill=SHADE)
    draw.polygon([(x+5,y+2), (right-5,y+2), (right-2,y+5),
                  (right-2,base-7), (right-5,base-4), (60,base-4),
                  (55,base+1), (55,base-4), (x+5,base-4), (x+2,base-7),
                  (x+2,y+5)], fill=CREAM)
    return image, (cx, y + height // 2 - 1)


def symbol_frame(rows, palette):
    image, (cx, cy) = bubble(29, 26)
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(rows):
        for x, code in enumerate(row):
            if code != ".":
                draw.point((cx+x-len(rows[0])//2, cy+y-len(rows)//2), fill=palette[code])
    return image


def heart():
    rows = [
        "..ooo...ooo..", ".orrro.orrro.", "orprrrorrrrro",
        "orprrrrrrrrro", "orrrrrrrrrrro", "orrrrrrrrrrso", ".orrrrrrrrso.",
        "..orrrrrrso..", "...orrrrso...", "....orrso....", ".....oso.....", "......o......",
    ]
    return symbol_frame(rows, {"o": "#81444a", "r": "#d96d75", "s": "#ba5664", "p": "#ffb0a6"})


def anger():
    # Four bent strokes leave a hollow, four-pointed center.
    corner = ["....rr", "....hr", "....hr", "...rhr", "rrrhr.", "rrrr.."]
    blank = "." * 14
    rows = [r + ".." + r[::-1] for r in corner]
    return symbol_frame(rows + [blank, blank] + rows[::-1], {"r": "#a04a40", "h": "#d87a60"})


def startled():
    rows = ["..ooo..", ".ohhgo.", ".ohggo.", ".ogggo.", ".ogggo.",
            "..oggo.", "..ogo..", "..ogo..", "...o...", ".......", ".......",
            "..ooo..", ".ohggo.", ".ogggo.", "..ooo.."]
    return symbol_frame(rows, {"o": "#80552f", "g": "#e5a44e", "h": "#ffe4a7"})


def extra_symbol(key, shift=(0, 0)):
    # Draw on a separate 19x19 grid so every mark shares the same optical center.
    mark = Image.new("RGBA", (19, 19))
    d = ImageDraw.Draw(mark)
    teal, mint = "#416767", "#77a99b"
    plum, lilac = "#70536e", "#b38ab1"
    ochre, gold = "#96652f", "#f6bd5e"
    red, coral = "#904a49", "#dd796d"

    def star(x, y, r):
        d.polygon([(x,y-r), (x+2,y-2), (x+r,y), (x+2,y+2),
                   (x,y+r), (x-2,y+2), (x-r,y), (x-2,y-2)], fill=gold, outline=ochre)
        d.line((x,y-2,x,y+1), fill="#fff0bb")

    if key == "sparkles":
        star(6, 7, 6)
        star(14, 13, 4)
    elif key == "note":
        d.polygon([(9,2),(12,2),(16,5),(16,9),(12,7),(11,7),(11,13),
                   (9,16),(4,16),(2,14),(3,11),(6,10),(9,10)], fill=mint, outline=teal)
        d.line((5,12,7,12), fill="#c4dba8")
    elif key in ("question", "disbelief"):
        x = 2 if key == "disbelief" else 5
        points = [(x,6),(x+1,3),(x+3,2),(x+6,2),(x+8,4),(x+8,6),
                  (x+7,8),(x+4,10),(x+4,12)]
        d.line(points, fill=teal, width=3)
        d.line(points[1:5], fill=mint)
        d.rectangle((x+3,14,x+5,16), fill=teal)
        if key == "disbelief":
            d.polygon([(14,3),(17,3),(16,11),(14,11)], fill=ochre)
            d.rectangle((14,14,16,16), fill=ochre)
    elif key == "sweat":
        d.polygon([(11,2),(11,8),(8,12),(4,12),(2,10),(2,7),(5,4)],
                  fill="#82b6c7", outline="#46798a")
        d.line((4,8,7,5), fill="#d4eee8")
        d.polygon([(16,9),(17,14),(15,16),(12,16),(11,14),(12,12)],
                  fill="#99cbd0", outline="#46798a")
    elif key == "tangle":
        d.line([(2,12),(3,7),(7,4),(12,4),(13,6),(11,10),(6,13),(4,12),
                (5,8),(11,6),(15,7),(17,10),(15,13),(10,15),(8,13),(8,9),(13,4)],
               fill=plum, width=2)
    elif key == "ellipsis":
        for x in (2, 8, 14):
            d.rectangle((x,9,x+2,11), fill=INK)
    elif key == "cross":
        d.polygon([(3,5),(5,3),(9,7),(13,3),(16,5),(12,10),(16,14),
                   (14,16),(9,12),(5,16),(2,14),(6,10)], fill=coral, outline=red)
    elif key == "broken_heart":
        _, (cx, cy) = bubble(29, 26)
        source = heart().crop((cx-6,cy-6,cx+7,cy+6))
        # Split the two halves along a jagged fault and draw each exposed edge.
        for y, split in enumerate((7,7,6,6,5,6,7,7,6,5,6,6)):
            for x in range(source.width):
                color = source.getpixel((x,y))
                if color[3]:
                    dest_x = x + (1 if x < split else 4)
                    mark.putpixel((dest_x,y+3), color)
                    if x in (split-1, split):
                        d.point((dest_x,y+3), fill=red)
    elif key == "puff":
        d.polygon([(1,11),(3,9),(3,6),(6,4),(8,5),(10,3),(13,4),(14,7),
                   (16,8),(16,11),(14,13),(11,13),(9,15),(6,14),(5,12)],
                  fill="#efe5ce", outline="#957a68")
        d.line((5,7,7,6), fill="#fffaf0")
        d.line((14,15,17,16), fill="#ad9482")
    elif key == "sleep":
        for x,y,w,h in ((2,3,8,9),(12,10,5,6)):
            d.line([(x,y),(x+w,y),(x,y+h),(x+w,y+h)], fill=plum, width=2)
            d.line((x,y,x+w-1,y), fill=lilac)
    elif key == "spiral":
        d.line([(3,14),(2,12),(2,7),(4,4),(7,2),(12,2),(15,4),(17,7),
                (17,12),(14,15),(10,16),(6,14),(5,11),(6,7),(9,6),(12,7),
                (13,10),(11,12),(9,11)], fill=plum, width=2)
        d.line((7,2,11,2), fill=lilac)
    elif key == "bulb":
        d.polygon([(6,12),(4,9),(4,6),(6,3),(10,2),(13,4),(14,7),
                   (13,10),(11,12),(11,14),(7,14)], fill=gold, outline=ochre)
        d.line((6,7,8,5), fill="#fff4c4", width=2)
        d.rectangle((7,14,11,16), fill=teal)
        d.line((8,17,10,17), fill=teal)
        for ray in ((1,6,2,7),(16,5,17,4),(16,10,18,10)):
            d.line(ray, fill=ochre)
    else:
        raise KeyError(key)
    image, (cx, cy) = bubble(29, 26)
    image.alpha_composite(mark, (cx-9+shift[0],cy-9+shift[1]))
    return image


def text_frame(line, font):
    words = line.rstrip("！？。…")
    punctuation = line[len(words):]
    glyphs = Image.new("1", (CELL[0], 28))
    ImageDraw.Draw(glyphs).text((0,0), words, font=font, fill=1, anchor="lt")
    glyphs = glyphs.crop(glyphs.getbbox())
    # Keep punctuation compact and aligned even when the CJK font has wide bearings.
    endings = {"！": ["xxx"]*8 + [".x."]*3 + ["...", "...", "xxx", "xxx"],
               "？": [".xxxx.", "xxxxxx", "xx..xx", "....xx", "...xx.", "..xx..",
                     "..xx..", "..xx..", "......", "......", "..xx..", "..xx.."],
               "。": [".xxx.", "xx.xx", "xx.xx", ".xxx."],
               "……": ["xx.xx.xx..xx.xx.xx"] * 2}
    rows = endings[punctuation]
    width = glyphs.width + 3 + len(rows[0])
    image, (cx, cy) = bubble(max(33, width+12), 30)
    x = cx - width//2
    image.paste(INK, (x, cy-glyphs.height//2), glyphs)
    py = cy + 8 - len(rows) if punctuation != "……" else cy+3
    d = ImageDraw.Draw(image)
    for y, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "x":
                d.point((x+glyphs.width+3+i, py+y), fill=INK)
    return image


if __name__ == "__main__":
    font = ImageFont.truetype(str(HERE.parent / "fonts/ChineseFallback.woff"), 19)
    pools = json.loads((HERE / "lines.json").read_text())
    entries = sorted({entry for pool in pools.values() for entry in pool})
    moving = [("note", (0,-2)), ("puff", (2,-1))]
    rows = (len(entries) + len(moving) + COLUMNS - 1) // COLUMNS
    atlas = Image.new("RGBA", (CELL[0]*COLUMNS, CELL[1]*rows))
    originals = {"@heart": heart, "@angry": anger, "@startled": startled}
    for i, entry in enumerate(entries):
        if entry in originals:
            frame = originals[entry]()
        elif entry.startswith("@"):
            frame = extra_symbol(entry[1:])
        else:
            frame = text_frame(entry, font)
        assert frame.getbbox()[0] > 0 and frame.getbbox()[2] < CELL[0], entry
        atlas.paste(frame, (CELL[0]*(i%COLUMNS), CELL[1]*(i//COLUMNS)))
    for i, (key, shift) in enumerate(moving, start=len(entries)):
        atlas.paste(extra_symbol(key, shift), (CELL[0]*(i%COLUMNS), CELL[1]*(i//COLUMNS)))
    atlas.save(HERE / "bubbles.png")
