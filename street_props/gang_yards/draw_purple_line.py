"""Native south-facing props for the three Purple Line courts. References live in art/."""

from pathlib import Path

from draw_props import canvas, gull
from PIL import Image

HERE = Path(__file__).resolve().parent
SHELL = "#39363e"
RIM = "#615862"
PURPLE = "#835d84"
LILAC = "#bc93aa"
PAPER = "#e1cfab"
AMBER = "#ad7645"


def medicine_case(pairs):
    # All three states have the same footprint and front handle.
    closed = pairs == 0
    im, d = canvas(36, 27)
    if not closed:
        d.rounded_rectangle((1, 0, 34, 12), radius=3, fill=RIM, outline=SHELL)
        d.rounded_rectangle((3, 2, 32, 10), radius=2, fill=PAPER, outline="#978475")
        d.line((4, 8, 9, 3), fill=PURPLE, width=2)
        d.line([(14, 4), (18, 7), (22, 3)], fill="#866a76", width=2)
        for x in (5, 27):
            d.rectangle((x, 10, x + 3, 12), fill="#93785b", outline="#635346")
    body = [(2, 12), (33, 12), (35, 16), (35, 23), (33, 25), (2, 25), (0, 23), (0, 16)]
    d.polygon(body, fill="#514b52", outline=SHELL)
    d.rounded_rectangle(
        (2, 12, 33, 21), radius=2, fill="#766977" if closed else PAPER, outline=RIM
    )
    if closed:
        d.line((4, 14, 30, 14), fill="#948394")
        d.polygon([(6, 20), (9, 20), (17, 13), (14, 13)], fill=PURPLE)
        d.line((8, 19, 14, 14), fill=LILAC)
    else:
        for i in range(4):
            x = 3 + i * 8
            d.rounded_rectangle((x, 13, x + 6, 20), radius=1, fill="#9c897a")
            for u in (x, x + 4):
                if i < pairs:
                    d.line((u + 1, 13, u + 1, 15), fill="#986d49")
                    d.rectangle((u, 16, u + 2, 20), fill="#77503b")
                    d.line((u + 1, 17, u + 1, 19), fill=AMBER)
                    d.point((u + 1, 17), fill="#efc783")
                else:
                    d.line((u + 1, 15, u + 1, 19), fill="#6d6261", width=2)
            if i < pairs:
                d.line((x, 15, x + 6, 15), fill=PURPLE, width=2)
                d.line((x + 1, 15, x + 4, 15), fill=LILAC)
    d.line((2, 22, 33, 22), fill="#766972")
    for x in (5, 27):
        d.rectangle((x, 22, x + 2, 24), fill="#a58158")
        d.point((x, 22), fill="#e2bd78")
    d.line([(13, 23), (13, 26), (22, 26), (22, 23)], fill=SHELL, width=2)
    return im if not closed else im.crop((0, 12, 36, 27))


def clip(crushed):
    im, d = canvas(16, 12)
    if crushed:
        d.polygon(
            [
                (1, 7),
                (4, 4),
                (8, 5),
                (11, 3),
                (14, 5),
                (12, 8),
                (9, 7),
                (5, 10),
                (1, 9),
            ],
            fill="#977b91",
            outline="#5c5365",
        )
        d.line([(3, 7), (5, 6), (8, 7), (11, 5), (13, 5)], fill="#c7acb6")
        d.line((5, 8, 7, 7), fill="#6e536f")
    else:
        # Dropped obliquely onto the paving. The purple bridge spans both necks.
        for x in (2, 7):
            d.line((x + 4, 1, x + 3, 4), fill="#855b42", width=2)
            d.polygon(
                [(x + 2, 3), (x + 5, 4), (x + 4, 7), (x + 2, 9), (x, 8), (x, 6)],
                fill=AMBER,
                outline="#735642",
            )
            d.point((x + 1, 6), fill="#e5bd82")
        d.line((5, 3, 12, 5), fill="#604963", width=3)
        d.line((5, 3, 11, 5), fill=LILAC)
    return im


