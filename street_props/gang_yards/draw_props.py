"""Draw the authored south-facing courtyard layers at one island pixel per pixel.

The matching concept images and game-camera captures are in art/. Coordinates
are native pixels. Layer origins, planter clearances and footprints live in the
three site scenes; the strip packs related layers without separate GPU textures.
"""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
STEEL = "#465253"
GULL = (
    "##.........##",
    ".###.....###.",
    "..###.#.###..",
    ".#####.####..",
    "...#######...",
    "....#####....",
    ".....###.....",
    ".....#.#.....",
)


def gull(d, x, y, ink, size=1):
    for j, row in enumerate(GULL):
        for i, cell in enumerate(row):
            if cell == "#":
                d.rectangle(
                    (x + i * size, y + j * size, x + (i + 1) * size - 1, y + (j + 1) * size - 1), fill=ink
                )


def canvas(w, h):
    image = Image.new("RGBA", (w, h))
    return image, ImageDraw.Draw(image)


def canopy():
    # A reused sheet hung across the rear pair of poles gives the painted
    # emblem a real vertical surface. Actors can pass between all four feet.
    rear, d = canvas(85, 75)
    for x, y in ((5, 1), (78, 4)):
        d.rectangle((x, y, x + 3, 56), fill="#414c4a")
        d.line((x + 1, y + 2, x + 1, 54), fill="#a29d8c")
        d.rectangle((x - 1, 55, x + 4, 57), fill=STEEL)
    # A salvaged windbreak is tied at the corners; the middle hangs lower.
    d.polygon(
        [
            (6, 19),
            (25, 22),
            (49, 23),
            (76, 22),
            (74, 46),
            (62, 49),
            (45, 53),
            (35, 52),
            (21, 50),
            (8, 46),
        ],
        fill="#68716b",
        outline="#485555",
    )
    d.polygon([(7, 22), (22, 26), (44, 28), (69, 25), (56, 29), (33, 30), (17, 28)], fill="#798078")
    d.polygon([(9, 25), (16, 31), (25, 34), (15, 32), (10, 30)], fill="#596660")
    d.polygon([(75, 24), (69, 33), (60, 39), (64, 38), (72, 30)], fill="#53605e")
    d.line([(9, 44), (22, 48), (36, 50), (45, 51), (60, 48), (72, 45)], fill="#82867a")
    for x, y in ((8, 23), (73, 24)):
        d.rectangle((x, y, x + 1, y + 1), fill="#c8b68d")
        d.line((x - 2, y - 2, x, y), fill="#967e5f")
    front, d = canvas(85, 75)
    for x, top, base in ((2, 20, 68), (80, 29, 73)):
        d.rectangle((x, top, x + 3, base - 1), fill="#434a49")
        d.line((x + 1, top + 1, x + 1, base - 2), fill="#aea591")
        d.rectangle((x - 1, base - 1, x + 4, base + 1), fill="#49504c")
        d.line((x, base - 1, x + 2, base - 1), fill="#938b77")
    d.polygon(
        [
            (5, 0),
            (22, 2),
            (49, 5),
            (75, 7),
            (78, 9),
            (83, 28),
            (82, 32),
            (74, 31),
            (62, 28),
            (45, 26),
            (25, 26),
            (7, 23),
            (2, 24),
            (1, 21),
        ],
        fill="#59414c",
        outline="#413b40",
    )
    d.polygon([(6, 2), (28, 5), (48, 6), (44, 13), (42, 23), (27, 24), (6, 21), (3, 22)], fill="#ad9e86")
    d.polygon([(6, 3), (30, 6), (44, 7), (36, 9), (18, 8), (7, 6)], fill="#c5b79d")
    d.polygon([(4, 19), (12, 15), (25, 14), (39, 11), (35, 16), (15, 18), (6, 21)], fill="#a0927e")
    d.polygon([(48, 7), (75, 9), (80, 25), (67, 24), (50, 23), (43, 23)], fill="#8f5c70")
    d.polygon([(49, 7), (75, 10), (77, 14), (61, 12), (49, 10)], fill="#a5717d")
    d.polygon([(79, 21), (81, 28), (68, 26), (52, 24), (67, 24)], fill="#744d61")
    d.line([(48, 6), (45, 12), (42, 22), (42, 25)], fill="#69544e")
    for x, y in ((46, 9), (45, 11), (43, 18), (42, 21), (27, 23), (22, 23), (14, 22), (63, 26), (69, 27)):
        d.line((x, y, x + 1, y), fill="#d1bc93")
    d.polygon([(11, 9), (19, 10), (18, 15), (10, 14)], fill="#bcaa87", outline="#817461")
    d.line([(13, 10), (17, 11)], fill="#d8c59e")
    for x, y in ((3, 21), (80, 28)):
        d.ellipse((x - 1, y - 1, x + 2, y + 2), fill="#c3aa7b", outline="#625346")
    d.line([(82, 29), (84, 33), (83, 37), (81, 38), (80, 35), (81, 32)], fill="#846e56")
    # Two sewn panels take the pull from the left and right rings separately.
    d.line([(5, 19), (13, 16), (22, 15)], fill="#c1b39a")
    d.line([(43, 21), (48, 19), (56, 18), (70, 17)], fill="#9e6b7b")
    d.line([(49, 23), (61, 24), (72, 27), (79, 28)], fill="#775561")
    d.line([(62, 10), (67, 13), (72, 14)], fill="#b2858b")
    d.line([(10, 14), (14, 15), (17, 15)], fill="#947e68")
    # The strip beside the real garage is 73 ground pixels wide.
    return tuple(layer.resize((71, 75), Image.Resampling.NEAREST) for layer in (rear, front))


