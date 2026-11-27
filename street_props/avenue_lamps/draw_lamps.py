"""Paint the shared boulevard pole and its east/west arms at native size."""

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).parent
SIZE = (98, 96)
EDGE = "#435049"
DARK = "#657466"
METAL = "#91a28c"
LIGHT = "#bac7ad"


def draw_lamp(name, arms):
    body = Image.new("RGBA", SIZE)
    glass = Image.new("RGBA", SIZE)
    shade = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(body)
    glow = ImageDraw.Draw(glass)
    shadow = ImageDraw.Draw(shade)
    shadow.line((35, 87, 67, 92), fill=(58, 65, 57, 52), width=3)
    for side in arms:
        x = 35 + 26 * side
        path = [(35, 15), (35 + side * 8, 15), (35 + side * 15, 9), (x, 9)]
        pen.line(path, fill=EDGE, width=4)
        pen.line([(px, py - 1) for px, py in path], fill=METAL, width=2)
        pen.rounded_rectangle((x - 7, 7, x + 7, 12), 2, fill=EDGE)
        pen.line((x - 5, 10, x + 5, 10), fill="#ecdbb1", width=2)
        glow.line((x - 5, 10, x + 5, 10), fill="#ffe9bc", width=2)
        pen.polygon(
            [
                (x - 8, 8),
                (x - 6, 5),
                (x - 3, 4),
                (x + 4, 4),
                (x + 8, 7),
                (x + 8, 9),
                (x - 8, 9),
            ],
            fill=DARK,
            outline=EDGE,
        )
        pen.line((x - 5, 6, x + 3, 5), fill=LIGHT)
        shadow.line((67, 92, 67 + side * 19, 92), fill=(58, 65, 57, 52), width=2)
        shadow.ellipse((61 + side * 19, 90, 73 + side * 19, 93), fill=(58, 65, 57, 52))
    pen.rounded_rectangle((29, 82, 41, 88), 2, fill=DARK, outline=EDGE)
    pen.ellipse((29, 80, 41, 85), fill=METAL, outline=EDGE)
    pen.rectangle((33, 11, 37, 82), fill=DARK, outline=EDGE)
    pen.line((34, 14, 34, 81), fill=METAL)
    pen.rounded_rectangle((31, 76, 39, 83), 2, fill=METAL, outline=EDGE)
    pen.line((32, 79, 32, 81), fill=LIGHT)
    pen.rounded_rectangle((31, 8, 39, 17), 3, fill=METAL, outline=EDGE)
    pen.line((32, 12, 38, 12), fill="#c8af78")
    pen.line((34, 8, 35, 7), fill=EDGE, width=2)
    body.save(OUT / f"{name}.png")
    glass.save(OUT / f"{name}_glass.png")
    shade.save(OUT / f"{name}_shadow.png")


if __name__ == "__main__":
    draw_lamp("twin", (-1, 1))
    draw_lamp("east", (1,))
    draw_lamp("west", (-1,))
