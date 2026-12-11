"""Shelf stock. Each row's picked state preserves its full row's footprint and anchor."""

from shelf_sets import SHELF_SETS
from pixel_parts import (
    Piece,
    canvas,
    native_frame,
    INK,
    TRIM,
    CREAM,
    FRAME,
    GLINT,
    CORAL,
    JADE,
    GOLD,
    PAPER,
    WOOD,
    OAK,
    BROWN,
    TEAL,
    RED,
    COAL,
    MOSS,
    LEAF,
    BLUE,
)


def stamp(rows, base, highlight, ink, accent):
    lines = rows.strip().split()
    img, d = canvas(max(map(len, lines)), len(lines))
    colors = {"e": ink, "m": base, "h": highlight, "p": PAPER, "a": accent, "d": INK}
    for y, line in enumerate(lines):
        for x, code in enumerate(line):
            if code in colors:
                d.point((x, y), colors[code])
    return img


def product_shapes():
    goods = {}

    def add(name, rows, base, highlight, ink, accent):
        goods[name] = stamp(rows, base, highlight, ink, accent)

    add(
        "WaterBottle",
        """
        ..eee.. ..aha.. ..ehe.. .ehmhe. ehhmmme ehmmmme
        epppppe eaaappe eaaaape ehmmmme ehmmmme .eeeee.
    """,
        BLUE,
        GLINT,
        FRAME,
        TEAL,
    )
    add(
        "SodaCan",
        """
        .eeeee. ehhpphe epmmhme emmmmme emmaame empaame emmpmme eehhhee .eeeee.
    """,
        CORAL,
        "#e6ad8f",
        RED,
        GOLD,
    )
    add(
        "GlassBottle",
        """
        ..eee.. ..aha.. ..eme.. ..eme.. ..ehe.. .ehmme. ehmmmme ehmmmme
        epppppe epaappe epapppe epppppe ehmmmme emmmmme .eeeee.
    """,
        LEAF,
        JADE,
        FRAME,
        RED,
    )
    add(
        "TallCarton",
        """
        .eeeeee. ehhhhhae .ehhhape ehppppae ehmmmmae ehmmmmae ehaaamae
        ehaapaae ehppppae ehmmmmae emmhhmae eeeeeeee
    """,
        MOSS,
        GLINT,
        LEAF,
        TEAL,
    )
    add(
        "FlatCarton",
        """
        .eeeeeeeeee. ehhhhhhhhhhe ehppppppppme emmaaaaammme emmmaapmmmme ehhhhhhhhhme eeeeeeeeeeee
    """,
        CORAL,
        OAK,
        BROWN,
        RED,
    )
    goods["StackedBoxes"], _ = canvas(*SHELF_SETS["StackedBoxes"][0])
    add(
        "SnackBag",
        """
        ehehehehe .ehhhhme. .ehhhmme. .emmmmme. ehmmppmhe ehmpppmme
        ehppmmaae ehmmmaaae emaaaaaae .ehhhhme. .eeeeeee.
    """,
        GOLD,
        "#ebc47e",
        BROWN,
        CORAL,
    )
    add(
        "HangingPouch",
        """
        .eeeeeee. .ehh.hhe. .eaaaame. eeeeeeeee emhpphmme emppppmme
        emmaammme emmaammme ehhhhhhme eeeeeeeee
    """,
        TEAL,
        GLINT,
        FRAME,
        CORAL,
    )
    add(
        "RolledPaperBag",
        """
        .eeeeeee. ehhhhhhme eeeeeeeee .ehhhhme. .ehhhmme. ehmmmmmae
        ehmpppmae ehmpppmae ehmmmmmae ehhhhhmme eeeeeeeee
    """,
        WOOD,
        OAK,
        BROWN,
        MOSS,
    )
    # Reuse the same food designs carried by characters on the island.
    for name, texture in [
        ("Sandwich", "sandwich"),
        ("Croissant", "croissant"),
        ("Milk", "bottled_milk"),
    ]:
        goods[name] = native_frame("characters/items/everyday/" + texture + ".png")
    goods["BookStack"], _ = canvas(*SHELF_SETS["BookStack"][0])
    goods["BookSpines"], _ = canvas(*SHELF_SETS["BookSpines"][0])
    add(
        "FaceCover",
        """
        eeeeeeeee ehhhhhhme ehpaahhme ehhaaaame ehhaaamme ehhmmmame
        ehmmmpmme epppmmmme emmmmmmme ehppppmme eeeeeeeee
    """,
        TEAL,
        GLINT,
        FRAME,
        GOLD,
    )
    add(
        "RecordSleeve",
        """
        eeeeeeeeeeee ehhhhhhhhhme ehmmeeeemmme emmeaaaememe emeaappaemme
        emeaappaemme emmeaaaemmme ehmmeeeemhme ehhhhmmmmhme eeeeeeeeeeee
    """,
        CORAL,
        OAK,
        RED,
        COAL,
    )
    add(
        "CoastPostcard",
        """
        eeeeeeeeeeeee epppppphpphpe epphhppahhhpe epmmhhpaapppe epaammhhhmmpe
        epmaaammmmmpe epppppppppppe eeeeeeeeeeeee
    """,
        TEAL,
        GLINT,
        FRAME,
        GOLD,
    )
    card = "eeeeeeeee eppp.pppe ehhhhhhme "
    add(
        "BatteryCard",
        card
        + """
        emmaammme epemmeppe epehheppe epehheppe epemmeppe epemmeppe
        epemmeppe epppppppe eeeeeeeee
    """,
        MOSS,
        GLINT,
        FRAME,
        CORAL,
    )
    add(
        "CableCard",
        card
        + """
        epppppppe eppdddppe epdpppdpe epdpdpdpe epdpppdpe
        eppdddppe eppppddpe ehhhhhhme eeeeeeeee
    """,
        BLUE,
        GLINT,
        FRAME,
        CORAL,
    )
    add(
        "KeyringCard",
        card
        + """
        eppdddppe epdpppdpe eppdddppe epppdpppe eppaaappe
        eppaapppe epppaappe ehhhhhhme eeeeeeeee
    """,
        CORAL,
        OAK,
        RED,
        GOLD,
    )
    add(
        "PumpBottle",
        """
        ..eeeee. ..ehehe. ....ee.. ...ehe.. .eehhee. ehhhhmme
        ehmmmmme ehmppmme empaapme emppppme ehmmmmme .eeeeee.
    """,
        TEAL,
        GLINT,
        FRAME,
        CORAL,
    )
    add(
        "FlatBottle",
        """
        ..eeee.. ..ehhe.. .eeeeee. ehhhhhme ehhmmmme eppppppe
        epaapppe epappppe ehmmmmme emmmmmme .eeeeee.
    """,
        CORAL,
        OAK,
        RED,
        GOLD,
    )
    add(
        "CreamJar",
        """
        .eeeeeee. ehhhhhhme eeeeeeeee ehpppphme emmmaamme emmmmmmme .eeeeeee.
    """,
        MOSS,
        GLINT,
        LEAF,
        TEAL,
    )
    goods["Towels"], _ = canvas(*SHELF_SETS["Towels"][0])
    add(
        "FoldedShirt",
        """
        ...eee..eee... .eehhheehhhee. ehhhmpddpmhhhe ehhmmmaammmhhe
        emmmmmammmmmme .eemmmammmmee. ..emmmammmme.. ..ehhhahhhhe.. ..eeeeeeeeee..
    """,
        BLUE,
        GLINT,
        FRAME,
        OAK,
    )
    goods["FabricRolls"], _ = canvas(*SHELF_SETS["FabricRolls"][0])
    add(
        "GiftBag",
        """
        ...eeee... ..e....e.. ..e....e.. .eeeeeeee. ehhhpphhme ehhmmmmmme
        ehmmmmmmme ehmmaammme ehmmaammme ehmmmmmmme ehhhhhhhme eeeeeeeeee
    """,
        WOOD,
        OAK,
        BROWN,
        TEAL,
    )
    add(
        "SleevedBox",
        """
        .eeeeeeeeeeee. ehhhhpppphhhhe ehhhhppapphhhe eeeeeppppeeeee emmmmppppmmmme
        emmmmppppmmmme eeeeeeeeeeeeee
    """,
        TEAL,
        GLINT,
        FRAME,
        CORAL,
    )
    add(
        "GiftBox",
        """
        ...ee.ee.. ...eaeae.. ..eeaaee.. .eeeaaeee. ehhhaahhhe ehhhaahhhe
        eeeeaaeeee emmmaaamme emmmaaamme emmmaaamme eeeeeeeeee
    """,
        CORAL,
        OAK,
        RED,
        GOLD,
    )
    return goods


