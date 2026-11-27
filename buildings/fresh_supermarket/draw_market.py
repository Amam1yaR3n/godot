from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))

from commercial_pixel import Building, Facade, VIEWS, LIGHT, CREAM, SAND, INK, TRIM, FRAME, GOLD, corners
from urban_pixel import lettering, shrub

BODY = (-148, -85, 149, 64)
MOSS = "#819476"
LEAF = "#5f765d"
WOOD = "#ab8260"
STEEL = "#88958b"


def groceries(f, x, width):
    f.window(x, x + width, 5, 59, 2, "#8f9a8b")
    for shelf in range(2):
        height = 12 + shelf * 17
        for i in range(5):
            left = x + 4 + i * (width - 6) // 5
            color = (GOLD, "#82976f", "#ba8669", SAND)[(i + shelf) % 4]
            f.rect(left, height, left + 4, height + 6 + (i + shelf) % 4, color)
        f.line(x + 2, height - 1, x + width - 2, height - 1, WOOD, 2)


def canopy(b):
    for x in range(-145, 146, 32):
        for dx, start, end, color in ((0, 64, 69, "#a6b18b"), (16, 69, 64, MOSS)):
            left = x + dx
            right = min(left + 16, 149)
            if right <= left:
                continue
            end = start + (end - start) * (right - left) / 16
            b.face([(left, 61, start + 8), (right, 61, end + 8),
                    (right, 81, end), (left, 81, start)], color, LEAF)
            b.face([(left, 81, start), (right, 81, end),
                    (right, 81, end - 3), (left, 81, start - 3)], LEAF)


def marquee(b):
    outline = [(-44, 74), (-44, 86), (-24, 86), (-15, 94), (-7, 98),
               (7, 98), (15, 94), (24, 86), (44, 86), (44, 74)]
    b.face([(x, 63, h) for x, h in outline], SAND, LEAF)
    for (left, start), (right, end) in zip(outline, outline[1:]):
        b.face([(left, 63, start), (right, 63, end),
                (right, 68, end), (left, 68, start)], MOSS, LEAF)
    if b.view == "Front":
        b.face([(x, 68, h) for x, h in outline], LIGHT, LEAF)
        f = Facade(b, (-44, 63, 44, 68))
        lettering(f, 21, 83, "FRESH MARKET", LEAF)
        f.poly([(40, 93), (43, 94), (48, 93), (47, 88), (42, 87), (39, 89)], "#b86a50")
        f.line(44, 93, 46, 96, LEAF, 2)


def market(b):
    b.layer("Market", BODY, solid=True)
    if b.view == "Back":
        canopy(b)
        marquee(b)
    b.box(BODY, 0, 79, LIGHT, CREAM)
    f = Facade(b, BODY)
    f.rect(1, 1, f.width - 1, 5, SAND)
    if b.view == "Front":
        for x, width in ((10, 43), (57, 44), (197, 43), (244, 44)):
            groceries(f, x, width)
        for x in (107, 129, 151, 173):
            f.door(x, 22, h=50)
            f.line(x + 2, 21, x + 20, 21, CREAM, 2)
        f.window(108, 194, 52, 60, 4)
    elif b.view == "Back":
        f.shutter(34, 112, 55)
        f.rect(56, 60, 91, 65, TRIM, INK)
        f.rect(59, 61, 88, 63, LIGHT)
        for x in (28, 116):
            f.rect(x, 1, x + 3, 16, GOLD, INK)
        f.door(152, 22, h=48, glass=False)
        f.window(211, 275, 34, 58, 4)
        for x in (124, 184):
            f.rect(x, 7, x + 13, 32, SAND, TRIM)
            for h in range(15, 27, 4):
                f.line(x + 3, h, x + 10, h, INK)
    else:
        groceries(f, 15, 49)
        f.window(79, 134, 35, 59, 3)
        f.rect(138, 4, 141, 76, SAND, TRIM)
    b.roof(BODY, 80)
    deck = (-145, -82, 146, 61)
    b.face([(*p, 81) for p in corners(deck)], "#a79b8e", TRIM)
    for y in (-47, -5, 34):
        b.line([(-144, y, 81), (145, y, 81)], "#9e9288")
    for x in (-68, 10, 88):
        b.line([(x, -81, 81), (x, 60, 81)], "#a1958b")
    pipe = [(-116, -54, 82), (-116, -12, 82), (-76, -12, 82)]
    b.line(pipe, INK, 3)
    b.line([(x, y, h + 1) for x, y, h in pipe], SAND)
    b.unit((-121, -64, -88, -34), 82)
    cx, cy = b.project(-105, -49, 90)
    b.pen.ellipse((cx-7, cy-4, cx+7, cy+4), "#8c9184", INK)
    for dy in (-2, 0, 2):
        b.pen.line((cx-4, cy+dy, cx+4, cy+dy), "#b8bcaa")
    b.unit((82, -47, 105, -29), 82)
    b.box((67, 19, 77, 29), 81, 87, SAND, TRIM)
    cx, cy = b.project(72, 24, 88)
    b.pen.ellipse((cx-6, cy-3, cx+6, cy+3), LIGHT, INK)
    if b.view != "Back":
        canopy(b)
        marquee(b)


