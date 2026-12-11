"""Native pixel masters. Each symbol is one game pixel; periods are transparent."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ART = {}
INK = {
    "K": "#514943",
    "k": "#64574d",
    "M": "#856f58",
    "m": "#a18462",
    "T": "#ba9b71",
    "t": "#cbb187",
    "P": "#dac8a5",
    "p": "#e4d6b7",
    "R": "#8d4f43",
    "r": "#ae6752",
    "o": "#c68e52",
    "O": "#d5a760",
    "G": "#465d50",
    "g": "#5d7762",
    "L": "#859775",
    "l": "#a2ac84",
    "B": "#566666",
    "b": "#758a88",
    "a": "#a4b3a5",
    "A": "#c3c9b5",
    "D": "#424b46",
    "d": "#586559",
    "W": "#bcaea0",
    "w": "#9b9187",
}


def pixels(name, rows):
    lines = rows.split()
    img = Image.new("RGBA", (max(map(len, lines)), len(lines)))
    for y, line in enumerate(lines):
        for x, s in enumerate(line):
            if s != ".":
                img.putpixel((x, y), rgb(INK[s]))
    ART[name] = img


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip("#"))) + (255,)


def group(name, width, height, parts):
    img = Image.new("RGBA", (width, height))
    for key, x, y in parts:
        img.alpha_composite(ART[key], (x, y))
    ART[name] = img


pixels(
    "cup",
    """
    ....kkk
    ..kPPrPk
    .kPrRRRk
    kPkprRkk
    kMkPTkk
    .kPkk
""",
)
pixels(
    "cup_flat",
    """
    ..kkkkk
    kPPrrrPk
    .kTrRRk
    ..kPkk
""",
)
pixels(
    "lid",
    """
    ..kkk.
    .kPPPk
    kttttk
    .kkkk.
""",
)
pixels(
    "can",
    """
    ..GGGGG
    .aLlgagG
    BKaGgLBG
    BbaGGBG.
    .BBGG...
""",
)
pixels(
    "can_flat",
    """
    .BBGG..
    .aLBLGG
    BbGgLagG
    .BBGGGB.
""",
)
pixels(
    "bottle",
    """
    .....BB...
    ..BaaAaBB.
    BgBabAaabB
    .BBBbBBabB
    ....BBBbbB
    .......BB.
""",
)
pixels(
    "bottle_flat",
    """
    ..BB.aB...
    GbaBBaaBB.
    .BBbbaabBB
    ....BBBBB.
""",
)
pixels(
    "fries",
    """
    ..Mo.Mo.
    .MoOMOk.
    kRRrrRRk
    .rroRrk.
    .RrrrRk.
    ..RRRk..
""",
)
pixels(
    "wrapper",
    """
    ...kk..
    .kkPTk.
    kPrprPk
    .TPrTPk
    ..kkMk.
""",
)
pixels(
    "food_bag",
    """
    ..kk.kk.
    .kTPkPTk
    .kMkkTmk
    .kTtTmMk
    .kTrMmk.
    ..kkkk..
""",
)
pixels(
    "newspaper",
    """
    ...kkkkkk.
    ..kPpPtPtk
    ..kMPPMmtk
    .kPPTTtPPk
    kttMttMTkk
    .kkkkkkk..
""",
)
pixels(
    "flyer",
    """
    ...kkk.
    .kkPTtk
    kPrrTPk
    .ttPPk.
    ..kkk..
""",
)
pixels(
    "wet_paper",
    """
    ...www..
    .wwWwwww
    wWWWWwWw
    .wwwMww.
""",
)
pixels(
    "snag_bag",
    """
    ..m..M..
    ..t.Mt..
    ..Pmtk..
    .tPttM..
    .tPtPTm.
    .mtTTMTm
    ..mmMmm.
""",
)
pixels(
    "wet_bag",
    """
    ...m..m.
    ..TWmTW.
    .WTWWTm.
    ..mmWWMW
    ...mmmmm
