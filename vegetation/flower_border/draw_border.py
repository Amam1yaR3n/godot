"""A low strip of blanket flowers, with open, budding and resting foliage."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
OUT, LEAF, TIP = "#485a43", "#778b61", "#a6ad79"
HEAD, PETAL, GOLD, DISC = "#874e40", "#d6805d", "#eeb584", "#a45e42"


def rosette(d, x, y, flower, lean):
    for dx, dy in [(-6, -3), (-3, -6), (2, -7), (5, -5), (6, -2)]:
        d.polygon(
            [
                (x, y),
                (x + dx // 2 - 1, y + dy // 2),
                (x + dx, y + dy),
                (x + dx // 2 + 1, y + dy // 2 + 1),
                (x + 1, y),
            ],
            fill=OUT,
        )
        d.line([(x, y - 1), (x + dx // 2, y + dy // 2), (x + dx - 1, y + dy + 1)], fill=LEAF)
    d.line((x - 3, y - 4, x - 2, y - 3), fill=TIP)
    if not flower:
        return
    cx, cy = x + lean, y - 8
    d.line([(x, y - 2), (x, cy + 3), (cx, cy)], fill=OUT)
    d.polygon(
        [
            (cx - 3, cy - 1),
            (cx - 2, cy - 2),
            (cx - 1, cy - 2),
            (cx, cy - 3),
            (cx + 2, cy - 2),
            (cx + 3, cy - 1),
            (cx + 3, cy + 1),
            (cx + 1, cy + 2),
            (cx - 1, cy + 2),
            (cx - 3, cy + 1),
        ],
        fill=HEAD,
    )
    d.line((cx - 2, cy - 1, cx - 1, cy - 2), fill=GOLD)
    d.line((cx, cy - 2, cx + 1, cy - 2), fill=PETAL)
    d.line((cx + 1, cy - 1, cx + 2, cy), fill=GOLD)
    d.line((cx - 2, cy, cx + 1, cy + 1), fill=PETAL)
    d.point((cx, cy), fill=DISC)


def pressed_rosette(d, x, y, flower, lean):
    # Stems lie across the soil with a frayed end and a few loose petals.
    direction = -1 if lean < 0 else 1
    for dx, dy in ((-4,0),(-2,2),(5,1),(7,-1)):
        tip = (x + dx*direction, y + dy)
        d.line([(x,y-1),tip], fill=OUT, width=2)
        d.point(tip, fill=LEAF)
    d.line([(x,y),(x+direction*5,y-1)], fill=TIP)
    if flower:
        d.line([(x+direction*5,y-2),(x+direction*7,y-2)], fill=HEAD, width=2)
        d.point((x+direction*6,y-2), fill=PETAL)
        d.point((x-direction*3,y+2), fill=GOLD)


def piece(col, row, painter=rosette):
    # Long, short, tapered left, tapered right. Pairs align on 48/24 px centers.
    lengths = (48, 24, 24, 24)
    width = lengths[col]
    image = Image.new("RGBA", (48, 20))
    d = ImageDraw.Draw(image)
    start = (48 - width) // 2
    roots = [(x, 13 + (i % 3) - 1) for i, x in enumerate(range(start + 4, start + width, 8))]
    for i, (x, y) in enumerate(roots):
        end = (col == 2 and i == 0) or (col == 3 and i == len(roots) - 1)
        painter(
            d,
            x,
            y + (2 if end else 0),
            not end and (row == 0 or row == 1 and i % 3 == 1),
            1 if i % 2 else -1,
        )
    for i, (x, y) in enumerate(roots[:-1]):
        painter(d, x + 4, y + 4, row == 0 and i % 2 == 0, -1)
    return image


if __name__ == "__main__":
    for filename, painter in (("border.png", rosette), ("border_pressed.png", pressed_rosette)):
        atlas = Image.new("RGBA", (192, 60))
        for row in range(3):
            for col in range(4):
                atlas.paste(piece(col, row, painter), (48 * col, 20 * row))
        atlas.save(HERE / filename)
