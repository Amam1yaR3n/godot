from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def tuft(d, x, y, mirror=1):
    # Thick rounded leaf blades on a single low fan, seen over its lower twigs.
    for dx, dy in [(-7, -3), (-5, -6), (-1, -8), (4, -7), (7, -4), (3, -2)]:
        dx *= mirror
        tx, ty = x + dx, y + dy
        mx, my = (x + tx) // 2, (y + ty) // 2
        d.polygon(
            [
                (x - 2, y),
                (mx - 3, my),
                (tx - 2, ty),
                (tx, ty - 2),
                (tx + 2, ty - 1),
                (mx + 3, my),
                (x + 2, y + 1),
            ],
            fill="#5c6956",
        )
        d.polygon(
            [(x, y - 1), (mx - 2, my), (tx - 1, ty), (tx + 1, ty - 1), (mx + 2, my), (x + 1, y)],
            fill="#94a084",
        )
        if dy < -4:
            d.line((tx - 1, ty, tx + 1, ty - 1), fill="#bac0a0")


def bush(width, height, fans, root):
    im = Image.new("RGBA", (width, height))
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(fans):
        bend = (x + (root[0] - x) // 3, y + 3)
        d.line([root, bend, (x, y - 3)], fill="#6c5745", width=3)
        d.line([root, bend, (x, y - 3)], fill="#a28366")
    for i, (x, y) in enumerate(fans):
        tuft(d, x, y, -1 if i % 2 else 1)
    return im


def windswept():
    im = Image.new("RGBA", (56, 37))
    d = ImageDraw.Draw(im)
    for path, w in [
        ([(46, 32), (42, 26), (37, 23), (32, 18), (24, 17), (18, 11)], 5),
        ([(37, 23), (30, 21), (19, 23), (10, 17)], 3),
        ([(33, 18), (30, 13), (31, 8)], 3),
        ([(41, 26), (46, 20), (51, 18), (53, 15)], 2),
    ]:
        d.line(path, fill="#655445", width=w)
        d.line([(x, y - 1) for x, y in path], fill="#aa896d", width=max(1, w - 2))
    d.line([(37, 33), (43, 30), (49, 33)], fill="#7a624d", width=2)
    shape = [
        (0, 7),
        (3, 4),
        (6, 4),
        (8, 2),
        (12, 2),
        (14, 0),
        (18, 1),
        (20, 0),
        (23, 3),
        (25, 4),
        (25, 7),
        (23, 9),
        (19, 9),
        (16, 11),
        (12, 10),
        (9, 11),
        (6, 9),
        (2, 9),
    ]
    for x, y in [(14, 5), (1, 13), (1, 1)]:
        d.polygon([(x + a, y + b) for a, b in shape], fill="#505c45")
        d.polygon(
            [
                (x + 2, y + 7),
                (x + 7, y + 4),
                (x + 11, y + 3),
                (x + 15, y + 1),
                (x + 20, y + 2),
                (x + 23, y + 4),
                (x + 24, y + 6),
                (x + 20, y + 7),
                (x + 17, y + 6),
                (x + 13, y + 9),
                (x + 9, y + 7),
                (x + 5, y + 8),
            ],
            fill="#879260",
        )
        d.line(
            [(x + 5, y + 6), (x + 9, y + 4), (x + 12, y + 4), (x + 15, y + 2), (x + 18, y + 2)],
            fill="#b2b478",
            width=2,
        )
    d.line((50, 19, 53, 18), fill="#8b9767", width=2)
    im.save(HERE / "windswept.png")


if __name__ == "__main__":
    bush(54, 25, [(11, 14), (29, 10), (43, 17), (21, 20)], (27, 21)).save(HERE / "wide.png")
    bush(32, 24, [(11, 15), (21, 11), (16, 19)], (18, 21)).save(HERE / "narrow.png")
    windswept()
