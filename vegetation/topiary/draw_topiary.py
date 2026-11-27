"""Two native sizes of each clipped shrub, rooted at the same atlas anchor."""

from pathlib import Path
from math import sin
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent
CELL = (54, 64)
ROOT = (23, 57)
RIM = "#405342"
DEEP = "#536e54"
GREEN = "#75885e"
PALE = "#9aa774"
SUN = "#b6b77e"


def leaf_sprays(pen, x, y, w, h):
    for u, v in ((0.27, 0.32), (0.48, 0.18), (0.68, 0.46), (0.39, 0.61), (0.74, 0.71)):
        a, b = x + round(w * u), y + round(h * v)
        pen.line([(a - 1, b), (a, b), (a + 1, b - 1), (a + 2, b - 1)], fill=PALE)
        pen.point((a - 1, b - 1), fill=SUN)


def oval(image, x, y, w, h):
    foliage = Image.new("RGBA", image.size)
    d = ImageDraw.Draw(foliage)
    for py in range(h):
        for px in range(w):
            u = 2 * (px + 0.5) / w - 1
            v = 2 * (py + 0.5) / h - 1
            r = u * u + v * v
            if r > 1 + 0.036 * sin(py * 1.6 + px // 4):
                continue
            surface = (
                u * 0.38
                + v * 0.68
                + 0.07 * sin(px * 0.5 + py * 0.32)
                + 0.055 * sin(py * 1.3)
            )
            color = (
                SUN
                if surface < -0.63
                else PALE
                if surface < -0.23
                else GREEN
                if surface < 0.32
                else DEEP
            )
            d.point((x + px, y + py), fill=color)
    leaf_sprays(d, x, y, w, h)
    alpha = foliage.getchannel("A")
    ink = Image.new("RGBA", image.size, RIM)
    ink.putalpha(alpha)
    foliage.putalpha(alpha.filter(ImageFilter.MinFilter(3)))
    ink.alpha_composite(foliage)
    image.alpha_composite(ink)


def render(name, shapes):
    art = Image.new("RGBA", (108, 64))
    shade = Image.new("RGBA", art.size)
    for size, draw_shape in enumerate(shapes):
        im = Image.new("RGBA", CELL)
        d = ImageDraw.Draw(im)
        d.polygon(
            [(19, 57), (21, 54), (21, 42), (25, 41), (25, 54), (27, 58)], fill="#645945"
        )
        d.line((22, 47, 22, 55, 21, 56), fill="#a68c63")
        width, total_height = draw_shape(im)
        art.paste(im, (size * 54, 0))
        sd = ImageDraw.Draw(shade)
        root_x = size * 54 + ROOT[0]
        left = root_x - width // 4
        right = min((size + 1) * 54 - 1, root_x + width // 2 + total_height // 6)
        sd.ellipse((left, 52, right, 62), fill=(67, 61, 73, 54))
    art.save(OUT / (name + ".png"))
    shade.save(OUT / (name + "_shade.png"))


def clipped_oval(w, h):
    def draw(image):
        oval(image, 23 - w // 2, 54 - h, w, h)
        return w, h

    return draw


def globes():
    render("globe", (clipped_oval(19, 18), clipped_oval(32, 30)))


def flattened():
    render("flattened", (clipped_oval(24, 12), clipped_oval(42, 20)))


def cubes():
    def cube(w, h):
        def draw(im):
            d = ImageDraw.Draw(im)
            x, y = 23 - w // 2, 54 - h
            d.rounded_rectangle((x, y, x + w - 1, y + h - 1), 3, fill=DEEP, outline=RIM)
            d.rounded_rectangle((x + 1, y + 1, x + w - 2, y + h - 5), 2, fill=GREEN)
            lip = h // 2
            d.polygon(
                [
                    (x + 1, y + 3),
                    (x + 3, y + 1),
                    (x + w - 4, y + 1),
                    (x + w - 2, y + 3),
                    (x + w - 2, y + lip),
                    (x + w - 6, y + lip + 1),
                    (x + w - 10, y + lip - 1),
                    (x + 5, y + lip + 2),
                    (x + 1, y + lip),
                ],
                fill=PALE,
            )
            d.line((x + 4, y + 2, x + w // 2, y + 2), fill=SUN)
            leaf_sprays(d, x + 1, y + 2, w - 3, h - 4)
            return w, h

        return draw

    render("cube", (cube(18, 17), cube(30, 26)))


def double_globes():
    def shape(w, h, top):
        def draw(im):
            d = ImageDraw.Draw(im)
            y = 54 - h - top - 4
            d.rectangle((22, y + top - 1, 24, 54), fill="#705f48")
            d.line((22, y + top - 1, 22, 53), fill="#a38a64")
            oval(im, 23 - top // 2 - 1, y, top, top)
            oval(im, 24 - w // 2, 54 - h, w, h)
            return w, h + top + 4

        return draw

    render("double", (shape(18, 16, 13), shape(29, 24, 21)))


if __name__ == "__main__":
    globes()
    flattened()
    cubes()
    double_globes()