""",
)
pixels(
    "butts",
    """
    ....M...
    .PTo...M
    .......P
    ..mw..To
""",
)
pixels(
    "cig_pack",
    """
    ..Mk...
    .kPTk..
    kPrTPk.
    krrrTk.
    .kTkk..
    ..k....
""",
)
pixels(
    "peel",
    """
    ...Mo..
    .Oo.Oo.
    OT..oM.
    .oOoo..
    ..MM...
""",
)
pixels(
    "leaf",
    """
    ..gL.
    .gllG
    gLlG.
    .Gg..
""",
)
pixels(
    "tomato",
    """
    ..rr...
    .rRoR..
    ..RRrr.
    ....rRr
""",
)
pixels(
    "carton",
    """
    ...kkkkkkkkkk..
    .kkTTttTTttTTkk
    kTmMTTmmmmkTTTk
    .kkTTTkkMMTkkk.
    kttkkkttTTmmmk.
    .kkTTTmmmmkkk..
    ...kkkkkkk.....
""",
)
pixels(
    "box_open",
    """
    ...kkk...kkkk...
    ..kTttkkkTttTk..
    .kTttTMMMTttTk..
    ..kkMMMMMMTkkk..
    ..kTkkMMkkTTTk..
    ..kTTTkkTtTTMk..
    ..kTrrTktTTTMk..
    ..kTrTTkTTMMk...
    ...kkTTkMMkk....
    .....kkkkk......
""",
)
pixels(
    "soggy_box",
    """
    ...kkk..kkk....
    .kkmtTkkTmmkk..
    kTmmMMMmMmmkkk.
    .kMMkkkMkkmMmk.
    .kmmTTmkkkMMMk.
    ..kmMmmmMmMMk..
    ...kkkkMkkk....
""",
)
pixels(
    "twine",
    """
    ....MmmM.
    .MmmM..mM
    mm....Mmm
    .MmmmMM..
""",
)
pixels(
    "driftwood",
    """
    ........kkk.
    .....kkkmmMk
    ..kkkTmmmkk.
    kktmmMkkk...
    .kkkkk......
""",
)
pixels(
    "kelp",
    """
    ......gL..
    ..GLgG.LgG
    GgG..ggG..
    ....GL....
""",
)
group("cup_lid", 15, 8, [("cup", 0, 0), ("lid", 9, 4)])
group("two_cans", 13, 8, [("can", 5, 0), ("can_flat", 0, 4)])
group("smoke", 15, 7, [("cig_pack", 0, 0), ("butts", 7, 3)])
group("sweep", 15, 9, [("leaf", 1, 0), ("peel", 5, 2), ("leaf", 10, 4)])
group("wrack", 33, 10, [("kelp", 1, 3), ("driftwood", 6, 0), ("twine", 15, 4), ("kelp", 22, 1)])

pixels(
    "sack",
    """
    .....GG.G....
    ....GlGgG....
    .....GTG.....
    ....GgdGG....
    ...GLLgGdG...
    ..GLggGdgGG..
    .GLLgGdggdGG.
    .GgGdgGggdDG.
    GgGdGGggGdDDG
    GgdGggGgdDDDG
    .GGGdddddDDG.
    ..GGGGGGGGG..
""",
)
pixels(
    "split_sack",
    """
    ....dGd..
    ...GgTg..
    ...GdGG..
    ..GgLdGG.
    .GgLgGDDG
    GgGggGPDG
    GdGgdPtDG
    .GGdDDDG.
    ..GGGGG..
""",
)
group("bags", 20, 15, [("sack", 0, 0), ("split_sack", 10, 6)])
pixels(
    "bottles",
    """
    ....GG....GG....
    ..GGgG.GG.GG....
    ..GgLg.gL.gG....
    .GgLLgGgLgGgG...
    BBBBBBBBBBBBBBB.
    BbbBbbBBBBbBbbBB
    .BBBBBBBBBBBBBB.
