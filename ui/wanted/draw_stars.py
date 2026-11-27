"""Draw both wanted-star states at the game's 4× window density."""
from pathlib import Path

from PIL import Image, ImageFilter

WIDTH, HEIGHT = 44, 52
HALF_BASE, RISE = 21.5, 37.5


def inside_triangle(x, y):
    return y <= 12.5 and RISE * abs(x) <= HALF_BASE * (y + 25)


mask = Image.new("L", (WIDTH, HEIGHT))
for py in range(HEIGHT):
    for px in range(WIDTH):
        x, y = px + 0.5 - WIDTH / 2, py + 0.5 - HEIGHT / 2
        if inside_triangle(x, y) or inside_triangle(x, -y):
            mask.putpixel((px, py), 255)

outline_width = 2
core = mask.filter(ImageFilter.MinFilter(2 * outline_width + 1))
sheet = Image.new("RGBA", (2 * WIDTH, HEIGHT))
for state, (edge, ink) in enumerate([("white", "black"), ("black", "white")]):
    at = (state * WIDTH, 0)
    sheet.paste(edge, at, mask)
    sheet.paste(ink, at, core)
sheet.save(Path(__file__).with_name("stars.png"))
