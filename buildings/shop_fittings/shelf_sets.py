"""Loose stock for the small shelf sets, drawn for two screen pixels per texel."""

from pixel_parts import Piece, canvas


# Outer dimensions and placements are in the existing shelf's world units.
# Place the top item last so its near edge covers the back of its support.
SHELF_SETS = {
    "StackedBoxes": ((12, 12), (
        ("OatPacketBox", 1, 7), ("TeaPacketBox", 0, 3), ("OatPacketBox", 1, 0),
    )),
    "BookStack": ((13, 12), (
        ("ClothboundAtlas", 1, 7), ("CoralFieldGuide", 0, 4), ("ClothboundAtlas", 2, 0),
    )),
    "BookSpines": ((13, 11), (
        ("SeaGreenVolume", 0, 1), ("CoralVolume", 4, 0), ("BlueVolume", 8, 1),
    )),
    "Towels": ((14, 11), (
        ("BlueHandTowel", 1, 6), ("CreamHandTowel", 0, 3), ("CreamHandTowel", 1, 0),
    )),
    "FabricRolls": ((14, 7), (
        ("RoseClothRoll", 0, 0), ("BlueClothRoll", 7, 0),
    )),
}


def packet_box(name, face, lid, end, ribbon):
    im, d = canvas(16, 8)
    edge = "#79664f"
    d.polygon([(0, 2), (2, 0), (14, 0), (15, 2), (15, 6),
               (14, 7), (1, 7), (0, 6)], face, edge)
    d.polygon([(1, 2), (3, 1), (13, 1), (14, 2)], lid)
    d.line((1, 3, 14, 3), end)
    d.line((13, 4, 13, 6), end)
    d.rectangle((3, 4, 9, 5), "#e6d4ad")
    d.line((4, 5, 7, 5), ribbon)
    d.point((11, 5), ribbon)
    return Piece(name, im, pixels_per_unit=1.5)


def closed_book(name, cover, light, binding):
    im, d = canvas(17, 7)
    d.polygon([(0, 3), (3, 0), (15, 0), (16, 1), (16, 5),
               (15, 6), (1, 6), (0, 5)], cover, binding)
    d.polygon([(2, 2), (4, 1), (15, 1), (14, 2)], light)
    d.line((2, 3, 14, 3), cover)
    d.line((3, 4, 15, 4), "#eddbb5")
    d.line((3, 5, 14, 5), "#c6b99b")
    d.point((1, 4), light)
    return Piece(name, im, pixels_per_unit=1.5)


def upright_book(name, width, height, cloth, light, binding, lean=0):
    im, d = canvas(width, height)
    r, b = width - 1, height - 1
    d.polygon([(0, 2), (1, 0), (r-lean, 0), (r, b-2),
               (r-1, b), (lean, b)], cloth, binding)
    d.line((1, 2, r-lean-1, 1), "#d7c9aa")
    d.line((1, 3, lean+1, b-2), light)
    for y in (5, b-3):
        start = 1 + round(lean * y / b)
        d.line((start, y, min(start+2, r-1), y), "#d8bd8e")
    return Piece(name, im, pixels_per_unit=1.5)


def hand_towel(name, cloth, lit, fold, hem):
    im, d = canvas(19, 7)
    d.polygon([(0, 3), (3, 0), (16, 0), (18, 2), (18, 5),
               (16, 6), (2, 6), (0, 5)], cloth, fold)
    d.polygon([(2, 2), (4, 1), (15, 1), (17, 2), (15, 3), (2, 3)], lit)
    d.line([(12, 1), (10, 3), (10, 4)], hem)
    d.line([(15, 3), (2, 3), (1, 4), (3, 5), (15, 5)], fold)
    d.line((3, 4, 14, 4), lit)
    return Piece(name, im, pixels_per_unit=1.5)


def cloth_roll(name, cloth, lit, edge):
    im, d = canvas(10, 10)
    d.polygon([(0, 5), (3, 1), (5, 0), (7, 0), (9, 2),
               (9, 5), (7, 8), (5, 9), (2, 9), (0, 7)], cloth, edge)
    d.line([(2, 4), (4, 2), (6, 1), (7, 1)], lit)
    d.polygon([(0, 5), (2, 3), (5, 3), (7, 5), (7, 7),
               (5, 9), (2, 9), (0, 7)], cloth, edge)
    d.line([(1, 6), (2, 5), (4, 4), (6, 5)], lit)
    d.line([(5, 7), (3, 7), (3, 6), (4, 6)], edge)
    return Piece(name, im, pixels_per_unit=1.5)


def shelf_parts():
    return [
        packet_box("OatPacketBox", "#c59c6c", "#e5c490", "#aa8058", "#af7450"),
        packet_box("TeaPacketBox", "#a4ac86", "#c5c6a0", "#829175", "#678575"),
        closed_book("ClothboundAtlas", "#688e86", "#a1b4a2", "#4b685f"),
        closed_book("CoralFieldGuide", "#bc806d", "#dcaa89", "#845f54"),
        upright_book("SeaGreenVolume", 6, 15, "#71988c", "#9cb7a1", "#526f64"),
        upright_book("CoralVolume", 6, 16, "#bd856d", "#dba68a", "#835f54"),
        upright_book("BlueVolume", 7, 14, "#7894a2", "#a5b4b6", "#506b75", lean=2),
        hand_towel("CreamHandTowel", "#d7c4a2", "#edddbb", "#a29179", "#aab8a1"),
        hand_towel("BlueHandTowel", "#7f9caa", "#a6bcc1", "#5a7680", "#ddd3b5"),
        cloth_roll("RoseClothRoll", "#c28676", "#dda78f", "#8d655c"),
        cloth_roll("BlueClothRoll", "#839daa", "#b1c1bd", "#607985"),
    ]