def bench():
    im, d = canvas(54, 34)
    d.polygon([(3, 25), (51, 24), (50, 29), (5, 30)], fill=STEEL, outline="#353d40")
    for x in (6, 27, 47):
        d.rectangle((x, 28, x + 3, 32), fill=STEEL)
        d.line((x + 1, 29, x + 1, 31), fill="#96a096")
    for x in (11, 36):
        d.rectangle((x + 2, 4, x + 6, 10), fill="#4d5551")
        d.rounded_rectangle((x, 0, x + 10, 7), radius=2, fill="#956653", outline="#503e3a")
        d.line((x + 2, 1, x + 7, 1), fill="#bd8a6a")
    d.polygon(
        [
            (6, 8),
            (16, 7),
            (21, 8),
            (26, 10),
            (31, 9),
            (37, 7),
            (47, 7),
            (50, 10),
            (51, 18),
            (48, 22),
            (7, 22),
            (3, 19),
            (3, 12),
        ],
        fill="#865845",
        outline="#503d39",
    )
    d.line([(6, 10), (14, 9), (20, 10), (25, 12), (32, 11), (37, 9), (46, 9)], fill="#b28162")
    for x in (9, 15, 20, 33, 39, 46):
        d.line((x, 12, x, 18), fill="#714d42")
    d.polygon([(39, 12), (44, 11), (46, 15), (41, 17)], fill="#c5976c", outline="#785743")
    for x, y in ((40, 12), (44, 13), (42, 16)):
        d.point((x, y), fill="#e2bf90")
    d.polygon(
        [
            (4, 18),
            (18, 18),
            (27, 20),
            (35, 18),
            (50, 18),
            (53, 23),
            (52, 27),
            (46, 28),
            (7, 28),
            (1, 26),
            (1, 23),
        ],
        fill="#795244",
        outline="#4e3e3b",
    )
    d.polygon(
        [(5, 19), (18, 19), (27, 21), (36, 19), (49, 19), (51, 22), (46, 24), (7, 24), (3, 23)],
        fill="#ac795a",
    )
    for x in (9, 17, 26, 35, 44):
        d.line((x, 20, x - 1, 23), fill="#94664e")
    d.line([(3, 25), (13, 26), (41, 26), (50, 25)], fill="#956950")
    return im