""",
)
pixels(
    "broom",
    """
    ........Mk
    ........Tk
    .......Mk.
    .......Tk.
    ......Mk..
    ......Tk..
    .....Mk...
    .....Tk...
    ....Mk....
    ....rk....
    ...rOrk...
    ..TtOTmk..
    .TtOmTTk..
    .tOTmTmMk.
    .mMmmmMMk.
""",
)
pixels(
    "pan",
    """
    ...BBBBBBBBB..
    ..BaDDDDDDDbB.
    .BbDDkkkkDDDBB
    .BbDMMkkDDDBB.
    ..BbbbbbbbbB..
    ...BBBBBBBB...
""",
)
pixels(
    "pot_ring",
    """
    ....mmmmmmm...
    ..mm.......mm.
    .mm.........mm
    .m..........mm
    ..mm.......mm.
    ....mmmmmmm...
""",
)
pixels(
    "mat",
    """
    ..MMMMMMMMMMMMMMMMMm.
    .MmmmmmmTtttTTmmMMMm.
    MmmmmTTttttTTmmmMMMm.
    .MMMMMMMMMMMMMMMMMM..
""",
)


def surface(name, size):
    image = Image.new("RGBA", size)
    ART[name] = image
    return ImageDraw.Draw(image)


# Most ground colours are transparent paint, so variations in the game's paving show through.
cut = (61, 65, 62, 71)
tar = (64, 69, 67, 59)
p = surface("trench", (68, 20))
p.polygon(
    [(0, 4), (44, 4), (45, 3), (66, 3), (66, 14), (65, 15), (37, 15), (36, 17), (2, 17), (1, 16)], tar, cut
)
p.line([(3, 16), (18, 16), (18, 15), (23, 15)], (161, 155, 137, 46))
ART["trench_v"] = ART["trench"].transpose(Image.Transpose.ROTATE_90)
p = surface("slab", (28, 16))
p.rectangle((1, 0, 27, 15), (236, 222, 195, 51))
p.line([(0, 0), (0, 15), (27, 15)], (111, 99, 84, 50))
p = surface("slab_crack", (23, 13))
p.line([(1, 0), (5, 2), (7, 2), (9, 5), (12, 5), (15, 8), (17, 8), (19, 11), (22, 12)], (91, 82, 70, 118))
p.line([(9, 5), (7, 7), (6, 7), (4, 9)], (99, 88, 75, 75))
p = surface("curb_chip", (18, 6))
p.polygon([(0, 1), (5, 1), (5, 2), (10, 2), (13, 0), (16, 0), (14, 3), (10, 4), (4, 4)], (114, 107, 93, 127))
p.line([(3, 4), (8, 5), (12, 5)], (234, 211, 177, 136))
p = surface("curb_scuff", (28, 6))
p.line([(1, 4), (7, 3), (18, 3), (25, 1)], (86, 81, 69, 98), 2)
p.line((7, 5, 16, 5), (86, 81, 69, 63))
p = surface("curb_new", (30, 6))
p.rectangle((0, 0, 29, 4), (238, 222, 196, 65))
p.line((0, 5, 29, 5), (104, 95, 85, 63))
p = surface("wheels", (33, 13))
for y in (2, 9):
    p.line([(1, y + 1), (9, y), (20, y), (28, y - 1)], (80, 79, 68, 55), 2)
    p.line((27, y - 1, 32, y - 1), (83, 79, 68, 30))
p = surface("bin_print", (36, 21))
p.rectangle((1, 2, 24, 14), (219, 209, 177, 53))
p.line([(24, 4), (27, 4), (33, 2)], (87, 85, 71, 64))
p.line([(23, 14), (27, 14), (34, 10)], (87, 85, 71, 67))
p = surface("oil", (28, 11))
p.polygon(
    [
        (1, 5),
        (6, 3),
        (9, 3),
        (11, 1),
        (18, 1),
        (21, 3),
        (26, 4),
        (23, 7),
        (18, 7),
        (16, 9),
        (8, 9),
        (6, 7),
        (1, 7),
    ],
    (75, 71, 58, 83),
)
p.polygon([(7, 5), (10, 3), (17, 3), (20, 5), (15, 6), (9, 7)], (67, 66, 57, 97))
p.line((23, 9, 26, 9), (77, 71, 60, 56))
p = surface("wash", (31, 15))
p.polygon(
    [
        (11, 1),
        (17, 1),
        (19, 4),
        (24, 5),
        (26, 8),
        (30, 9),
        (28, 12),
        (20, 12),
        (17, 14),
        (9, 13),
        (4, 11),
        (1, 9),
        (4, 7),
        (9, 5),
    ],
    (91, 103, 94, 68),
)
p.line([(8, 10), (12, 11), (18, 11)], (201, 205, 180, 85))
p = surface("sand", (24, 10))
p.polygon(
    [(1, 6), (8, 4), (12, 4), (16, 2), (19, 2), (22, 0), (22, 6), (15, 7), (14, 9), (6, 9)],
    (207, 174, 120, 113),
)
p.line((9, 6, 15, 5), (237, 208, 153, 127))
p = surface("shortcut", (51, 30))
p.polygon(
    [
        (1, 27),
        (7, 23),
        (11, 22),
        (14, 19),
        (20, 17),
        (24, 13),
        (30, 11),
        (33, 8),
        (40, 6),
        (43, 3),
        (50, 1),
        (47, 7),
        (42, 10),
        (37, 14),
        (31, 16),
        (28, 20),
        (20, 22),
        (17, 25),
        (8, 28),
    ],
    (154, 132, 94, 96),
)
p.line([(6, 26), (15, 22), (20, 19), (28, 15), (35, 11), (41, 9)], (191, 160, 113, 114), 2)
p = surface("worn_turf", (23, 12))
p.polygon(
    [(1, 6), (4, 3), (10, 3), (13, 1), (20, 2), (18, 5), (22, 5), (19, 9), (13, 9), (10, 11), (4, 10)],
    (157, 129, 88, 80),
)
p = surface("board", (35, 7))
p.rectangle((0, 0, 34, 6), (206, 170, 119, 121))
p.line((1, 0, 33, 0), (223, 195, 151, 139))
p.line((1, 6, 33, 6), (123, 100, 74, 95))
for x in (3, 31):
    p.point((x, 2), (93, 87, 75, 155))
    p.point((x, 4), (93, 87, 75, 142))
p = surface("drag", (32, 7))
for x, y, n in ((0, 4, 24), (5, 2, 26), (11, 6, 14)):
    p.line((x, y, x + n, y - 1), (101, 86, 69, 74))
pixels(
    "grass_crack",
    """
    ......g...
    ..l..gL...
    ...L.GL..l
    .l.GLgG.L.
    ..lgGgGL..
    mmMMggGmM.
