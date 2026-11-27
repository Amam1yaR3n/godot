"""Hand-placed branch paths and foliage masses for three ages/crowns of the avenue tree."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from draw_sapling import crown

OUT = Path(__file__).parent


def tree(name, width, height, trunk, limbs, clusters):
    art = Image.new("RGBA", (width, height))
    d = ImageDraw.Draw(art)
    d.polygon(trunk, fill="#967c5e", outline="#554e40")
    d.line([trunk[0], trunk[1], trunk[2]], fill="#baa17b")
    for path, weight in limbs:
        d.line(path, fill="#564f40", width=weight)
        d.line(
            [(x - 1, y - 1) for x, y in path], fill="#ad926e", width=max(1, weight - 3)
        )
    leaves = Image.new("RGBA", art.size)
    lp = ImageDraw.Draw(leaves)
    for x, y, w, h in clusters:
        crown(lp, x, y, w, h)
        # Stepped leaf sprays interrupt the broad lit face of each mass.
        for u, v in ((0.23, 0.54), (0.42, 0.33), (0.61, 0.63)):
            a, b = x + round(u * w), y + round(v * h)
            lp.line(
                [(a, b + 1), (a + 1, b + 1), (a + 2, b), (a + 4, b)], fill="#a9b27a"
            )
    # Keep the darkest ink for silhouettes and holes; soften overlapping leaf planes.
    inside = leaves.getchannel("A").filter(ImageFilter.MinFilter(3))
    for y in range(height):
        for x in range(width):
            if inside.getpixel((x, y)) and leaves.getpixel((x, y))[:3] == (66, 78, 62):
                leaves.putpixel((x, y), (88, 106, 77, 255))
    art.alpha_composite(leaves)
    art.save(OUT / (name + ".png"))
    shade = Image.new("RGBA", (width + 24, 40))
    sd = ImageDraw.Draw(shade)
    sd.line((4, 4, 19, 9), fill=(67, 61, 73, 58), width=3)
    for x, y, w, h in clusters:
        u = 12 + round(x * 0.65) + (height - y) // 6
        v = 6 + round(y * 0.21)
        sd.ellipse(
            (u, v, u + round(w * 0.68), v + round(h * 0.26)), fill=(67, 61, 73, 58)
        )
    shade.save(OUT / (name + "_shadow.png"))


def offset():
    tree(
        "offset",
        70,
        88,
        [
            (16, 83),
            (21, 78),
            (22, 57),
            (20, 48),
            (23, 43),
            (27, 50),
            (26, 77),
            (30, 84),
            (23, 85),
        ],
        [
            ([(23, 64), (29, 56), (42, 54), (49, 46), (52, 36)], 7),
            ([(23, 59), (16, 53), (11, 44)], 4),
        ],
        [
            (31, 7, 27, 26),
            (42, 17, 24, 31),
            (25, 19, 25, 26),
            (28, 30, 29, 21),
            (14, 29, 23, 21),
            (19, 22, 24, 22),
            (38, 13, 24, 21),
            (36, 2, 21, 20),
            (4, 42, 17, 15),
        ],
    )


def open_crown():
    tree(
        "open",
        68,
        88,
        [
            (25, 84),
            (29, 77),
            (29, 59),
            (27, 48),
            (30, 42),
            (34, 52),
            (34, 78),
            (39, 84),
            (32, 85),
        ],
        [
            ([(31, 62), (26, 54), (15, 49), (12, 40)], 6),
            ([(30, 59), (33, 45), (29, 33), (32, 22)], 5),
            ([(32, 63), (40, 55), (49, 51), (53, 42)], 5),
        ],
        [(23, 1, 31, 25), (4, 27, 24, 24), (43, 32, 21, 20), (24, 46, 14, 13)],
    )


def mid_age():
    tree(
        "mid_age",
        44,
        66,
        [
            (17, 61),
            (20, 57),
            (20, 40),
            (19, 35),
            (22, 32),
            (24, 38),
            (24, 57),
            (27, 62),
            (21, 63),
        ],
        [([(22, 46), (16, 38), (11, 31)], 4), ([(22, 45), (28, 36), (30, 26)], 4)],
        [(12, 2, 22, 21), (6, 13, 22, 20), (19, 15, 21, 21), (6, 26, 27, 16)],
    )


if __name__ == "__main__":
    offset()
    open_crown()
    mid_age()