def spool(set_table):
    im, d = canvas(36, 30)
    edge, wood, light = "#5a443b", "#b48f68", "#d5b78b"
    d.ellipse((3, 17, 33, 28), fill="#82654e", outline=edge)
    d.ellipse((3, 16, 33, 25), fill=wood, outline=edge)
    d.rounded_rectangle((9, 9, 27, 23), radius=3, fill="#967653", outline=edge)
    for x in (12, 17, 23):
        d.line((x, 13, x, 21), fill="#775d48")
        d.line((x + 1, 14, x + 1, 20), fill="#ba986b")
    d.ellipse((0, 3, 35, 17), fill="#906f57", outline=edge)
    d.arc((0, 3, 35, 17), 0, 83, fill="#765269", width=2)
    d.ellipse((0, 0, 35, 14), fill=light, outline=edge)
    for x, y, x2 in ((7, 3, 15), (3, 7, 22), (13, 11, 30)):
        d.line((x, y, x2, y), fill="#b99a72")
    d.arc((1, 1, 34, 13), 301, 385, fill="#94677b", width=2)
    d.ellipse((15, 6, 19, 8), fill="#6b5545")
    for xy in ((7, 6), (26, 8), (13, 3)):
        d.point(xy, fill="#795f4d")
    if set_table:
        for x, y in ((7, 6), (12, 8), (19, 9)):
            d.rectangle((x, y, x + 4, y + 2), fill="#977e60")
            d.rectangle((x, y, x + 3, y + 1), fill="#f2dfb4")
            d.point((x + 1, y), fill="#765a50")
        for x, y in ((9, 0), (24, 3)):
            d.rectangle((x + 3, y + 1, x + 5, y + 3), outline="#495a56")
            d.rounded_rectangle((x, y, x + 3, y + 5), radius=1, fill="#719489", outline="#455654")
            d.line((x, y, x + 3, y), fill="#e0cfa6")
    return im


def gate():
    im, d = canvas(61, 49)
    # The closer hinge post and the far latch post define the actual opening.
    d.rectangle((55, 12, 59, 45), fill="#866977", outline="#4b4350")
    d.rectangle((54, 11, 60, 14), fill="#9b8288", outline="#554955")
    corners = [(6, 11), (32, 1), (32, 31), (6, 42)]
    d.polygon(corners, fill=(0, 0, 0, 0), outline=STEEL, width=2)
    mask, _ = canvas(61, 49)
    ImageDraw.Draw(mask).polygon([(8, 12), (30, 4), (30, 17), (8, 26)], fill="white")
    mesh, m = canvas(61, 49)
    for x in range(-36, 70, 5):
        m.line((x, 0, x + 27, 29), fill="#687572")
        m.line((x, 0, x - 25, 31), fill="#78827a")
    im.paste(
        mesh, (0, 0), Image.composite(mesh.getchannel("A"), Image.new("L", im.size), mask.getchannel("A"))
    )
    d.polygon([(6, 27), (32, 17), (32, 31), (6, 42)], fill="#8d9b97", outline="#505b5c")
    for y in (29, 33, 37):
        d.line((8, y, 30, y - 9), fill="#b6bab0")
        d.line((8, y + 1, 30, y - 8), fill="#758380")
    d.line([(6, 11), (32, 1), (32, 31)], fill="#978576")
    for y in (28, 38):
        d.point((9, y), fill="#605754")
    d.rectangle((1, 8, 6, 46), fill="#795867", outline="#453e46")
    d.rectangle((0, 7, 7, 10), fill="#a68488", outline="#53454d")
    for y in (16, 34):
        d.rectangle((4, y, 8, y + 3), fill="#bdad8e", outline="#736654")
    d.line([(30, 14), (33, 13), (34, 14), (34, 17), (31, 18)], fill="#535550")
    d.line((57, 16, 57, 26), fill="#ae9091")
    # Shorter residential uprights, a strike plate and worn zinc at the latch.
    d.rectangle((55, 29, 58, 33), fill="#695c60")
    d.line((55, 29, 57, 29), fill="#b8aa94")
    d.line((55, 38, 55, 43), fill="#a29a8c")
    d.rectangle((0, 45, 7, 47), fill="#726d65")
    d.line((1, 45, 5, 45), fill="#b0a58f")
    return im.resize((61, 37), Image.Resampling.NEAREST)


def stencil(small):
    if small:
        im, d = canvas(13, 8)
        gull(d, 0, 0, "#7b636c")
        d.point((1, 0), fill="#91847d")
        d.point((6, 5), fill="#8d797c")
        return im
    im, d = canvas(26, 16)
    gull(d, 0, 0, "#cbbf9f", 2)
    for x, y in ((1, 0), (3, 2), (7, 5), (17, 8), (23, 3), (11, 12)):
        d.point((x, y), fill=(0, 0, 0, 0))
    # Let the windbreak weave show through the few remaining thick strokes.
    for x, y in ((5, 4), (8, 7), (12, 10), (18, 6)):
        d.line((x, y, x + 1, y), fill="#a9a58f")
    return im.resize((21, 13), Image.Resampling.NEAREST)


