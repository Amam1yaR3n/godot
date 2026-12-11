"""Hand-pixelled repair marks blended into the opaque face that carries them."""


def mark(image, origin, x, y, pattern, colors):
    """Place a local pattern on an existing painted surface; preserve its silhouette."""
    for row, line in enumerate(pattern.split()):
        for col, key in enumerate(line):
            if key == ".":
                continue
            pos = (origin[0] + x + col, origin[1] + y + row)
            r, g, b, a = image.getpixel(pos)
            if not a:
                continue
            tint = colors[key]
            if isinstance(tint, int):
                color = tuple(max(0, min(255, v + tint)) for v in (r, g, b))
            else:
                color = tuple(bytes.fromhex(tint.lstrip("#")))
            image.putpixel(pos, (*color, a))


def chip(image, origin, x, y):
    mark(
        image,
        origin,
        x,
        y,
        "....hh.... ..hhss.... .hssbbb... hssbbbbhhh .bbbbbssbb ...bb...bb",
        {"h": 12, "s": "#a4937d", "b": "#b8a78c"},
    )


def rain(image, origin, x, y):
    mark(
        image,
        origin,
        x,
        y,
        "ddddddddd .ddDdd.dd .ddDdd.d. .ddDd..d. ..dDd..d. ..dDd.... ..dd..... ...d..... ...d.....",
        {"d": -9, "D": -15},
    )


def roof_felt(image, origin, x, y):
    # The tar seam follows the cut edge and stops where the overlapping strip begins.
    mark(
        image,
        origin,
        x,
        y,
        ".eeeeeeeeeeeeee..... ennnnnnnnnnnnnne.... ennnnnnnnnnnnnneeee. ennnnnnnnnnhhnnnnnne ennnnnnnnnnennnnnnne .ennnnnnnnnennnnnnne .eeeeeenneeeeeeeeeee",
        {"e": -13, "n": -9, "h": 1},
    )


def bakery_wall(image, origin):
    roof_felt(image, origin, -56, -103)
    rain(image, origin, -75, -103)
    chip(image, origin, -96, 10)
    # Replacement section and collars of the drain at the left return of the facade.
    mark(
        image,
        origin,
        -98,
        -24,
        ".sss. hllsd hllsd hllsd hllsd hllsd hllsd hllsd ccCCd hllsd hllsd hllsd hllsd hllsd hllsd hllsd hllsd hllsd ccCCd hnnSd hnnSd hnnSd hnnSd hnnSd ccCCd hllsd hllsd .hlsd ..hsd",
        {
            "s": "#847c6d",
            "l": "#aaa18a",
            "h": "#c3b89b",
            "d": -15,
            "c": "#847d6d",
            "C": "#6e7368",
            "n": "#a0aca0",
            "S": "#838e82",
        },
    )
    # A short strip of old stitching, crossing the faded fold of the cloth.
    mark(
        image,
        origin,
        -39,
        -17,
        ".sssssss. shhhhhhhS shshshshS shhhhhhhS .SSSSSSS.",
        {"s": -9, "h": 7, "S": -19},
    )


def worn_step(image, origin, x, y):
    mark(
        image,
        origin,
        x,
        y,
        "....hhhhhhhhh.... ..hhhlllllllhhh.. .hhhhlllllllhhhh. ....hhhhhhhhhh...",
        {"h": 6, "l": 11},
    )


def burger_wall(image, origin):
    # Factory red stocked twenty years apart, with the folded seam still intact.
    panel = ["nnnnnnnnnnnnnnn"] * 18 + ["eeeeeeeeeeeeeee", "..........hh..."]
    mark(image, origin, 73, -84, " ".join(panel), {"n": 7, "e": -10, "h": 7})
    mark(
        image,
        origin,
        -97,
        17,
        ".mmmmmmmm.. mBBBBBBBBm. .bbbbbbbb.. ....mmmmmmm ....mBBBbbm ....bbbbbbb",
        {"m": "#b39d81", "B": "#d4b593", "b": "#c3aa8c"},
    )
    # Adhesive on the inside of the plate glass. One corner still holds paper.
    mark(image, origin, 75, -6, ".sssss s....s s..... s....p .ssspp", {"s": 8, "p": "#c5bda1"})
    mark(image, origin, 56, 4, "s..... .s.... ..s... ..ss.. .s..s. ....s.", {"s": -14})
    rain(image, origin, -29, -34)


def market_wall(image, origin):
    # An old produce advert peeled back in two layers by the service meter.
    mark(
        image,
        origin,
        103,
        -15,
        ".sssssssssss. sbbaaaaaabbbs sbbaaaaaabbb. sbbbbbppbb... sbpppprrr.... srrrrrrr..... srr..rr...... .s....r......",
        {"s": -15, "b": "#ab997b", "a": "#cabb99", "p": "#c5b289", "r": "#b27c60"},
    )
    rain(image, origin, 96, 8)
    mark(image, origin, 91, 24, ".....gg.. .ggggGGgg gGGGGgggg", {"g": "#8a9775", "G": "#77866c"})
    chip(image, origin, 3, 16)
    roof_felt(image, origin, 78, -74)
    # Old vent opening filled with bricks, with two newer courses visible.
    mark(
        image,
        origin,
        105,
        5,
        ".mmmmmmmmm. mBBBBmBBBBm mmmmmmmmmmm mBBmBBBBmBm .mmmmmmmmm.",
        {"m": "#b4a384", "B": "#c7af88"},
    )


def workshop_wall(image, origin):
    # Cap a redundant vent with a screwed-on galvanised plate on the service pier.
    mark(
        image,
        origin,
        138,
        -12,
        ".eeeeeeeeeee. eohhhhhhhhhoe ennnnnnnnnnne ennnnnnnnnnne ennnnnnnnnnne eonnnnnnnnnoe .eeeeeeeeeee.",
        {"e": "#878b7c", "h": "#bdbeac", "n": "#a2a797", "o": "#6d786d"},
    )
    rain(image, origin, 139, -6)
    mark(image, origin, -77, 12, "d.... dd... .dd.. ..ds. ...ds ....d", {"d": -24, "s": -12})
    chip(image, origin, -79, 18)


def office_wall(image, origin):
    # Sun shadow of a removed hours board with two remaining screw holes.
    mark(
        image,
        origin,
        -149,
        -25,
        ".snnnnnnnnnnns. .nnnnnnnnnnnnn. .nnnnnnnnnnnnn. .nnnnnnnnnnnnn. .nnnnnnnnnnnnn. .nnnnnnnnnnnnn.",
        {"s": -23, "n": -8},
    )
    mark(image, origin, -116, 12, ".hh... .h.... h..... h....h ...hhh", {"h": 8})
    worn_step(image, origin, -105, 21)


def coffee_wall(image, origin):
    # New slats in the shutter beside the service hatch.
    mark(image, origin, -52, -8, "hhhhhhh bbbbbbb ....... hhhhhhh bbbbbbb", {"h": 14, "b": 6})
    chip(image, origin, -60, 14)
    rain(image, origin, -44, -68)
    mark(
        image,
        origin,
        -8,
        -24,
        ".ddddddddd. daaaaaaaaad daaaasaaaad .dadadadad. ..d.d.d.d..",
        {"a": "#c39a70", "d": "#ae8c68", "s": "#d5b485"},
    )
    # One short rust run at the bolt fastening the blade sign to the wall.
    mark(image, origin, 61, -21, "rr. .rr .r. .w. .w.", {"r": "#967c63", "w": "#ad9071"})
