"""Native sprite layers for the narrow young street tree and its planting detail."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def crown(d, x, y, w, h):
    rim = "#424e3e"
    points = [
        (0, 4),
        (2, 2),
        (4, 2),
        (5, 0),
        (9, 0),
        (11, 1),
        (12, 3),
        (14, 4),
        (14, 7),
        (12, 8),
        (11, 10),
        (7, 11),
        (5, 10),
        (3, 10),
        (1, 8),
        (0, 7),
    ]

    def polygon(points, fill):
        d.polygon([(x + round(a * w / 14), y + round(b * h / 11)) for a, b in points], fill=fill)

    polygon(points, rim)
    polygon(
        [
            (1, 4),
            (3, 3),
            (5, 2),
            (6, 1),
            (9, 1),
            (11, 2),
            (12, 4),
            (13, 5),
            (12, 7),
            (10, 9),
            (7, 10),
            (5, 9),
            (3, 9),
            (1, 7),
        ],
        "#71805a",
    )
    polygon(
        [(1, 5), (3, 3), (5, 3), (6, 1), (9, 1), (10, 2), (9, 4), (6, 5), (5, 7), (2, 7)], "#97a16c"
    )
    d.line((x + w // 3, y + 2, x + w // 2, y + 1), fill="#b8b781")


def sapling():
    im = Image.new("RGBA", (40, 66))
    d = ImageDraw.Draw(im)
    for path, w in [
        ([(18, 61), (20, 53), (19, 30), (24, 16)], 4),
        ([(20, 43), (14, 38), (10, 32)], 3),
        ([(20, 37), (25, 33), (29, 25)], 3),
        ([(20, 28), (16, 23), (15, 19)], 2),
    ]:
        d.line(path, fill="#594b3f", width=w)
        d.line([(x - 1, y) for x, y in path], fill="#a48663", width=max(1, w - 2))
    for values in [
        (8, 15, 15, 14),
        (19, 19, 14, 14),
        (3, 26, 13, 11),
        (9, 6, 18, 17),
        (14, 0, 16, 15),
        (8, 33, 12, 9),
        (19, 29, 14, 12),
    ]:
        crown(d, *values)
    im.save(HERE / "sapling.png")
    im = Image.new("RGBA", (30, 25))
    d = ImageDraw.Draw(im)
    for x, dy in [(24, 0), (3, 3)]:
        d.rectangle((x, 4 + dy, x + 3, 21 + dy), fill="#625140")
        d.line((x + 1, 5 + dy, x + 1, 20 + dy), fill="#b38c65")
        d.line((x + 1, 4 + dy, x + 2, 4 + dy), fill="#d8b48a")
    d.line([(5, 10), (14, 6), (25, 9)], fill="#695e4c", width=3)
    d.line([(5, 9), (14, 5), (25, 8)], fill="#d7c7a5", width=2)
    d.rectangle((13, 5, 16, 7), fill="#aa9c80")
    im.save(HERE / "support.png")
    im = Image.new("RGBA", (35, 21))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 34, 20), 2, fill="#776e5b")
    d.rectangle((1, 1, 33, 19), fill="#b4a58b")
    d.rectangle((2, 2, 32, 18), fill="#926f57")
    for i in range(22):
        x = 3 + (i * 13) % 28
        y = 3 + (i * 7 + i // 3) % 14
        d.line((x, y, x + 2, y - (i % 2)), fill=("#715c4c", "#ae8664", "#b28e6d")[i % 3])
    im.save(HERE / "mulch_well.png")


def narrow_tree():
    im = Image.new("RGBA", (49, 88))
    d = ImageDraw.Draw(im)
    d.polygon(
        [
            (17, 84),
            (21, 78),
            (21, 60),
            (14, 54),
            (9, 47),
            (13, 44),
            (18, 51),
            (24, 55),
            (33, 42),
            (37, 43),
            (32, 53),
            (26, 62),
            (27, 78),
            (31, 84),
            (25, 85),
            (22, 83),
        ],
        fill="#5a5345",
    )
    d.polygon(
        [
            (20, 82),
            (23, 77),
            (23, 60),
            (17, 54),
            (12, 48),
            (20, 54),
            (24, 57),
            (32, 48),
            (25, 62),
            (25, 78),
            (28, 82),
        ],
        fill="#aa8e68",
    )
    rim = [
        (5, 26),
        (8, 23),
        (9, 18),
        (12, 16),
        (11, 13),
        (16, 9),
        (18, 6),
        (23, 4),
        (25, 1),
        (30, 2),
        (33, 5),
        (33, 9),
        (37, 13),
        (37, 17),
        (41, 21),
        (40, 25),
        (44, 30),
        (43, 35),
        (46, 39),
        (43, 43),
        (42, 48),
        (38, 49),
        (36, 53),
        (31, 54),
        (27, 57),
        (22, 55),
        (18, 57),
        (14, 54),
        (9, 54),
        (7, 50),
        (3, 48),
        (4, 43),
        (1, 40),
        (2, 35),
        (4, 32),
    ]
    d.polygon(rim, fill="#53664e", outline="#405442")
    masses = [
        (6, 23, 22, 17),
        (13, 10, 21, 17),
        (20, 4, 12, 11),
        (20, 22, 20, 15),
        (5, 36, 22, 16),
        (21, 37, 18, 14),
    ]
    for x, y, w, h in masses:
        patch = [
            (0, 7),
            (2, 4),
            (5, 3),
            (8, 0),
            (12, 1),
            (14, 4),
            (13, 7),
            (10, 8),
            (8, 10),
            (5, 9),
            (3, 11),
            (1, 9),
        ]
        d.polygon(
            [(x + round(a * w / 14), y + round(b * h / 11)) for a, b in patch], fill="#899865"
        )
        d.line(
            [(x + 2, y + h // 2), (x + 5, y + h // 3), (x + w // 2, y + 2)], fill="#acb47d", width=2
        )
    im.save(HERE / "narrow.png")
    shade = Image.new("RGBA", (48, 24))
    ImageDraw.Draw(shade).polygon(
        [(2, 5), (13, 2), (26, 3), (40, 8), (44, 14), (39, 19), (26, 21), (14, 18), (7, 13)],
        fill=(67, 61, 73, 58),
    )
    shade.save(HERE / "narrow_shadow.png")


if __name__ == "__main__":
    sapling()
    narrow_tree()