def seal():
    im, d = canvas(24, 17)
    for paper in [
        [(1, 4), (12, 6), (11, 8), (12, 9), (9, 11), (0, 9)],
        [(15, 8), (22, 9), (22, 14), (13, 12), (14, 10)],
    ]:
        d.polygon(paper, fill="#e6c992", outline="#947458")
    d.arc((8, 5, 15, 12), 86, 250, fill="#ac5b51", width=2)
    d.arc((10, 7, 17, 14), 274, 75, fill="#ac5b51", width=2)
    d.line((2, 6, 6, 7), fill="#b98a66")
    d.line((18, 11, 21, 12), fill="#ad6d55")
    return im


def cabinet():
    im, d = canvas(112, 70)
    iron, green, sage = "#48554d", "#808a74", "#a7ae8f"
    for x in (8, 84):
        d.rectangle((x, 55, x + 5, 66), fill="#777666", outline=iron)
    # The removed co-op board lies underneath the right foot, lettered side up.
    sign = [(65, 59), (89, 59), (107, 65), (104, 69), (76, 69), (62, 64)]
    d.polygon(sign, fill="#8da080", outline="#675f4d")
    d.line([(66, 63), (76, 67), (103, 67)], fill="#cfca9d")
    d.line([(69, 64), (72, 62), (76, 62)], fill="#455e4a", width=2)
    d.ellipse((89, 61, 93, 64), fill="#566f54")
    d.line((90, 62, 91, 63), fill="#a4b48d")
    d.line((95, 63, 99, 63), fill="#556c50")
    d.line((96, 65, 102, 65), fill="#718464")
    d.rectangle((6, 9, 88, 60), fill=green, outline=iron)
    d.rectangle((9, 12, 46, 57), fill="#795b70", outline="#514954")
    d.line((11, 14, 43, 14), fill="#9a7989")
    gull(d, 16, 26, "#b691a7", 2)
    for x in (12, 42):
        for y in (16, 54):
            d.point((x, y), fill="#c9b89a")
    # Open shelves are deep enough to take the closed state of the same case.
    d.rectangle((47, 12, 85, 57), fill="#5f6058", outline=iron)
    closed = medicine_case(0)
    for floor in (28, 42, 56):
        im.alpha_composite(closed, (49, floor - 14))
        d.rectangle((47, floor, 85, floor + 1), fill="#9b9380")
        d.line((48, floor, 84, floor), fill="#c7b99e")
    d.polygon([(87, 13), (108, 23), (108, 65), (87, 57)], fill=green, outline=iron)
    d.line([(90, 16), (105, 24), (105, 61), (90, 55)], fill=sage)
    for y in (25, 29, 33):
        d.line((93, y, 102, y + 3), fill="#606e61")
    d.line([(104, 43), (101, 42), (101, 46), (104, 47)], fill="#4f584f")
    d.polygon(
        [(5, 1), (84, 1), (90, 8), (89, 12), (2, 12), (2, 8)], fill=green, outline=iron
    )
    d.line((6, 2, 82, 2), fill=sage)
    d.line((4, 9, 87, 9), fill="#b4b399")
    for x, y in ((13, 9), (79, 3), (9, 50), (38, 55), (98, 56)):
        d.line((x, y, x + 3, y - 1), fill="#a78a74")
    d.polygon(
        [(42, 31), (47, 29), (49, 31), (44, 35), (41, 35)],
        fill="#b29b7d",
        outline="#655e52",
    )
    d.point((46, 31), fill=iron)
    d.rectangle((82, 59, 87, 64), fill="#726f60", outline=iron)
    return im


def buckled_trellis():
    im, d = canvas(65, 32)
    for x, y, end in [(10, 7, 4), (34, 14, 28), (57, 22, 51)]:
        d.line((x, y, x + 6, 27), fill="#705947", width=3)
        d.line((x, y, end, 29), fill="#725747", width=3)
        d.line((x, y, end, 28), fill="#c2a47a")
    for a, b in [((3, 7), (32, 14)), ((33, 16), (61, 23))]:
        d.line([a, b], fill="#735b48", width=4)
        d.line([a, b], fill="#cba57a", width=2)
    d.line([(6, 22), (11, 15), (16, 10), (24, 12), (31, 14)], fill="#586e50", width=2)
    for x, y in [(8, 19), (11, 14), (16, 10), (20, 11), (24, 13)]:
        d.polygon(
            [
                (x - 3, y),
                (x - 1, y - 3),
                (x + 3, y - 2),
                (x + 2, y + 1),
                (x - 2, y + 2),
            ],
            fill="#83976e",
            outline="#56694f",
        )
    return im


