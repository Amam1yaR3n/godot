"""Native counter illustrations. Coordinates are art pixels on a common baseline."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PAPER, FOLD, KRAFT = "#e4cda0", "#bca079", "#947b60"
INK, METAL_EDGE = "#49443d", "#584a38"
BRASS = ("#916d47", "#bc945c", "#d8b374", "#f1d59a")
COPPER = ("#8c5d46", "#b67c52", "#d49c69", "#edbb86")
VERMILION = ("#884944", "#ac5850", "#c87360", "#df9477")
# Print, side panel, top of sleeve, and darker crease.
CARTONS = {
    "pistol": ("#678e81", "#506d64", "#96b1a0", "#405c54"),
    "revolver": ("#995e5a", "#764b49", "#bd8b77", "#67413e"),
    "smg": ("#748397", "#576779", "#a1acb5", "#495765"),
    "rifle": ("#87875a", "#6b6b4b", "#aaa77d", "#57583f"),
    "shell": ("#b7784e", "#945d43", "#ce9a69", "#78503c"),
}


def carton(d, kind, left, right, top, bottom):
    color, side, light, crease = CARTONS[kind]
    depth, rise = 11, 8
    d.polygon(
        [(left, top), (left + depth, top - rise), (right + depth, top - rise), (right, top)], PAPER, INK
    )
    d.line((left + depth + 1, top - rise + 2, right + depth - 5, top - rise + 2), "#f2dfb9")
    d.polygon(
        [(right, top), (right + depth, top - rise), (right + depth, bottom - rise), (right, bottom)],
        side,
        INK,
    )
    d.rectangle((left, top, right, bottom), color, INK)
    d.line((left + 2, top + 2, left + 2, bottom - 2), light)
    d.line((right + 2, top + 1, right + 2, bottom - 4), crease)
    d.line((left + 2, bottom - 2, right - 2, bottom - 2), crease)
    y = top + (bottom - top) // 2
    d.rectangle((left + 1, y - 6, right - 1, y + 6), PAPER)
    d.polygon(
        [
            (right + 1, y - 6),
            (right + depth - 1, y - rise - 5),
            (right + depth - 1, y - rise + 6),
            (right + 1, y + 6),
        ],
        FOLD,
    )
    # Printed twin peaks stay recognizable behind the loose samples.
    x = left + 8
    d.polygon(
        [
            (x, y + 3),
            (x + 9, y - 4),
            (x + 13, y - 1),
            (x + 18, y - 5),
            (x + 28, y + 3),
            (x + 18, y - 1),
            (x + 14, y + 3),
            (x + 10, y),
            (x + 6, y + 3),
        ],
        color,
    )
    # A small printed box seal and its folded return sit below the paper band.
    d.line((left + 5, y + 8, right - 3, y + 8), crease)
    d.line((right + 3, bottom - 6, right + depth - 2, bottom - rise + 2), crease)
    for x in range(right - 16, right - 5, 4):
        d.rectangle((x, y - 3, x + 1, y + 3), fill=color)
        d.point((x + 1, y - 4), fill=color)
    if kind == "smg":
        for x in (left + 4, right - 10):
            d.rectangle((x, top + 1, x + 5, bottom - 1), FOLD, crease)
            d.line((x + 1, top + 2, x + 1, bottom - 3), PAPER)
            d.polygon(
                [(x, top), (x + depth, top - rise), (x + depth + 5, top - rise), (x + 5, top)],
                KRAFT,
                crease,
            )
    elif kind != "revolver":
        x = (left + right) // 2 - 6
        d.polygon([(x, top), (x + 16, top), (x + 13, top + 4), (x + 3, top + 4)], FOLD, crease)
        d.line((x + 2, top, x + 14, top), PAPER)


def open_lid(d, left, right, y):
    # The inside flap and its folded triangular ears frame a short row of stock.
    d.polygon(
        [
            (left, y),
            (left - 4, y - 16),
            (left + 2, y - 21),
            (right - 3, y - 21),
            (right + 4, y - 14),
            (right + 6, y),
        ],
        "#ae7969",
        INK,
    )
    d.polygon(
        [(left + 4, y - 2), (left + 1, y - 16), (right - 4, y - 16), (right + 1, y - 2)],
        "#986655",
        "#765246",
    )
    d.line((left + 3, y - 18, right - 5, y - 18), "#d59c86")
    d.polygon([(left + 1, y), (left + 9, y - 5), (right + 4, y - 5), (right, y)], "#674b40", INK)
    for x in range(left + 10, right, 9):
        d.ellipse((x - 4, y - 8, x + 4, y - 2), COPPER[1], METAL_EDGE)
        d.line((x - 2, y - 6, x, y - 7), COPPER[3])


def cylinder(d, x, y, profile, palette, edge=METAL_EDGE):
    """Draw a hand-profiled silhouette with connected one-pixel edges and four metal planes."""
    for index, (b, rb) in enumerate(profile[1:]):
        a, ra = profile[index]
        for row in range(a, b + 1):
            r = round(ra + (rb - ra) * (row - a) / (b - a))
            d.line((x - r, y + row, x + r, y + row), edge)
            if row in (profile[0][0], profile[-1][0]) or r < 2:
                continue
            d.line((x - r + 1, y + row, x + r - 1, y + row), palette[0])
            d.line((x - r + 1, y + row, x + r // 3, y + row), palette[1])
            d.line((x - r + 2, y + row, x - 1, y + row), palette[2])
            if r >= 6:
                d.point((x - r + 3, y + row), palette[3])


def round_art(d, kind, x, base):
    # Each profile describes only the visible exterior of a stylized game item.
    heads = {
        "pistol": [(0, 2), (1, 4), (4, 6), (8, 8), (14, 8)],
        "revolver": [(0, 5), (1, 6), (4, 7), (11, 7)],
        "smg": [(0, 2), (2, 5), (5, 6), (11, 6)],
        "rifle": [(0, 1), (3, 2), (9, 3), (15, 5), (21, 5)],
        "shell": [(0, 6), (1, 9), (3, 10), (28, 10)],
    }
    lengths = {"pistol": 35, "revolver": 46, "smg": 29, "rifle": 61, "shell": 46}
    y = base - lengths[kind]
    head = heads[kind]
    cylinder(d, x, y, head, VERMILION if kind == "shell" else COPPER)
    shoulder = head[-1][0]
    r = head[-1][1]
    if kind == "shell":
        d.ellipse((x - 9, y, x + 9, y + 5), "#bc6c5c", "#854b44")
        for dx in (-5, 0, 5):
            d.line((x + dx, y + 1, x, y + 3), "#8b4d43")
        for dx in (-5, -1, 4, 7):
            d.line((x + dx, y + 9, x + dx, y + 25), "#a45249")
        d.line((x - 7, y + 7, x - 7, y + 23), VERMILION[3])
    if kind == "rifle":
        body = [(shoulder, 5), (shoulder + 5, 5), (shoulder + 10, 8), (lengths[kind] - 5, 8)]
        r = 8
    else:
        body = [(shoulder, r), (shoulder + 1, r + 1), (lengths[kind] - 5, r + 1)]
        r += 1
    cylinder(d, x, y, body, BRASS)
    seam = "#886946"
    d.line(
        (x - body[0][1] + 2, y + shoulder + 1, x + max(2, body[0][1] // 3), y + shoulder + 1), "#e5c589"
    )
    cylinder(d, x, base - 5, [(0, r - 1), (2, r - 1), (3, r + 1), (4, r + 1), (5, r)], BRASS)
    d.line((x - r + 2, base - 3, x + r - 2, base - 3), seam)
    d.line((x - r + 1, base - 1, x - 1, base - 1), BRASS[3])
    # Wrap the lip around the lower curve and keep the specular glint inside it.
    d.line(
        [(x - r, base - 6), (x - r + 3, base - 5), (x + r - 3, base - 5), (x + r - 1, base - 6)], seam
    )
    d.line(
        [(x - r + 1, base), (x - r + 4, base + 1), (x + r - 4, base + 1), (x + r - 1, base)], METAL_EDGE
    )
    if kind == "revolver":
        d.line((x - 4, y + 1, x + 3, y + 1), COPPER[3])
    if kind == "rifle":
        d.line(
            [(x - 4, y + shoulder + 5), (x - 6, y + shoulder + 9), (x - 4, y + shoulder + 8)], BRASS[3]
        )


def draw(kind):
    image = Image.new("RGBA", (144, 86))
    d = ImageDraw.Draw(image)
    # A common light and viewing angle, with different cartons and groupings.
    layouts = {
        "pistol": ((15, 79, 33, 73), [(83, 70), (107, 77)]),
        "revolver": ((14, 75, 40, 72), [(82, 72), (105, 77)]),
        "smg": ((10, 74, 32, 71), [(96, 60), (112, 64), (86, 74), (104, 78)]),
        "rifle": ((12, 76, 38, 73), [(84, 73), (107, 77)]),
        "shell": ((11, 74, 34, 73), [(81, 69), (109, 77)]),
    }
    bounds, samples = layouts[kind]
    carton(d, kind, *bounds)
    if kind == "revolver":
        open_lid(d, bounds[0] + 1, bounds[1], bounds[2] - 1)
    for x, base in samples:
        round_art(d, kind, x, base)
    image.save(HERE / (kind + ".png"))


if __name__ == "__main__":
    for kind in CARTONS:
        draw(kind)
