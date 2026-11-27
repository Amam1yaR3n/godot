"""Draw a headlight beam and its visible lenses at the car's map resolution."""
from math import hypot
from pathlib import Path

from PIL import Image, ImageColor, ImageFilter

HERE = Path(__file__).resolve().parent


def smoothstep(start, end, value):
    t = min(1.0, max(0.0, (value - start) / (end - start)))
    return t * t * (3.0 - 2.0 * t)


def draw_beam():
    beam = Image.new("RGB", (192, 144))
    for y in range(beam.height):
        side = abs(y + 0.5 - beam.height / 2)
        for x in range(beam.width):
            reach = x + 0.5
            width = 3 + reach * 0.37
            edge = 1 - smoothstep(0.12, 1, side / width)
            distance = 1 - smoothstep(12, beam.width, hypot(reach, side))
            value = round(255 * edge * distance * smoothstep(0, 3, reach))
            beam.putpixel((x, y), (value, value, value))
    beam.save(HERE / "headlight_beam.png")


def draw_lenses():
    # Wheel animation leaves the lamps fixed. Reuse their painted glass silhouettes.
    with Image.open(HERE / "rolling.png") as atlas:
        column = atlas.crop((0, 0, atlas.width // 12, atlas.height)).convert("RGB")
    glass = {ImageColor.getrgb("#f6d398"), ImageColor.getrgb("#f5d598")}
    lens = Image.new("L", column.size)
    lens.putdata([255 if color in glass else 0 for color in column.getdata()])
    near_lens = lens.filter(ImageFilter.MaxFilter(3))
    output = Image.new("RGBA", column.size)
    highlight = ImageColor.getrgb("#fff5df")
    for i, color in enumerate(column.getdata()):
        xy = i % column.width, i // column.width
        if lens.getpixel(xy):
            output.putpixel(xy, (255, 235, 181, 255))
        elif color == highlight and near_lens.getpixel(xy):
            output.putpixel(xy, (255, 251, 227, 255))
    output.save(HERE / "headlight_lenses.png")


if __name__ == "__main__":
    draw_beam()
    draw_lenses()