def vest_chair():
    atlas = Image.open(HERE.parent / "residential/chair.png").convert("RGBA")
    im = atlas.crop((0, 0, atlas.width // 4, atlas.height))
    d = ImageDraw.Draw(im)
    d.polygon(
        [
            (12, 5),
            (15, 4),
            (17, 3),
            (22, 3),
            (25, 5),
            (27, 6),
            (25, 11),
            (26, 22),
            (23, 23),
            (17, 22),
            (12, 23),
            (11, 20),
            (12, 12),
            (10, 8),
        ],
        fill="#566173",
        outline="#363d48",
    )
    d.polygon([(14, 6), (17, 5), (22, 5), (25, 7), (21, 9), (16, 8)], fill="#748193")
    d.line([(14, 9), (18, 10), (23, 9)], fill="#414c5b")
    d.line([(12, 21), (17, 20), (22, 21), (24, 20)], fill="#9095a0")
    for i, row in enumerate(("##.....##", ".##...##.", "..##.##..", "...###...", "....#....")):
        for j, c in enumerate(row):
            if c == "#":
                d.point((14 + j, 11 + i), fill="#e0ceaa")
    d.line((13, 15, 13, 18), fill="#69798c")
    # The back yoke rests across the chair rail; one side folds behind the seat.
    d.polygon([(22, 6), (25, 6), (24, 13), (25, 18), (23, 20), (22, 16)], fill="#465365")
    d.line([(23, 7), (23, 11), (22, 14)], fill="#788598")
    d.line([(12, 20), (14, 20), (16, 19)], fill="#b39a7c")
    return im


def radio():
    im, d = canvas(19, 15)
    # The narrow top plane and feet sit on the near slat of the wooden seat.
    d.line([(3, 14), (15, 14), (18, 13)], fill=(71, 60, 54, 88))
    d.rounded_rectangle((3, 0, 15, 6), radius=2, fill="#565b61", outline="#42464d")
    d.rectangle((5, 2, 13, 5), fill=(0, 0, 0, 0))
    d.line((13, 1, 12, 3), fill="#c3b59a")
    d.polygon(
        [(0, 6), (2, 4), (16, 4), (18, 6), (18, 12), (16, 13), (1, 13), (0, 12)],
        fill="#555c62",
        outline="#40464b",
    )
    d.line((2, 5, 15, 5), fill="#8c908c")
    d.line((6, 6, 11, 6), fill="#b4a48a")
    for x in (1, 12):
        d.ellipse((x, 7, x + 5, 12), fill="#a29a83", outline="#494c51")
        d.ellipse((x + 1, 8, x + 4, 11), fill="#42464d")
        d.point((x + 2, 9), fill="#686a68")
    d.rectangle((7, 8, 11, 11), fill="#b69566", outline="#685847")
    d.line((8, 10, 10, 10), fill="#786550")
    d.point((3, 13), fill="#45474c")
    d.point((15, 13), fill="#45474c")
    return im


def posters(alternate):
    im, d = canvas(30, 19)
    edge, lip = "#806e60", "#cfb898"

    def sheet(points, fill):
        d.polygon(points, fill=fill, outline=edge)

    sheet([(1, 2), (12, 0), (13, 15), (3, 18)], "#e1c39c")
    sheet([(9, 3), (27, 2), (29, 13), (17, 16), (9, 15)], "#69808b" if not alternate else "#a98b6e")
    d.line([(20, 6), (21, 7), (26, 5)], fill="#d2bb9a")
    d.line([(19, 10), (25, 7)], fill="#d5c6a9", width=2)
    sheet([(2, 3), (16, 2), (17, 13), (4, 15)], "#d09a77" if not alternate else "#c7ad78")
    d.ellipse((5, 4, 13, 10), fill="#b76f57" if not alternate else "#7d647c")
    d.line([(4, 11), (8, 10), (12, 11), (15, 10)], fill="#ebd2a5")
    d.line([(5, 13), (9, 12), (13, 13)], fill="#778481")
    sheet(
        [(17, 8), (28, 9), (26, 18), (23, 17), (21, 18), (15, 16)],
        "#976d7a" if not alternate else "#7f718c",
    )
    d.ellipse((18, 10, 24, 16), fill="#574858")
    d.point((21, 13), fill="#e8c78f")
    for x, y in ((4, 2), (13, 1), (25, 2), (17, 8)):
        d.line((x, y, x + 2, y), fill=lip)
    if alternate:
        # Paste, torn stock and tape belong to the wall plane.
        stack, p = canvas(17, 24)
        p.polygon([(1, 2), (12, 1), (13, 16), (7, 17), (2, 15)], fill="#b7a48a")
        p.polygon([(2, 3), (13, 2), (14, 13), (3, 15)], fill="#ceae85", outline="#a28a72")
        p.polygon([(3, 8), (6, 7), (7, 5), (10, 5), (12, 4), (10, 7), (9, 8), (6, 9)], fill="#996a59")
        p.line([(4, 10), (7, 11), (12, 9)], fill="#efe0bd")
        p.line([(4, 12), (8, 13), (11, 11)], fill="#718486")
        p.polygon(
            [(4, 12), (16, 11), (15, 21), (12, 21), (11, 23), (9, 21), (3, 22)],
            fill="#927782",
            outline="#786772",
        )
        p.ellipse((6, 13, 13, 19), fill="#57505b")
        p.arc((7, 14, 12, 19), 170, 286, fill="#807680")
        p.point((10, 16), fill="#cebb93")
        p.line((2, 2, 5, 2), fill="#e0c9a3")
        p.line((13, 11, 15, 11), fill="#d2bd98")
        p.line((4, 20, 6, 20), fill="#baa5a1")
        return stack
    # Smaller flyers follow the plane of the angled tin gate leaf.
    sheet = im.resize((14, 7), Image.Resampling.NEAREST)
    slanted, _ = canvas(14, 11)
    for x in range(14):
        slanted.paste(sheet.crop((x, 0, x + 1, 9)), (x, 4 - round(4 * x / 13)))
    return slanted


def wear(path):
    im, d = canvas(52, 30)
    if path:
        # Worn concrete is discontinuous; its intact pavement joints show through.
        for pts in (
            [(2, 24), (8, 18), (19, 15), (24, 17), (14, 23), (6, 25)],
            [(20, 14), (27, 9), (34, 8), (33, 11), (24, 15)],
            [(34, 7), (42, 3), (49, 3), (45, 6), (38, 8)],
        ):
            d.polygon(pts, fill=(219, 201, 168, 100))
        d.line([(6, 22), (12, 19), (16, 18)], fill=(235, 214, 178, 85))
    else:
        for box, a, b in (
            ((0, -8, 46, 26), 28, 116),
            ((3, -7, 48, 28), 50, 119),
            ((14, -4, 59, 24), 25, 65),
        ):
            d.arc(box, a, b, fill=(103, 89, 76, 79))
        d.line([(11, 23), (14, 24), (18, 24)], fill=(225, 207, 175, 115))
    return im


def paving(garden):
    # Continue the same 64px stone repeat as HouseYards/GroveLane. Sample at
    # world phase so the join with Paving5030 has neither a gap nor a double seam.
    if garden:
        x0, y0, w, h = 4368, 43, 68, 76
        outline = [
            (0, 0),
            (19, 0),
            (22, 3),
            (54, 3),
            (55, 13),
            (57, 15),
            (56, 34),
            (51, 37),
            (51, 56),
            (47, 57),
            (48, 72),
            (44, 75),
            (0, 75),
        ]
        tint = (230, 221, 205)
    else:
        x0, y0, w, h = -2246, 4303, 73, 65
        outline = [
            (2, 1),
            (59, 0),
            (72, 0),
            (72, 64),
            (51, 64),
            (49, 62),
            (29, 62),
            (27, 64),
            (3, 64),
            (3, 52),
            (0, 49),
            (0, 29),
            (2, 27),
        ]
        tint = (197, 202, 198)
    tile = Image.open(HERE.parents[1] / "ground/sidewalk.png").convert("RGB")
    im, d = canvas(w, h)
    mask = Image.new("1", im.size)
    ImageDraw.Draw(mask).polygon(outline, fill=1)
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x, y)):
                rgb = tile.getpixel(((x + x0) % 64, (y + y0) % 64))
                im.putpixel((x, y), tuple(round(v * t / 255) for v, t in zip(rgb, tint)) + (255,))
    if garden:
        for pts in ([(53, 22), (50, 24), (49, 27)], [(46, 67), (43, 66), (42, 68)]):
            d.line(pts, fill="#b6aa91")
        for x, y in ((52, 15), (53, 27), (48, 54), (46, 70), (43, 74), (19, 75)):
            d.line((x, y, x + 1, y - 1), fill=(0, 0, 0, 0))
    else:
        d.line([(4, 49), (10, 47), (15, 47), (18, 44)], fill="#a59f90")
        d.line([(10, 48), (15, 48)], fill="#c7bdab")
        d.line([(49, 61), (50, 57), (54, 56)], fill="#a69e8c")
    return im