""",
)
group("drain_leaves", 22, 9, [("leaf", 2, 2), ("leaf", 8, 0), ("wet_paper", 12, 3)])
group("coastal_drain", 24, 10, [("sand", 0, 0), ("kelp", 7, 3)])
group("tree_seam", 22, 12, [("slab_crack", 0, 0), ("grass_crack", 5, 0), ("leaf", 13, 5)])
p = surface("old_stripe", (37, 4))
p.rectangle((0, 1, 8, 2), (222, 209, 178, 105))
p.line((12, 1, 26, 1), (222, 209, 178, 82))
p.rectangle((29, 1, 36, 2), (222, 209, 178, 87))
p = surface("wheel_wear", (23, 5))
for x, y, n in [(0, 1, 6), (2, 2, 9), (8, 3, 5), (14, 1, 7), (16, 2, 4)]:
    p.line((x, y, x + n, y), (145, 160, 169, 210))
ART["wheel_wear_v"] = ART["wheel_wear"].transpose(Image.Transpose.ROTATE_90)

# A tyre beside an adult reaches the shin; the hollow bore stays open to the ground.
pixels(
    "tire",
    """
    ......KKKKKKK.....
    ....KKbbbBBBbKK...
    ...KbBbdDDDDbbBK..
    ..KbbDdKKKKDDBBBK.
    .KbbDK.....KDBbbBK
    .KbDK.......KDbBBK
    KBbDK.......KDbbBK
    KbbDK.......KDBbBK
    KBBbDK.....KDbBBBK
    .KBBbDKK.KKDbBbBK.
    .KbBbbDDKDDbBBbBK.
    ..KbbBbbbbbBBbBK..
    ...KBBbbBBBbBBK...
    ....KKbbBBbbKK....
    ......KKKKKK......
