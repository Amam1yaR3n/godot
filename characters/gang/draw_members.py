"""Draw the native, interchangeable gang wardrobe from the turn sheets in art/."""

import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
POLICE = HERE.parent / "police"
CROWD = HERE.parent / "crowd"
sys.path.insert(0, str(POLICE))
from draw_officers import BUILDS, VIEWS, silhouette, draw_shirt
from draw_armor import TORSO
from resident_sprite import pose

INK = dict(
    C="#30313d",
    c="#52596d",
    b="#768399",
    v="#41475a",
    a="#667086",
    d="#373b49",
    tee="#e1cfae",
    fold="#b8a58c",
    gold="#edc16d",
)
STYLES = ("shore_runner", "retired_dancer", "art_student", "florist")


def portraits(slots):
    catalog = json.loads((CROWD / "parts.json").read_text())
    styles = [entry["id"] for entry in catalog["parts"]]
    source = Image.open(CROWD / "heads.png").convert("RGB").getchannel("R")
    rows = len(catalog["faces"])
    sheets = {
        kind: Image.new("RGBA", (72, 32 * rows * len(STYLES))) for kind in ("band", "bare", "cap", "beanie")
    }
    for style, name in enumerate(STYLES):
        x = styles.index(name) * 24
        for face in range(rows):
            y = face * 96
            eyes = source.crop((x, y, x + 24, y + 32)).tobytes().index(13) // 24
            for col, view in enumerate(VIEWS):
                top = y + col * 32
                indexed = source.crop((x, top, x + 24, top + 32))
                head = Image.new("RGBA", indexed.size)
                head.putdata([slots[n] if n else (0, 0, 0, 0) for n in indexed.tobytes()])
                for kind, sheet in sheets.items():
                    portrait = head.copy()
                    if kind == "band":
                        draw_band(portrait, eyes - 4, view)
                    elif kind in ("cap", "beanie"):
                        draw_hat(portrait, eyes - 2, view, kind)
                    sheet.paste(portrait, (24 * col, 32 * (rows * style + face)))
    for kind, sheet in sheets.items():
        sheet.save(HERE / ("portraits.png" if kind == "band" else f"portraits_{kind}.png"))
    return sheets["band"]


def draw_hat(head, y, view, kind):
    left, _, right, _ = head.crop((0, y - 1, 24, y)).getbbox()
    left, right = max(1, left - 1), min(22, right)
    mid = (left + right) // 2
    # Hair beneath the band stays visible, including braids and curls.
    head.paste((0, 0, 0, 0), (0, 0, 24, y))
    d = ImageDraw.Draw(head)
    if kind == "cap":
        edge, base, light, seam = "#342c38", "#4e414c", "#695866", "#876079"
    else:
        edge, base, light, seam = "#553530", "#a45e47", "#c5815e", "#834934"
    crown = [
        (left, y),
        (left, y - 4),
        (left + 2, y - 7),
        (mid - 2, y - 9),
        (mid + 2, y - 9),
        (right - 2, y - 7),
        (right, y - 4),
        (right, y),
        (right - 4, y + 1),
        (left + 3, y + 1),
    ]
    d.polygon(crown, fill=base, outline=edge)
    d.line([(left + 2, y - 4), (left + 4, y - 6), (mid - 1, y - 7)], fill=light)
    if kind == "beanie":
        d.polygon(
            [(left - 1, y - 2), (mid, y - 4), (right, y - 3), (right + 1, y), (mid, y), (left, y + 2)],
            fill=base,
            outline=edge,
        )
        for x in range(left + 2, right, 3):
            band = y - 2 if x > left + 3 else y - 1
            d.line([(x, band), (x, band + 1)], fill=light)
    elif view == "side":
        brim = [
            (left + 4, y - 2),
            (left + 2, y),
            (max(0, left - 4), y + 2),
            (max(0, left - 4), y + 3),
            (left + 1, y + 3),
            (left + 6, y),
        ]
        d.polygon(brim, fill=seam, outline=edge)
        d.line([(mid - 2, y - 7), (mid, y - 5), (mid + 1, y - 2)], fill=light)
    elif view == "front":
        d.rectangle((mid - 3, y - 3, mid + 3, y), fill=edge)
        d.line([(mid - 2, y - 1), (mid + 2, y - 1)], fill=seam)
    else:
        d.polygon(
            [
                (left + 1, y - 1),
                (mid, y - 3),
                (right - 1, y - 1),
                (right - 3, y + 2),
                (mid - 2, y + 3),
                (left + 2, y + 2),
            ],
            fill=base,
            outline=edge,
        )
        d.line([(left + 3, y), (mid, y - 1), (right - 3, y)], fill=seam)


