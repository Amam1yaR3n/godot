"""Native security uniform, using patrol body cuts and the same dyeable faces."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
POLICE = HERE.parent / "police"
sys.path.insert(0, str(POLICE))
from draw_officers import BUILDS, VIEWS, draw_shirt, silhouette
from draw_armor import fit
from resident_sprite import pose

CLOTH = dict(
    C="#282f2b",
    c="#929e85",
    b="#acb49c",
    v="#687563",
    a="#4b5454",
    d="#22282c",
    plate="#394144",
    seam="#606868",
    patch="#1c2226",
    letter="#e0dfc8",
)
# A legible eleven-pixel abbreviation of the reference uniform's SECURITY tape.
SEC = ("11101110111", "10001000100", "11101110100", "00101000100", "11101110111")


def tape(draw, x, y):
    draw.rectangle((x - 1, y - 1, x + 11, y + 5), fill=CLOTH["patch"])
    for dy, row in enumerate(SEC):
        for dx, ink in enumerate(row):
            if ink == "1":
                draw.point((x + dx, y + dy), fill=CLOTH["letter"])


def jacket(spec, view):
    profile = spec["side" if view == "side" else "front"]
    hem = profile[-1][1]
    width = profile[-1][0]
    span = max(6, width - 2)
    marks = [
        ("b", [(-14, 3), (-3, 0), (-2, 5), (-11, 7)]),
        ("v", [(15, 3), (13, hem), (7, hem), (9, 6)]),
    ]
    if view == "side":
        marks += [
            ("d", [(-2, 1), (1, 1), (4, 5), (14, 5), (14, hem), (-9, hem), (-9, 8), (-4, 7)]),
            (
                "plate",
                [(-2, 3), (0, 3), (3, 7), (12, 7), (12, hem - 2), (-7, hem - 2), (-7, 9), (-2, 8)],
            ),
            ("seam", [(-6, 10), (0, 10)]),
            ("a", [(-4, 12), (1, 12), (1, 14), (-4, 14)]),
        ]
    else:
        marks += [
            (
                "d",
                [
                    (-span, 1),
                    (-span + 3, 1),
                    (-span + 3, 5),
                    (span - 3, 5),
                    (span - 3, 1),
                    (span, 1),
                    (span, 5),
                    (span + 2, 8),
                    (span + 1, hem - 2),
                    (-span - 1, hem - 2),
                    (-span - 2, 8),
                ],
            ),
            (
                "plate",
                [
                    (-span, 6),
                    (span, 6),
                    (span + 1, 9),
                    (span, hem - 3),
                    (-span, hem - 3),
                    (-span - 1, 9),
                ],
            ),
            ("a", [(-span, 2), (-span + 2, 2), (-span + 2, 5), (-span, 5)]),
        ]
        if view == "front":
            marks += [
                ("a", [(span - 2, 2), (span + 1, 2), (span + 1, 5), (span - 2, 5)]),
                ("seam", [(span - 2, 3), (span, 3)]),
            ]
            for x in (-span + 1, 2):
                marks += [
                    ("d", [(x, 14), (x + 3, 14), (x + 3, hem - 3), (x, hem - 3)]),
                    ("a", [(x, 14), (x + 3, 14)]),
                ]
        else:
            marks += [("seam", [(-span + 1, hem - 5), (span - 1, hem - 5)])]
    marks += [
        ("d", [(-16, hem - 2), (16, hem - 2), (16, hem), (-16, hem)]),
        ("a", [(-2, hem - 2), (1, hem - 2)]),
    ]
    return draw_shirt(silhouette(profile), marks, CLOTH)


def mark_shirt(shirt, view):
    draw = ImageDraw.Draw(shirt)
    if view == "side":
        # The radio sits above the moving hand. The antenna and grille read in profile.
        draw.line([(21, 5), (21, 8)], fill=CLOTH["patch"])
        draw.rectangle((20, 8, 24, 13), fill=CLOTH["patch"])
        draw.line([(21, 9), (23, 9)], fill="#a4ada6")
        draw.line([(21, 11), (23, 11)], fill=CLOTH["seam"])
    else:
        tape(draw, 19, 5)
    return shirt


def cap(view, eye_y, narrow):
    hat = Image.new("RGBA", (24, 32))
    d = ImageDraw.Draw(hat)
    edge, base, lit, brim = "#21232a", "#43454b", "#62656a", "#303239"
    left, right = (4, 18) if narrow else (2, 20)
    if view == "side":
        crown = [
            (2, 9),
            (2, 5),
            (4, 2),
            (8, 0),
            (12, 0),
            (16, 2),
            (18, 5),
            (18, 7),
            (22, 8),
            (23, 10),
            (15, 10),
            (12, 9),
            (6, 11),
            (3, 11),
        ]
    else:
        crown = [
            (left, 9),
            (left, 5),
            (left + 2, 2),
            (8, 0),
            (14, 0),
            (right - 2, 2),
            (right, 5),
            (right, 9),
            (right - 2, 10),
            (left + 2, 10),
        ]
    d.polygon(crown, fill=base, outline=edge)
    d.line([(left + 1, 6), (left + 2, 4), (7, 2), (9, 1)], fill=lit)
    if view == "side":
        d.polygon([(12, 8), (17, 6), (22, 8), (23, 10), (15, 10)], fill=brim, outline=edge)
        d.line([(13, 8), (17, 7), (20, 8)], fill=lit)
    elif view == "front":
        d.polygon(
            [(left + 1, 8), (7, 7), (15, 7), (right - 1, 8), (right - 2, 10), (left + 2, 10)],
            fill=brim,
            outline=edge,
        )
        d.line([(7, 8), (14, 8)], fill=lit)
        d.line([(8, 5), (12, 2), (15, 4)], fill="#b8bcb5")
        d.line([(10, 5), (12, 4)], fill="#8c9390")
    else:
        d.line([(11, 1), (11, 6)], fill=brim)
        d.rectangle((8, 7, 14, 10), fill=edge)
        d.line([(9, 8), (13, 8)], fill=lit)
    return hat.crop((0, 0, 24, 12)), eye_y - 12


def portraits():
    source = Image.open(POLICE / "portraits.png").convert("RGBA")
    palette = Image.open(POLICE / "broad/fall_parts.png").convert("RGBA")
    keep = {palette.getpixel((i, 64)) for i in range(7, 14)}
    eyes = palette.getpixel((13, 64))
    result = Image.new("RGBA", source.size)
    for row in range(source.height // 32):
        y0 = row * 32
        eye_y = next(
            y for y in range(32) if eyes in [source.getpixel((x, y0 + y)) for x in range(24)]
        )
        for i, view in enumerate(VIEWS):
            head = source.crop((24 * i, y0, 24 * i + 24, y0 + 32))
            head.putdata(
                [
                    p if p in keep else (0, 0, 0, 0)
                    for p in (head.getpixel((x, y)) for y in range(32) for x in range(24))
                ]
            )
            hat, top = cap(view, eye_y, row == 0)
            # Fill under the new curved brim where the original cap covered the hair.
            d = ImageDraw.Draw(head)
            for y in range(top + 7, eye_y):
                occupied = [x for x in range(24) if head.getpixel((x, y))[3]]
                if occupied:
                    for x in range(min(occupied), max(occupied)):
                        if not head.getpixel((x, y))[3]:
                            d.point(
                                (x, y), fill=palette.getpixel((8 if view == "back" else 12, 64))
                            )
            head.alpha_composite(hat, (0, top))
            result.paste(head, (24 * i, y0))
    result.save(HERE / "portraits.png")
    return result


def build():
    faces = portraits()
    (HERE / "armor").mkdir(exist_ok=True)
    vests = {
        f.parent.name: Image.open(f).convert("RGBA")
        for f in (HERE.parent / "armor").glob("*/vest.png")
    }
    outfits = {name: Image.new("RGBA", (144, 96)) for name in vests}
    for row, (kind, spec) in enumerate(BUILDS.items()):
        parts = Image.new("RGBA", (144, 65))
        source = Image.open(POLICE / "broad/fall_parts.png").convert("RGBA")
        parts.paste(source.crop((0, 64, 144, 65)), (0, 64))
        for i, key in enumerate("Ccbvad", 1):
            ImageDraw.Draw(parts).point((i, 64), fill=CLOTH[key])
        for i, view in enumerate(VIEWS):
            shirt = jacket(spec, view)
            head = faces.crop((24 * i, 32 * row, 24 * i + 24, 32 * row + 32))
            for name, vest in vests.items():
                armored = mark_shirt(fit(shirt, vest, i), view)
                outfits[name].paste(armored, (48 * i, 32 * row))
            mark_shirt(shirt, view)
            parts.paste(shirt, (48 * i, 0))
            parts.paste(head, (48 * i, 32))
            if kind == "broad":
                pose(shirt, head, 44 - shirt.height + 3 - 22).save(HERE / (view + ".png"))
        parts.save(HERE / (kind + ".png"))
    for name, sheet in outfits.items():
        sheet.save(HERE / "armor" / (name + ".png"))


if __name__ == "__main__":
    build()