""",
)
group("tires", 29, 20, [("tire", 10, 0), ("tire", 0, 5)])
pixels(
    "crates",
    """
    ...BBBBBBBBBBBBBBBBB..
    ..BaabbBBBBBBBBBBbaaB.
    .BaBBGGbbbGGGBBbbBBbbB
    .BabGgGGlGggGBBbBBbBbB
    BBbGggGGLGggLGbbBBBbbB
    BaaabbbbaaaaaabbbbbbBB
    BbbBbbBBBBBBBBbbBBbbBB
    .BBBBBBBBBBBBBBBBBBBB.
    BaaaaabbbbaaaaabbbbaB.
    BbbBbBbbBBBBBBbBbbBbBB
    .BBBBBBBBBBBBBBBBBBBbB
    ..BaaabbbbbbaabbbbabB.
    ..BbBbbBbBBBbBbbBbBbB.
    ...BBBBBBBBBBBBBBBBB..
""",
)
p = surface("feet", (42, 30))
for x, y, a in ((1, 0, 88), (10, 8, 77), (19, 12, 65), (27, 19, 51), (36, 23, 38)):
    p.polygon([(x, y), (x + 2, y), (x + 3, y + 2), (x + 2, y + 3), (x, y + 3)], (81, 95, 88, a))
    p.line((x + 2, y + 5, x + 3, y + 5), (81, 95, 88, a))
    p.point((x + 3, y + 6), (81, 95, 88, a))
ART["drag_v"] = ART["drag"].transpose(Image.Transpose.ROTATE_90)


def atlas():
    # Extrude no edges; all regions use nearest filtering and a transparent gutter.
    sheet = Image.new("RGBA", (256, 512))
    x = y = row = 0
    rects = {}
    for name, im in ART.items():
        if name in {
            "sack",
            "split_sack",
            "bags",
            "carton",
            "soggy_box",
            "box_open",
            "crates",
            "bottles",
            "tires",
            "pan",
        }:
            shade = Image.new("RGBA", (im.width + 4, im.height + 2))
            ImageDraw.Draw(shade).ellipse(
                (3, im.height - 3, im.width + 3, im.height + 1), fill=(63, 54, 47, 55)
            )
            shade.alpha_composite(im, (1, 0))
            im = shade
        if x + im.width + 1 > sheet.width:
            x, y, row = 0, y + row + 1, 0
        sheet.alpha_composite(im, (x, y))
        rects[name] = (x, y, im.width, im.height)
        x += im.width + 1
        row = max(row, im.height)
    assert y + row <= sheet.height
    sheet.crop((0, 0, 256, y + row)).save(HERE / "wear.png")
    # Bond the caught handle to the actual mesh. Its impact pose can then carry the bag away.
    fence = Image.open(HERE.parent / "residential/fence.png").convert("RGBA")
    bag = ART["snag_bag"]
    for face, (dx, dy) in enumerate(((71, 36), (28, 36), (53, 25), (54, 43))):
        fence.alpha_composite(bag, (face * 110 + dx, dy))
    fence.save(HERE / "snagged_fence.png")
    return rects