def draw_band(head, y, view):
    row = head.crop((0, y, 24, y + 1)).getbbox()
    left, right = max(0, row[0] - 1), min(23, row[2])
    edge, cloth, glint = "#492e46", "#8f486e", "#ba7393"
    draw = ImageDraw.Draw(head)
    draw.polygon(
        [
            (left, y),
            (left + 3, y - 2),
            (right - 3, y - 2),
            (right, y - 1),
            (right, y + 2),
            (right - 4, y + 1),
            (left + 2, y + 2),
            (left, y + 3),
        ],
        fill=cloth,
        outline=edge,
    )
    draw.line([(left + 2, y), (left + 5, y - 1), (left + 8, y - 1)], fill=glint)
    knot = {"back": (left + right) // 2, "side": max(left, 2), "front": min(right, 20)}[view]
    out = -1 if view == "side" else 1
    draw.polygon(
        [(knot, y + 1), (knot + 2 * out, y + 2), (knot + 3 * out, y + 6), (knot + out, y + 5)],
        fill=cloth,
        outline=edge,
    )
    if view == "back":
        draw.polygon(
            [(knot, y + 1), (knot - 1, y + 5), (knot - 4, y + 7), (knot - 3, y + 3)],
            fill=cloth,
            outline=edge,
        )
    draw.rectangle((knot - 1, y, knot + 1, y + 2), fill=edge)
    draw.point((knot, y + 1), fill=glint)


def denim(spec, view, palette):
    profile = spec["side" if view == "side" else "front"]
    hem = profile[-1][1]
    marks = [
        ("tee", [(-16, hem - 2), (16, hem - 2), (16, hem), (-16, hem)]),
        ("a", [(-15, hem - 4), (15, hem - 4)]),
        ("d", [(-15, hem - 3), (15, hem - 3)]),
    ]
    if view == "front":
        marks += [
            ("patch", [(5, 8), (8, 8), (7, 10), (5, 10)]),
            ("d", [(-5, 0), (5, 0), (4, hem - 2), (-4, hem - 2)]),
            ("tee", [(-4, 0), (4, 0), (3, hem - 2), (-3, hem - 2)]),
        ]
        for sign in (-1, 1):
            marks += [
                ("b", [(sign * 4, 1), (sign * 7, 2), (sign * 6, 5), (sign * 4, 7)]),
                ("d", [(sign * 4, 7), (sign * 6, 5)]),
                ("a", [(sign * 6, 9), (sign * 9, 9), (sign * 8, 11), (sign * 6, 11)]),
            ]
    elif view == "back":
        marks += [("v", [(-16, 3), (16, 3), (7, 6), (-7, 6)]), ("b", [(-7, 4), (0, 5), (7, 4)])]
    else:
        w = max(x for x, y in profile)
        marks += [
            ("b", [(-w + 1, 3), (-1, 2), (3, 4), (1, 5)]),
            ("a", [(-3, 7), (2, 7), (2, 10), (0, 11), (-3, 10)]),
            ("b", [(-3, 7), (2, 7)]),
            ("gold", [(1, 8), (1, 8)]),
            ("tee", [(w - 2, 6), (w, 5), (w, hem - 2), (w - 2, hem - 2)]),
        ]
    shirt = draw_shirt(silhouette(profile), marks, palette)
    if view == "back":
        gull(shirt)
    return shirt


def gull(shirt):
    # Broken feather tips and a hooked head keep the patch readable on denim and armor.
    rows = (
        "##.........##",
        ".###.....###.",
        "..###.#.###..",
        ".#####.####..",
        "...#######...",
        "....#####....",
        ".....###.....",
        ".....#.#.....",
    )
    draw = ImageDraw.Draw(shirt)
    for y, row in enumerate(rows):
        for x, ink in enumerate(row):
            if ink == "#":
                draw.point((18 + x, 7 + y), fill=INK["tee"])


# The six base inks are also stored in the fall-pose palette of each shirt.
SWATCHES = (
    (
        ("30313d", "52596d", "768399", "41475a", "667086", "373b49"),
        ("423536", "795d50", "a58b73", "61463f", "927666", "513d3f"),
    ),
    (
        ("492e37", "9e514b", "c07561", "813f42", "e7ceac", "683a45"),
        ("47343a", "9f7950", "bf9b65", "815d45", "eee0be", "644557"),
    ),
    (
        ("50404b", "dfcfb3", "ede0c7", "c5ac95", "764a68", "53394f"),
        ("332c41", "73546b", "8f7082", "61465e", "ead5ae", "d2b697"),
    ),
    (
        ("2e3738", "51665a", "738778", "425449", "8e637d", "354840"),
        ("303743", "596d80", "81919e", "455868", "c799ad", "3c4757"),
    ),
)
CREAM, PURPLE = "#ead3ad", "#985c83"


def shirt_for(style, spec, view, palette):
    if style == 0:
        return denim(spec, view, palette)
    side = view == "side"
    raw = spec["side" if side else "front"]
    # Longer straight sides on a jersey, gathered waistband on the shorter jacket.
    length = (0, -1, 2, 1)[style]
    profile = [
        (w + int(y >= 5 and style in (2, 3)), y + (length if i == len(raw) - 1 else 0))
        for i, (w, y) in enumerate(raw)
    ]
    hem = profile[-1][1]
    w = max(x for x, y in profile)
    marks = [("v", [(w - 3, 4), (w, 2), (w, hem), (w - 3, hem - 1)])]

    def stripe(color, y):
        marks.append((color, [(-20, y), (20, y)]))

    if style == 1:
        stripe("d", hem - 3)
        stripe("a", hem - 2)
        stripe("v", hem - 1)
        if view == "front":
            marks.append(("a", [(-9, 0), (0, 4), (9, 0), (0, 6)]))
        elif view == "back":
            marks.append(("a", [(-8, 1), (0, 3), (8, 1), (6, 3), (0, 4), (-6, 3)]))
        if view == "front":
            marks.append(("d", [(-1, 3), (1, 3), (1, hem - 1), (-1, hem - 1)]))
            for y in range(6, hem - 2, 4):
                marks.append(("a", [(0, y), (0, y)]))
            marks.append(("a", [(-w + 3, hem - 5), (-w + 5, hem - 8)]))
        elif side:
            marks += [("b", [(-4, 3), (0, 2), (3, 4)]), ("a", [(0, hem - 5), (3, hem - 8)])]
    elif style == 2:
        stripe("a", hem - 3)
        if not side:
            for sign in (-1, 1):
                marks.append(
                    (
                        "a",
                        [
                            (sign * (w - 3), 1),
                            (sign * (w - 3), 6),
                            (sign * w, 9),
                            (sign * w, 11),
                            (sign * (w - 5), 7),
                            (sign * (w - 5), 1),
                        ],
                    )
                )
            marks.append(("a", [(-5, 0), (0, 4), (5, 0), (5, 2), (0, 6), (-5, 2)]))
            number_top = hem - 12
            marks.append(
                (
                    "a",
                    [
                        (-3, number_top),
                        (4, number_top),
                        (4, number_top + 2),
                        (0, hem - 4),
                        (-3, hem - 4),
                        (1, number_top + 2),
                        (-3, number_top + 2),
                    ],
                )
            )
        else:
            marks.append(
                (
                    "a",
                    [
                        (-3, 0),
                        (-4, 5),
                        (-2, 8),
                        (1, 8),
                        (3, 5),
                        (3, 1),
                        (5, 1),
                        (5, 6),
                        (2, 10),
                        (-3, 10),
                        (-6, 6),
                        (-5, 1),
                    ],
                )
            )
    else:
        stripe("d", hem - 2)
        if view == "front":
            marks += [
                ("d", [(-7, 0), (0, 4), (7, 0), (5, 4), (0, 7), (-5, 4)]),
                ("b", [(-6, 0), (0, 3), (5, 1), (0, 5)]),
                (
                    "d",
                    [(-4, hem - 8), (4, hem - 8), (7, hem - 4), (5, hem - 3), (-5, hem - 3), (-7, hem - 4)],
                ),
                ("c", [(-3, hem - 7), (3, hem - 7), (5, hem - 4), (-5, hem - 4)]),
            ]
            for sign in (-1, 1):
                marks.append(("a", [(sign * 3, 5), (sign * 3, 10)]))
                marks.append(("tip", [(sign * 3, 10), (sign * 3, 11)]))
        elif view == "back":
            marks += [
                ("d", [(-w + 1, 1), (w - 1, 1), (w - 3, 6), (0, 12), (-w + 3, 6)]),
                ("b", [(-w + 2, 1), (w - 2, 1), (w - 4, 5), (0, 10), (-w + 4, 5)]),
                ("c", [(-w + 3, 4), (0, 6), (w - 4, 3), (0, 9)]),
            ]
        else:
            marks += [
                ("d", [(-w, 2), (1, 1), (3, 2), (-2, 6), (-w, 10)]),
                ("b", [(-w, 1), (0, 0), (2, 2), (-3, 4), (-w, 7)]),
                ("d", [(w - 2, hem - 8), (w - 4, hem - 5)]),
            ]
    shirt = draw_shirt(silhouette(profile), marks, palette)
    # Embroidered gull on the jacket; a tiny woven label on jersey and hood.
    draw = ImageDraw.Draw(shirt)
    if style == 1:
        x, y = (24, 7) if view == "back" else (24 if side else 28, 7)
        if view == "back":
            draw.line([(x - 5, y), (x - 3, y), (x, y + 3), (x + 3, y), (x + 5, y)], fill=CREAM, width=2)
        else:
            draw.line([(x - 2, y), (x - 1, y), (x, y + 2), (x + 2, y)], fill=CREAM)
    else:
        x = 24 if side else 24 + min(w - 4, 5)
        y = 6 if style == 2 and view != "side" else hem - 5
        if style == 2 and not side:
            x = 24 - min(w - 3, 6)
        draw.line([(x - 2, y), (x, y + 1), (x + 2, y - 1)], fill=PURPLE if style == 2 else CREAM)
    return shirt


def accessory(kind, spec, view):
    image = Image.new("RGBA", (48, 32))
    d = ImageDraw.Draw(image)
    side = view == "side"
    hem = spec["side" if side else "front"][-1][1]
    if kind == 1:
        if view == "front":
            path = [(19, 3), (21, 7), (24, 10), (27, 7), (29, 3)]
            d.line(path, fill="#89613b", width=2)
            d.line(path, fill="#edc477")
            d.polygon([(24, 9), (26, 11), (24, 14), (22, 11)], fill="#dab26a", outline="#88613e")
            d.point((24, 11), fill="#ffdd91")
        else:
            d.line([(19, 2), (24, 4), (29, 2)] if not side else [(24, 2), (28, 5), (29, 7)], fill="#cda363")
    elif kind == 2:
        start, end = ((17, 2), (28, hem - 3)) if view == "front" else ((30, 2), (19, hem - 3))
        if side:
            start, end = (23, 1), (25, hem - 3)
        d.line([start, end], fill="#49383a", width=3)
        d.line([start, end], fill="#96735a")
        if view != "back":
            x, y = end
            d.rounded_rectangle((x - 4, y - 4, x + 2, y + 1), radius=1, fill="#83604c", outline="#4c3838")
            d.line([(x - 3, y - 2), (x + 1, y - 2)], fill="#b18c65")
            d.point((x, y - 1), fill="#e1b870")
    elif kind == 3:
        if view == "front":
            shape = [(17, 1), (24, 4), (31, 1), (29, 5), (24, 10), (19, 6)]
        elif side:
            shape = [(18, 1), (25, 3), (30, 1), (30, 6), (28, 8), (23, 5), (18, 4)]
        else:
            shape = [(17, 1), (24, 3), (31, 1), (29, 5), (26, 5), (27, 8), (23, 6), (21, 7), (22, 5), (19, 5)]
        d.polygon(shape, fill="#93577d", outline="#58384f")
        d.line(shape[:3], fill="#c48ba5")
    return image


def armor_panel(shirt, vest, direction, style):
    left, top, right, bottom = shirt.getbbox()
    # Leave collar, side panels and hem in view around the equipped vest.
    side = VIEWS[direction] == "side"
    inset = 2 if side else (3 if style == 0 else 2)
    rect = tuple(value + (direction * 80 if i % 2 == 0 else 0) for i, value in enumerate(TORSO[direction]))
    start = 6 if style == 3 and VIEWS[direction] == "back" else 3
    layer = Image.new("RGBA", shirt.size)
    panel = vest.crop(rect).resize((right - left - 2 * inset, bottom - start - 4), Image.Resampling.NEAREST)
    layer.paste(panel, (left + inset, start))
    if VIEWS[direction] == "back" and style == 0:
        gull(layer)
    layer.putalpha(ImageChops.darker(layer.getchannel("A"), shirt.getchannel("A")))
    return layer


def build():
    source = Image.open(POLICE / "broad/fall_parts.png").convert("RGBA")
    default_palette = source.crop((0, 64, 144, 65))
    faces = portraits([default_palette.getpixel((i, 0)) for i in range(15)])
    vests = {p.parent.name: Image.open(p).convert("RGBA") for p in (HERE.parent / "armor").glob("*/vest.png")}
    overlays = {name: Image.new("RGBA", (144, 32 * 4 * 3)) for name in vests}
    garments = Image.new("RGBA", (144, 33 * 8 * 3))
    jewelry = Image.new("RGBA", (144, 32 * 4 * 3))
    for build_index, (name, spec) in enumerate(BUILDS.items()):
        atlas = Image.new("RGBA", (144, 65))
        atlas.paste(default_palette, (0, 64))
        for style, swatches in enumerate(SWATCHES):
            for dye, swatch in enumerate(swatches):
                palette = dict(INK, tip=CREAM, patch=PURPLE)
                palette.update(zip("Ccbvad", ["#" + s for s in swatch]))
                row = 33 * ((style * 2 + dye) * 3 + build_index)
                for slot, key in enumerate("Ccbvad", 1):
                    ImageDraw.Draw(garments).point((slot, row + 32), fill=palette[key])
                for col, view in enumerate(VIEWS):
                    shirt = shirt_for(style, spec, view, palette)
                    x = 48 * col
                    garments.paste(shirt, (x, row))
                    if dye == 0:
                        for model, vest in vests.items():
                            layer = armor_panel(shirt, vest, col, style)
                            overlays[model].paste(layer, (x, 32 * (style * 3 + build_index)))
                    if style == 0 and dye == 0:
                        for item in range(4):
                            layer = accessory(item, spec, view)
                            jewelry.paste(layer, (x, 32 * (item * 3 + build_index)))
                        head = faces.crop((col * 24, 32 * build_index, col * 24 + 24, 32 * (build_index + 1)))
                        atlas.paste(shirt, (x, 0))
                        atlas.paste(head, (x, 32))
                        if name == "broad":
                            pose(shirt, head, 44 - shirt.height + 3 - 22).save(HERE / (view + ".png"))
        atlas.paste(garments.crop((1, 33 * build_index + 32, 7, 33 * build_index + 33)), (1, 64))
        atlas.save(HERE / (name + ".png"))
    garments.save(HERE / "garments.png")
    jewelry.save(HERE / "accessories.png")
    for model, sheet in overlays.items():
        sheet.save(HERE / "armor" / (model + ".png"))


if __name__ == "__main__":
    build()