def bench_scuffs():
    im, d = canvas(44, 16)
    for x, y in ((4, 4), (5, 6), (6, 8), (33, 3), (34, 6)):
        d.line((x, y, x + 2, y + 1), fill=(118, 91, 75, 85))
    d.line([(8, 10), (10, 11), (12, 11)], fill=(210, 181, 153, 92))
    return im


def shadow(size, polygon):
    im, d = canvas(*size)
    d.polygon(polygon, fill=(49, 49, 61, 59))
    return im


def court_paint():
    # Reuse the gull stencil and the worn-paint reference on the actual court materials.
    # Each strip is drawn directly at floor resolution. Clear pixels reveal timber joints.
    sheet, d = canvas(192, 160)
    ochre = (213, 187, 118, 168)
    for x in (5, 111):
        d.line((x, 1, x, 48), fill=ochre, width=2)
        d.line((x, 48, x + (17 if x == 5 else -17), 48), fill=ochre, width=2)
    d.line((5, 2, 111, 2), fill=ochre, width=2)
    # Interrupted keel-shaped paint on the net yard's wooden deck.
    plum, pale = (89, 73, 94, 193), (229, 212, 173, 218)
    d.polygon([(8,74), (29,61), (64,61), (86,74), (66,85), (29,85)], fill=plum)
    d.line([(12,74), (30,64), (61,64)], fill=(201, 182, 155, 169))
    for j, row in enumerate(GULL):
        for x, cell in enumerate(row):
            if cell == '#':
                d.rectangle((28+3*x,66+2*j,30+3*x,67+2*j), fill=pale)
    for y in (68, 76, 84):
        d.line((7, y, 87, y), fill=(0, 0, 0, 0))
    # The club's tabletop court was marked on the planks in plum and chalk.
    for x, sign in ((2, 1), (148, -1)):
        for y, inward in ((95, 1), (154, -1)):
            d.line((x, y, x+sign*28, y), fill=(116, 83, 101, 176), width=2)
            d.line((x, y, x, y+inward*14), fill=(116, 83, 101, 163), width=2)
            d.line((x+sign*4, y+inward*4, x+sign*15, y+inward*4), fill=pale)
    gull(d, 68, 146, (109, 78, 95, 185))
    # Short losses follow the grain and traffic patches without covering bare wood.
    import random
    rng = random.Random(39)
    for top, bottom, right, count in ((1,49,114,85),(60,86,87,74),(94,156,151,78)):
        for _ in range(count):
            x, y = rng.randrange(right), rng.randrange(top, bottom)
            d.line((x, y, x+rng.randrange(1,6), y), fill=(0,0,0,0))
    sheet.save(HERE / "court_paint.png")