def carts(b):
    rect = (-160, 65, -109, 98)
    b.layer("CartShelter", rect, solid=True)
    b.box(rect, 0, 3, SAND, TRIM)
    for x in (-156, -141, -126):
        cart = (x, 77, x + 12, 90)
        b.box(cart, 6, 15, STEEL, "#a4ada2")
        f = Facade(b, cart)
        for dx in range(2, f.width - 1, 4):
            f.line(dx, 7, dx, 15, FRAME)
        f.line(1, 11, f.width - 1, 11, FRAME)
        for dx in (2, f.width - 3):
            f.rect(dx, 3, dx + 2, 6, INK)
        b.line([(x, 77, 19), (x + 12, 77, 19)], WOOD, 2)
    for x in (-160, -111):
        b.box((x, 92, x + 3, 96), 3, 35, STEEL, TRIM)
    for left, right, low, high in ((-163, -135, 34, 44), (-135, -105, 44, 34)):
        b.face([(left, 62, low), (right, 62, high),
                (right, 99, high), (left, 99, low)], MOSS, INK)


def produce(b):
    b.layer("ProduceBins", (-96, 67, -24, 88), solid=True)
    for i, color in enumerate(("#c98261", "#d6a65f", "#93a46c")):
        x = -96 + i * 24
        b.box((x, 67, x + 23, 88), 0, 13, WOOD, "#ac8261")
        b.line([(x + 3, 88, 9), (x + 20, 88, 9)], GOLD)
        for j in range(8):
            cx, cy = b.project(x + 4 + j % 4 * 5, 71 + j // 4 * 9, 15)
            b.pen.ellipse((cx - 3, cy - 3, cx + 3, cy + 2), color, TRIM)
            b.pen.point((cx - 1, cy - 2), LIGHT)


def flowers(b):
    rect = (96, 68, 140, 82)
    b.layer("FlowerStand", rect, solid=True)
    b.box(rect, 0, 9, WOOD, "#b58d69")
    for i, x in enumerate((103, 113, 124, 134)):
        shrub(b, x, 74, 12, 6)
        cx, cy = b.project(x, 74, 15)
        for dx, dy in ((-2, 0), (1, -2)):
            b.pen.rectangle((cx+dx, cy+dy, cx+dx+1, cy+dy+1),
                            (LIGHT, "#d9a18f")[i % 2])


if __name__ == "__main__":
    for view in VIEWS:
        building = Building(view)
        building.ground((-165, -91, 156, 105))
        building.shadow(BODY)
        market(building)
        carts(building)
        produce(building)
        flowers(building)
        building.save(HERE, "FreshSupermarket", "")