def repaired_foot():
    im, d = canvas(8, 8)
    d.polygon(
        [(1, 2), (6, 1), (7, 4), (6, 6), (1, 6)], fill="#ab9980", outline="#695f56"
    )
    d.line((2, 2, 5, 2), fill="#c5b79a")
    d.point((3, 4), fill="#716b61")
    return im


def back_patch():
    badge, d = canvas(13, 8)
    gull(d, 0, 0, "#deccb2")
    return badge


def pack(pieces):
    atlas = Image.new("RGBA", (240, 106))
    for im, xy in pieces:
        atlas.alpha_composite(im, xy)
    atlas.save(HERE / "purple_line.png")
    back_patch().save(HERE.parents[1] / "characters/gang/memorial_patch.png")


def cash_and_ledger():
    im, d = canvas(23, 14)
    d.ellipse((0, 1, 22, 13), fill="#968879", outline="#574f49")
    d.ellipse((1, 1, 21, 11), fill="#766f66", outline="#b0a18d")
    d.polygon(
        [(4, 5), (16, 2), (20, 4), (19, 9), (8, 12), (3, 10)],
        fill="#ad8b69",
        outline="#685b50",
    )
    d.polygon([(5, 5), (16, 3), (19, 5), (18, 9), (8, 11), (5, 10)], fill=PAPER)
    d.line((16, 3, 16, 5, 19, 5), fill="#a59173")
    for x, y in ((5, 3), (6, 6)):
        d.polygon(
            [
                (x, y),
                (x + 8, y - 2),
                (x + 10, y),
                (x + 9, y + 2),
                (x + 1, y + 4),
                (x - 1, y + 2),
            ],
            fill="#8b966d",
            outline="#536449",
        )
        d.line((x + 1, y, x + 6, y - 1), fill="#c4c398")
        d.line((x + 4, y - 1, x + 5, y + 2), fill="#976648")
        d.point((x, y + 2), fill="#bcc095")
    return im


def common_pieces():
    return [
        (cabinet(), (0, 0)),
        (medicine_case(4), (114, 0)),
        (medicine_case(2), (151, 0)),
        (clip(False), (114, 30)),
        (clip(True), (131, 30)),
        (seal(), (148, 30)),
        (cash_and_ledger(), (173, 30)),
        (buckled_trellis(), (0, 73)),
        (repaired_foot(), (227, 50)),
    ]


def flower_bundle():
    im, d = canvas(23, 16)
    for end in ((21, 13), (19, 15), (22, 14)):
        d.line([(6, 4), (13, 9), end], fill="#56644a", width=2)
    d.polygon(
        [(1, 6), (6, 1), (12, 3), (16, 11), (12, 13), (5, 11)],
        fill="#ba9572",
        outline="#796552",
    )
    d.polygon([(2, 6), (7, 3), (11, 4), (13, 9), (6, 8)], fill="#886c53")
    for x, y, c, l in [
        (4, 5, "#c5826c", "#e2a382"),
        (8, 3, "#e2cead", "#f2e1bd"),
        (9, 7, "#ba786c", "#d79880"),
    ]:
        d.polygon(
            [
                (x - 2, y - 1),
                (x - 1, y - 3),
                (x + 1, y - 3),
                (x + 2, y - 1),
                (x + 3, y),
                (x + 1, y + 2),
                (x - 1, y + 2),
                (x - 3, y),
            ],
            fill=c,
            outline="#916d5b",
        )
        d.point((x - 1, y - 1), fill=l)
        d.point((x, y), fill="#d7af77")
    d.line([(3, 8), (8, 10), (11, 10)], fill="#dbb78c")
    d.polygon(
        [
            (12, 10),
            (10, 9),
            (11, 7),
            (14, 9),
            (16, 8),
            (18, 9),
            (16, 11),
            (15, 12),
            (13, 15),
            (12, 14),
        ],
        fill="#a47889",
        outline="#715364",
    )
    return im