def build():
    rear, front = canopy()
    chair_shadows = Image.open(HERE.parent / "residential/chair_shadow.png").convert("RGBA")
    chair_shadow = chair_shadows.crop((0, 0, chair_shadows.width // 4, chair_shadows.height))
    layers = {
        "GaragePaving": paving(False),
        "GardenPaving": paving(True),
        "BenchWear": bench_scuffs(),
        "CanopyBack": rear,
        "CanopyFront": front,
        "CarSeat": bench(),
        "Spool": spool(False),
        "DominoSpool": spool(True),
        "Gate": gate(),
        "BoneGull": stencil(False),
        "PlumGull": stencil(True),
        "VestChair": vest_chair(),
        "ChairShadow": chair_shadow,
        "Radio": radio(),
        "ShowPosters": posters(False),
        "RecordPosters": posters(True),
        "DragWear": wear(False),
        "FootWear": wear(True),
        "CanopyShade": shadow((77, 34), [(0, 5), (65, 0), (76, 13), (75, 24), (14, 33), (2, 25)]),
        "SeatShade": shadow((58, 14), [(0, 3), (47, 0), (57, 5), (54, 11), (7, 13), (1, 9)]),
        "SpoolShade": shadow(
            (39, 14), [(0, 5), (8, 1), (27, 0), (38, 4), (37, 9), (25, 13), (8, 13), (1, 10)]
        ),
        "GateShade": shadow((42, 24), [(0, 19), (26, 2), (39, 0), (42, 2), (11, 23)]),
    }
    # Store tight regions in one lossless texture. Two transparent pixels keep
    # neighbouring regions separate on mobile.
    atlas = Image.new("RGBA", (256, 256))
    x = y = h = 0
    for name, im in sorted(layers.items(), key=lambda item: -item[1].height):
        if x + im.width > atlas.width:
            x = 0
            y += h + 2
            h = 0
        atlas.paste(im, (x, y))
        rects[name] = (x, y, *im.size)
        x += im.width + 2
        h = max(h, im.height)
    assert y + h <= atlas.height
    atlas.crop((0, 0, 256, y + h)).save(HERE / "yard_props.png")


rects = {}


class Courtyard:
    def __init__(self, name):
        self.name = name
        self.definitions = [
            '[ext_resource type="Texture2D" path="res://street_props/gang_yards/yard_props.png" id="art"]'
        ]
        self.nodes = [
            f'[node name="{name}" type="Node2D"]\ny_sort_enabled = true\ntexture_filter = 1\nz_index = 2'
        ]

    def sprite(self, name, layer, at, offset, z=2):
        x, y = at
        ox, oy = offset
        region = ", ".join(map(str, rects[layer]))
        self.nodes.append(
            f'[node name="{name}" type="Sprite2D" parent="."]\n'
            f'position = Vector2({x}, {y})\nz_index = {z - 2}\ntexture = ExtResource("art")\n'
            f"centered = false\noffset = Vector2({ox}, {oy})\nregion_enabled = true\n"
            f"region_rect = Rect2({region})"
        )

    def solid(self, name, points):
        coords = ", ".join(str(n) for xy in points for n in xy)
        self.nodes.extend(
            [
                f'[node name="{name}" type="StaticBody2D" parent="."]',
                (
                    f'[node name="Foot" type="CollisionPolygon2D" parent="{name}"]\n'
                    f"polygon = PackedVector2Array({coords})"
                ),
            ]
        )

    def rect(self, name, x, y, w, h):
        self.solid(name, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    def fixture(self, name, path, at):
        self.definitions.append(f'[ext_resource type="PackedScene" path="res://{path}" id="{name}"]')
        self.nodes.append(
            f'[node name="{name}" parent="." instance=ExtResource("{name}")]\n'
            f"position = Vector2({at[0]}, {at[1]})\nz_index = 0"
        )

    def save(self):
        (HERE / (self.name + ".tscn")).write_text(
            "\n\n".join(["[gd_scene format=3]", *self.definitions, *self.nodes]) + "\n"
        )


def shelter(g):
    g.sprite("SunShadow", "CanopyShade", (0, 0), (-34, -17), 1)
    g.sprite("DraggedSeat", "DragWear", (0, 7), (-22, -18), 1)
    g.sprite("Backcloth", "CanopyBack", (0, -17), (-35, -57))
    g.sprite("PaintedGull", "BoneGull", (0, -17), (-23, -27))
    g.fixture("SpareTire", "street_props/yard_life/UprightSpareTire.tscn", (23, -8))
    g.sprite("Flysheet", "CanopyFront", (0, 0), (-35, -74))
    for name, x, y in (
        ("Northwest", -32, -18),
        ("Northeast", 29, -18),
        ("Southwest", -34, -5),
        ("Southeast", 32, 0),
    ):
        g.rect(name, x, y, 4, 3)
    g.rect("RearWindbreak", -32, -18, 65, 3)
    g.sprite("CastShadow", "SeatShade", (-8, 3), (-25, -6), 1)
    g.sprite("SalvagedSeat", "CarSeat", (-8, 3), (-26, -30))
    g.rect("SeatFoot", -32, -3, 48, 9)
    g.sprite("Shade", "SpoolShade", (17, 23), (-16, -5), 1)
    g.sprite("DominoTable", "DominoSpool", (17, 23), (-18, -25))
    g.rect("TableFoot", 5, 18, 25, 9)


def sites():
    # Garage origin is the nearer canopy pole line. Sort the backcloth and roof
    # at their real feet so people can walk between the poles and the furniture.
    g = Courtyard("GarageHangout")
    g.sprite("ServiceSlab", "GaragePaving", (0, -27), (-36, 0), 1)
    shelter(g)
    # The west wall lantern on HeadlandGarage is 49px from the canopy centre.
    # Share the street lamps' dusk switch and small unshadowed light texture.
    g.definitions.append(
        '[ext_resource type="PackedScene" path="res://street_props/StreetLampLight.tscn" id="lantern"]'
    )
    g.nodes.append(
        '[node name="WestLanternPool" parent="." instance=ExtResource("lantern")]\n'
        "position = Vector2(49, -15)\ntexture_scale = 0.53\npeak_energy = 0.38"
    )
    g.save()

    h = Courtyard("GardenHangout")
    h.sprite("PatioExtension", "GardenPaving", (0, -16), (-10, 0), 1)
    h.sprite("EntryWear", "FootWear", (29, 23), (-24, -13), 1)
    h.sprite("SunShadow", "GateShade", (4, -13), (-1, -20), 1)
    h.sprite("SheetMetalGate", "Gate", (4, -13), (-2, -34))
    h.solid("OpenLeaf", [(4, -13), (8, -11), (36, -22), (34, -26)])
    h.rect("LatchPost", 57, -16, 6, 5)
    h.sprite("Shade", "ChairShadow", (-9, 42), (-19, -37), 1)
    h.sprite("DenimChair", "VestChair", (-9, 42), (-19, -37))
    h.rect("ChairFoot", -18, 37, 19, 10)
    h.sprite("CastShadow", "SpoolShade", (16, 48), (-15, -4), 1)
    h.sprite("CableDrum", "Spool", (16, 48), (-18, -25))
    h.rect("DrumFoot", 4, 43, 25, 9)
    h.sprite("FlyersOnTin", "ShowPosters", (4, -13), (9, -22))
    h.definitions.insert(
        0,
        '[ext_resource type="PackedScene" path="res://street_props/boundaries/SteelPaling.tscn" id="rail"]',
    )
    for name, x, half in (("SideRail", 77, False), ("HedgeReturn", 101, True)):
        h.nodes.append(
            f'[node name="{name}" parent="." instance=ExtResource("rail")]\n'
            f"position = Vector2({x}, -13)\nz_index = 0" + ("\nhalf_span = true" if half else "")
        )
    # Follow the edge of the existing porch from the house corner to the hinge.
    h.nodes.append(
        '[node name="HingeReturn" parent="." instance=ExtResource("rail")]\n'
        "position = Vector2(1, -65)\nz_index = 0\npiece = 1\nrun_modules = 3\nconnected_ends = 3"
    )
    h.save()

    f = Courtyard("ApartmentHangout")
    # Existing built-in benches are at (-60,-12) and (55,-12) inside the courtyard.
    f.sprite("GigPosters", "RecordPosters", (-93, 52), (-9, -34))
    f.sprite("DoorStencil", "PlumGull", (0, -27), (-8, -15))
    f.sprite("BenchScuffs", "BenchWear", (-60, -12), (-21, 0), 1)
    f.save()
    canopy = Courtyard("CardShelter")
    shelter(canopy)
    canopy.save()
    chair = Courtyard("JacketChair")
    chair.sprite("SunShadow", "ChairShadow", (0, 0), (-19, -37), 1)
    chair.sprite("Chair", "VestChair", (0, 0), (-19, -37))
    chair.rect("Feet", -9, -5, 19, 10)
    chair.save()
    table = Courtyard("DrumTable")
    table.sprite("SunShadow", "SpoolShade", (0, 0), (-15, -4), 1)
    table.sprite("Drum", "Spool", (0, 0), (-18, -25))
    table.rect("Foot", -12, -5, 25, 9)
    table.save()
    # The radio lives on this particular bench so its art follows bench damage.
    region = ", ".join(map(str, rects["Radio"]))
    (HERE / "BenchRadio.tscn").write_text(
        '[gd_scene format=3]\n\n[ext_resource type="Texture2D" path="res://street_props/gang_yards/yard_props.png" id="art"]\n\n'
        '[node name="BenchRadio" type="Sprite2D"]\ntexture_filter = 1\ntexture = ExtResource("art")\n'
        f"centered = false\nregion_enabled = true\nregion_rect = Rect2({region})\n"
    )


if __name__ == "__main__":
    build()
    court_paint()
    sites()
