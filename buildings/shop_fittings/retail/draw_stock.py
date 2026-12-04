"""Native retail sprites. The original concept drawings are kept in art/."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
TEAL = "#496b65"
MINT = "#8ba999"
CREAM = "#f1dcb3"
WALNUT = "#735541"
WOOD = "#b48461"
NAVY = "#354f5d"
BLUE = "#668897"
TERRA = "#ae6957"


def blank(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)


def cigarette():
    image, d = blank(12, 4)
    d.rounded_rectangle((0, 0, 11, 3), 1, fill="#d6c7ab", outline="#786c60")
    d.line((1, 1, 7, 1), fill="#fff1d6")
    d.rectangle((8, 1, 10, 2), fill="#c38a56")
    d.point((8, 1), fill=CREAM)
    return image


def vape():
    image, d = blank(8, 14)
    d.rounded_rectangle((0, 3, 7, 13), 2, fill=BLUE, outline=NAVY)
    d.rounded_rectangle((2, 0, 5, 4), 1, fill="#526476", outline="#364650")
    d.line((2, 5, 2, 8), fill="#a3b8b6")
    d.line((1, 11, 6, 11), fill=TERRA)
    d.line((2, 12, 5, 12), fill="#d99778")
    return image


def lager():
    image, d = blank(12, 16)
    d.rounded_rectangle((0, 1, 11, 15), 3, fill=CREAM, outline="#666257")
    d.rectangle((1, 6, 10, 12), fill=NAVY)
    d.line((1, 7, 1, 11), fill=BLUE)
    d.line((4, 8, 7, 11, 9, 8), fill="#d4a05b")
    d.point((6, 8), fill="#eac783")
    d.ellipse((1, 0, 10, 4), fill="#c3c4b8", outline="#707875")
    d.line((5, 2, 7, 2), fill="#6f7774")
    d.line((3, 14, 8, 14), fill="#a6a99b")
    return image


def pack_case():
    image, d = blank(42, 22)
    d.rounded_rectangle((0, 0, 41, 21), 2, fill=MINT, outline=TEAL)
    for row in range(2):
        y = 3 + row * 9
        d.rectangle((2, y-1, 39, y+7), fill="#545e55")
        for col in range(6):
            x = 3 + col * 6
            tone = (TERRA, "#bd8069", NAVY, TEAL, TERRA, BLUE)[(col+row*2) % 6]
            d.rectangle((x, y, x+4, y+5), fill=CREAM)
            d.rectangle((x, y+2, x+4, y+4), fill=tone)
            d.point((x+2, y+3), fill=CREAM)
        d.line((2, y+6, 39, y+6), fill="#a3b29a")
    return image


def vape_rack():
    image, d = blank(22, 16)
    d.rounded_rectangle((0, 6, 21, 15), 2, fill=MINT, outline=TEAL)
    d.rectangle((2, 7, 19, 11), fill="#586c60")
    for x in (2, 8):
        d.rectangle((x, 1, x+5, 11), fill=CREAM, outline="#957e64")
        d.line((x+1, 2, x+4, 2), fill="#fff0cf")
        d.line((x+2, 5, x+3, 4), fill=BLUE)
        d.rectangle((x+1, 8, x+4, 10), fill=TERRA)
    d.line((1, 12, 20, 12), fill=TEAL)
    d.line((3, 13, 17, 13), fill=CREAM)
    return image


def arranged(sprite, positions, size):
    image, _ = blank(*size)
    for point in positions:
        image.alpha_composite(sprite, point)
    return image


def cigar():
    image, d = blank(17, 6)
    d.rounded_rectangle((0, 0, 16, 5), 2, fill="#996043", outline="#633f34")
    d.line((2, 1, 7, 1), fill="#bf8357")
    d.line((5, 4, 8, 1), fill="#784b38")
    d.rectangle((11, 0, 13, 5), fill="#c59955")
    d.line((12, 1, 12, 4), fill="#954f42")
    d.point((12, 2), fill=CREAM)
    d.line((1, 2, 1, 3), fill="#ba855f")
    return image


def humidor():
    image, d = blank(31, 26)
    d.rounded_rectangle((1, 0, 29, 13), 2, fill=WOOD, outline=WALNUT)
    d.rectangle((3, 2, 27, 11), fill="#996c54", outline="#835a46")
    d.ellipse((12, 3, 18, 9), fill=CREAM, outline="#665448")
    d.line((15, 6, 16, 4), fill=WALNUT)
    d.rounded_rectangle((0, 13, 30, 25), 2, fill=WOOD, outline=WALNUT)
    d.rectangle((2, 14, 28, 21), fill="#785344", outline="#b88b60")
    for x in (4, 15):
        d.rounded_rectangle((x, 15, x+9, 17), 1, fill="#ae7953", outline="#6e4937")
        d.line((x+7, 15, x+7, 17), fill="#d7ae62")
    for x in (3, 24):
        d.rectangle((x, 12, x+3, 13), fill="#caa267")
    d.line((2, 22, 28, 22), fill="#d6a477")
    d.rectangle((13, 22, 17, 24), fill="#c5a266", outline="#987642")
    return image


def wood_bin():
    image, d = blank(24, 15)
    d.rounded_rectangle((0, 0, 23, 14), 2, fill=WOOD, outline=WALNUT)
    d.rectangle((2, 2, 21, 11), fill="#795d4b")
    for x, tone in ((3, TEAL), (8, TEAL), (14, TERRA), (18, TERRA)):
        d.rectangle((x, 3, x+3, 8), fill=CREAM)
        d.line((x, 4, x+3, 4), fill=tone)
        d.point((x+1, 6), fill=tone)
    d.line((12, 1, 12, 9), fill="#c49c70")
    d.line((2, 9, 21, 9), fill="#dbaf80")
    d.line((2, 13, 21, 13), fill="#d2a87a")
    return image


def rocks_rum():
    image, d = blank(14, 13)
    d.polygon([(0,2),(2,0),(11,0),(13,2),(12,10),(10,12),(3,12),(1,10)],
              fill="#c5c3ab", outline="#756e60")
    d.ellipse((1, 0, 12, 4), fill="#b5ae97", outline="#e7d8bb")
    d.rectangle((2, 5, 11, 9), fill="#ad6d3c")
    d.ellipse((2, 4, 11, 6), fill="#d79c54")
    d.line((2, 3, 2, 7), fill="#f2dfbf")
    d.line((4, 10, 10, 10), fill="#958671")
    d.line((4, 11, 9, 11), fill="#d8ddc6")
    return image


def brass_tray():
    image, d = blank(26, 10)
    outline = [(0,2),(3,0),(22,0),(25,2),(23,3),(23,5),(25,6),
               (24,8),(21,9),(4,9),(1,8),(0,6),(2,5),(2,3)]
    d.polygon(outline, fill="#bd9559", outline="#806744")
    d.rounded_rectangle((3, 2, 22, 6), 2, fill="#9b784d")
    d.line((4, 1, 21, 1), fill="#e1c18a")
    d.line((4, 7, 21, 7), fill="#dec090")
    return image


def bake():
    sprites = {
        "cigarette": cigarette(), "vape": vape(), "lager": lager(),
        "wood_bin": wood_bin(), "rocks_rum": rocks_rum(), "brass_tray": brass_tray(),
        "cigar": cigar(), "humidor": humidor(),
        "pack_case": pack_case(), "vape_rack": vape_rack(),
        "lager_row": arranged(lager(), [(0, 0), (11, 0)], (23, 16)),
    }
    for name, image in sprites.items():
        image.save(ROOT / (name + ".png"))


if __name__ == "__main__":
    bake()