def torn_tape():
    im, d = canvas(34, 28)
    edge, band, bright = "#755e46", "#d0a454", "#e3bd70"
    # The first loop grips the end of a seat plank. The free end folds onto the dirt.
    d.polygon([(1, 1), (6, 0), (7, 2), (5, 5), (2, 5), (0, 3)], fill=band, outline=edge)
    d.polygon(
        [
            (3, 4),
            (5, 3),
            (8, 9),
            (8, 13),
            (12, 18),
            (14, 20),
            (12, 23),
            (8, 21),
            (5, 16),
            (5, 11),
        ],
        fill=band,
        outline=edge,
    )
    d.polygon(
        [
            (10, 21),
            (13, 19),
            (17, 20),
            (20, 22),
            (24, 21),
            (32, 21),
            (30, 23),
            (32, 24),
            (27, 26),
            (21, 26),
            (17, 24),
            (12, 25),
        ],
        fill=band,
        outline=edge,
    )
    for points in [
        [(4, 6), (6, 6), (7, 9), (5, 8)],
        [(6, 12), (8, 13), (9, 16), (6, 15)],
        [(11, 20), (13, 19), (15, 20), (12, 22)],
        [(18, 21), (20, 22), (18, 24), (16, 24)],
        [(26, 22), (29, 22), (26, 25), (23, 25)],
    ]:
        d.polygon(points, fill="#725a49")
    d.line((2, 2, 4, 1), fill=bright)
    d.line((13, 23, 16, 22), fill=bright)
    return im


def group_portrait():
    im, d = canvas(24, 19)
    d.polygon([(1, 1), (22, 0), (23, 16), (1, 18)], fill="#795f52", outline="#554a46")
    d.polygon([(3, 3), (20, 2), (21, 14), (3, 16)], fill="#ddd0ad", outline="#a6947b")
    d.rectangle((4, 4, 19, 13), fill="#b6a487")
    d.line((4, 8, 19, 7), fill="#a18e77")
    for x, y, coat in [(7, 7, "#857265"), (12, 5, "#695968"), (17, 7, "#856d66")]:
        d.rectangle((x - 1, y, x + 1, y + 2), fill="#6e6054")
        d.polygon([(x - 2, y + 3), (x + 2, y + 3), (x + 3, 13), (x - 3, 13)], fill=coat)
    d.line([(10, 9), (12, 11), (14, 9)], fill="#d6c3a1")
    d.line((2, 17, 20, 16), fill="#9c8066")
    d.point((3, 2), fill="#c8b497")
    return im


def fallen_watering_can():
    im, d = canvas(30, 20)
    edge, green, light = "#535c51", "#829079", "#adb59a"
    # Bent wire hoop behind the body, with the open gap showing the ground.
    d.line(
        [(3, 12), (2, 8), (4, 4), (8, 1), (14, 1), (17, 3), (18, 6)], fill=edge, width=3
    )
    d.line([(3, 9), (4, 5), (8, 2), (14, 2), (16, 4)], fill=light)
    d.polygon(
        [
            (4, 10),
            (8, 6),
            (13, 4),
            (17, 5),
            (21, 10),
            (20, 14),
            (16, 17),
            (10, 18),
            (5, 16),
        ],
        fill=green,
        outline=edge,
    )
    d.line([(6, 10), (10, 7), (15, 6)], fill=light)
    d.ellipse((3, 10, 12, 18), fill="#635e52", outline="#ac9e88")
    d.line([(4, 12), (6, 11), (9, 11)], fill="#746d5f")
    d.arc((8, 4, 21, 17), 285, 72, fill="#687566", width=2)
    d.polygon(
        [(15, 14), (18, 13), (23, 12), (26, 10), (27, 13), (19, 17), (16, 17)],
        fill=green,
        outline=edge,
    )
    d.ellipse((24, 8, 29, 14), fill="#a6a58f", outline=edge)
    for xy in ((26, 10), (27, 12), (10, 8), (16, 6)):
        d.point(xy, fill="#79776a")
    return im


if __name__ == "__main__":
    pack(
        common_pieces()
        + [
            (torn_tape(), (114, 50)),
            (flower_bundle(), (149, 50)),
            (group_portrait(), (173, 80)),
            (fallen_watering_can(), (196, 50)),
        ]
    )
