"""Draw Palm RX at the native scale of the Old Market storefronts."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "art_tools"))
from commercial_pixel import Building
from swing_door import swing_sheet

TILE, GROUT, CREAM = "#e7d8bf", "#ccbaa4", "#f5e6c8"
JADE, DEEP, MINT = "#57907b", "#375f56", "#9abb9f"
BRASS, WALNUT, INK = "#d7aa67", "#775944", "#524e49"
BODY = (-50, -25, 50, 29)


def bottle(p, x, base, width, height):
    top = base - height
    p.rectangle((x + 1, top, x + width - 2, top + 2), fill="#c8b9a2", outline="#786b60")
    p.rectangle((x, top + 4, x + width - 1, base), fill="#a06d48", outline="#705441")
    p.line((x + 1, top + 3, x + width - 2, top + 3), fill="#b48050")
    p.line((x + 1, top + 5, x + 1, top + 6), fill="#ddaa67")
    p.rectangle((x + 1, base - 3, x + width - 2, base - 1), fill="#e7cda1")


def carton(p, x, base, width, height, stripe):
    p.rectangle((x, base - height, x + width - 1, base), fill="#e5d4b1", outline="#88785f")
    p.line((x + 1, base - height + 2, x + width - 2, base - height + 2), fill=stripe)


def shop_window(p, x, y):
    p.rectangle((x, y, x + 49, y + 35), fill="#ead7b6", outline="#998975")
    p.rectangle((x + 2, y + 2, x + 47, y + 32), fill="#607874", outline=INK)
    p.rectangle((x + 3, y + 3, x + 46, y + 5), fill="#536966")
    for dx, width, height in [(7, 6, 10), (16, 8, 13), (27, 6, 11), (37, 5, 9)]:
        bottle(p, x + dx, y + 16, width, height)
    bottle(p, x + 6, y + 30, 7, 10)
    bottle(p, x + 15, y + 30, 6, 9)
    carton(p, x + 25, y + 30, 9, 7, JADE)
    carton(p, x + 36, y + 30, 8, 10, "#b58064")
    for base in (17, 31):
        p.line((x + 3, y + base, x + 46, y + base), fill="#d0af82")
        p.line((x + 3, y + base + 1, x + 46, y + base + 1), fill=WALNUT)
    p.line((x + 4, y + 9, x + 9, y + 4), fill="#9caea0")
    p.rectangle((x - 1, y + 34, x + 50, y + 36), fill=CREAM, outline="#a99a81")


def entrance(p, x, y):
    # The fixed casing surrounds the exact 20 x 37 opening of the swinging leaf.
    p.rectangle((x - 3, y - 3, x + 22, y + 38), fill="#ead8b8", outline="#a39178")
    p.rectangle((x, y, x + 19, y + 36), fill="#68645a", outline=INK)
    for shelf in (10, 18):
        for dx in (3, 9, 14):
            carton(p, x + dx, y + shelf, 4, 4 + dx % 3, JADE)
        p.line((x + 1, y + shelf + 1, x + 18, y + shelf + 1), fill="#c39a70")
    for dx in (2, 10):
        for top in (21, 27):
            p.rectangle((x + dx, y + top, x + dx + 7, y + top + 5), fill="#aa805e", outline=WALNUT)
            p.line((x + dx + 3, y + top + 2, x + dx + 5, y + top + 2), fill=BRASS)
    p.rectangle((x - 4, y + 37, x + 23, y + 39), fill="#ddcdb3", outline="#998873")


def sign(p, x, y):
    p.rounded_rectangle((x, y, x + 81, y + 15), radius=3, fill="#bf985f", outline=DEEP)
    p.rounded_rectangle((x + 2, y + 1, x + 79, y + 13), radius=2, fill="#f4dfb7", outline="#dbba82")
    glyphs = {"P": (30,17,17,30,16,16,16), "A": (14,17,17,31,17,17,17),
              "L": (16,16,16,16,16,16,31), "M": (17,27,21,21,17,17,17),
              "R": (30,17,17,30,20,18,17), "X": (17,17,10,4,10,17,17)}
    cursor = x + 17
    for letter in "PALM RX":
        if letter == " ":
            cursor += 5
            continue
        for j, bits in enumerate(glyphs[letter]):
            for i in range(5):
                if bits & (16 >> i):
                    p.point((cursor + i, y + 4 + j), fill="#643f39")
        cursor += 7
    # Palm fronds on the enamel plate flank the wordmark.
    for start, direction in ((x + 6, 1), (x + 75, -1)):
        for end_x, end_y in ((6, -3), (7, 0), (5, 3), (3, 5)):
            p.line((start, y + 5, start + direction * end_x, y + 5 + end_y), fill=JADE)
        p.line((start, y + 5, start + direction * 2, y + 10), fill=DEEP)


def roof_cross(p, x, y):
    for leg in (5, 17):
        p.rectangle((x + leg, y + 16, x + leg + 2, y + 29), fill="#a49b86", outline="#625e53")
        p.line((x + leg - 2, y + 30, x + leg + 3, y + 30), fill="#756c5d")
    def profile(arm, half):
        return [(x + 11 + dx, y + 11 + dy) for dx, dy in
                [(-arm,-half), (arm,-half), (arm,-arm), (half,-arm), (half,arm),
                 (arm,arm), (arm,half), (-arm,half), (-arm,arm), (-half,arm),
                 (-half,-arm), (-arm,-arm)]]
    p.polygon(profile(4, 11), fill=CREAM, outline=DEEP)
    p.polygon(profile(2, 9), fill="#67a583", outline="#4e826c")


def door_face(s):
    s.panel(0, 0, 19, 36, "#99755c", "#605449")
    s.panel(2, 2, 17, 30, (123, 155, 143, 125), "#665c4f")
    s.line([(8, 3), (3, 8)], "#c1c7ac")
    s.line([(11, 3), (5, 9)], "#95aca1")
    s.line([(2, 23), (17, 23)], "#806f5b")
    s.line([(16, 16), (17, 16), (17, 23), (16, 23)], "#624e3b")
    s.line([(16, 17), (16, 22)], BRASS)
    s.line([(2, 33), (17, 33)], "#b18a66")


def build():
    b = Building("Front")
    b.ground((-52, -26, 52, 42))
    b.shadow(BODY)
    b.layer("Pharmacy", BODY, solid=True)
    b.box(BODY, 0, 70, TILE, TILE, INK)
    p = b.pen
    left, floor = b.project(BODY[0], BODY[3])
    for row, h in enumerate(range(8, 54, 7)):
        y = floor - h
        p.line((left + 1, y, left + 99, y), fill=GROUT)
        for dx in range(6 + row % 2 * 8, 100, 16):
            p.line((left + dx, y + 1, left + dx, y + 6), fill=GROUT)
    b.box((-51,-26,51,30), 58, 70, MINT, JADE, DEEP)
    b.box((-52,-27,52,31), 68, 72, MINT, DEEP, DEEP)
    b.box((-48,-24,48,26), 72, 73, "#c9baa3", "#b5a28c", "#877e6b")
    b.box((-51,-26,51,-22), 72, 77, MINT, JADE, DEEP)
    vx, vy = b.project(31,-12,74)
    p.rectangle((vx-6,vy-1,vx+6,vy+2), fill="#b5ab99", outline="#766f62")
    p.rectangle((vx-4,vy-6,vx+4,vy), fill="#b9af99", outline="#746e61")
    p.ellipse((vx-7,vy-13,vx+7,vy-4), fill="#cdc2ac", outline="#776f61")
    for dx in (-4,0,4):
        p.line((vx+dx,vy-11,vx+dx-1,vy-7), fill="#9b9380")
    roof_cross(p, left + 12, floor - 98)
    shop_window(p, left + 6, floor - 40)
    entrance(p, left + 69, floor - 38)
    sign(p, left + 9, floor - 61)
    b.instance("PharmacyEntrance", "res://buildings/palm_rx/entrance/PharmacyDoor.tscn", 29, 31)
    b.save(HERE, "PalmRx", "")
    swing_sheet((26, 49), (2, 9), door_face).save(HERE / "entrance/pharmacy_leaf.png")


if __name__ == "__main__":
    build()
