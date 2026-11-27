"""Paint native-size indexed sketches on an empty RGBA canvas."""
from pathlib import Path
from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parent


def paint(name, rows, palette):
    lines = rows.strip().split()
    art = Image.new('RGBA', (max(map(len, lines)), len(lines)))
    inks = {key: ImageColor.getrgb(value) + (255,) for key, value in palette.items()}
    for y, line in enumerate(lines):
        for x, mark in enumerate(line):
            if mark != '.':
                art.putpixel((x, y), inks[mark])
    art.save(ROOT / (name + '.png'))