ASSORTMENTS = {
    "Drinks": ["WaterBottle", "WaterBottle", "SodaCan", "SodaCan", "GlassBottle", "GlassBottle"],
    "Cartons": ["TallCarton", "TallCarton", "FlatCarton", "StackedBoxes"],
    "Packets": ["SnackBag", "SnackBag", "HangingPouch", "RolledPaperBag", "RolledPaperBag"],
    "Breakfast": ["Sandwich", "Croissant", "Milk", "Milk"],
    "Publications": ["BookStack", "BookSpines", "FaceCover", "FaceCover"],
    "Blisters": ["BatteryCard", "BatteryCard", "CableCard", "KeyringCard"],
    "Toiletries": ["PumpBottle", "FlatBottle", "FlatBottle", "CreamJar", "CreamJar"],
    "Textiles": ["Towels", "FoldedShirt", "FabricRolls"],
    "Gifts": ["GiftBag", "SleevedBox", "GiftBox", "GiftBox"],
}


def assortment(name, items, goods, picked):
    tray = name == "Breakfast"
    padding = 2 if tray else 0
    width = sum(goods[key].width for key in items) + len(items) - 1 + 2 * padding
    height = max(goods[key].height for key in items) + padding
    image, d = canvas(width, height)
    if tray:
        d.rounded_rectangle((0, height-5, width-1, height-1), 2, fill=CREAM, outline=TRIM)
    stock = []
    x = padding
    for index, key in enumerate(items):
        if not picked or index not in (1, 4):
            stock.append((key, x, height-padding-goods[key].height))
        x += goods[key].width + 1
    return Piece(name + ("Picked" if picked else "Full"), image, stock=tuple(stock))


def merchandise():
    goods = product_shapes()
    pieces = [Piece(name, img, stock=SHELF_SETS[name][1]) if name in SHELF_SETS
              else Piece(name, img) for name, img in goods.items()]
    for name, items in ASSORTMENTS.items():
        for picked in (False, True):
            pieces.append(assortment(name, items, goods, picked))
    return pieces
