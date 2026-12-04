"""Native-pixel weapon cases; all frames share a bottom-center placement anchor."""

from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
CELL = (46, 25)
SLATE = ("#404b50", "#63767a", "#7e9293", "#a9b9b1", "#516265")
PISTOL = (
    "..###########",
    "..###########",
    "...######....",
    "..###..#.....",
    "..#####......",
    ".###.........",
    ".###.........",
)


def case(width, height, palette):
    edge, body, lid, rim, seam = palette
    image = Image.new("RGBA", (width, height))
    d = ImageDraw.Draw(image)
    r, b = width - 1, height - 1
    lip = height - 10
    d.polygon(
        [
            (3, 0),
            (r - 3, 0),
            (r, 3),
            (r, b - 2),
            (r - 2, b),
            (2, b),
            (0, b - 2),
            (0, 3),
        ],
        fill=body,
        outline=edge,
    )
    d.polygon(
        [(4, 1), (r - 4, 1), (r - 1, 4), (r - 1, lip), (1, lip), (1, 4)], fill=lid
    )
    d.line((5, 1, r - 5, 1), fill=rim)
    d.line((2, lip - 1, r - 2, lip - 1), fill=rim)
    d.line((1, lip + 2, r - 1, lip + 2), fill=seam)
    for x, sign in [(1, 1), (r - 1, -1)]:
        d.polygon(
            [
                (x, 3),
                (x + 2 * sign, 1),
                (x + 5 * sign, 1),
                (x + 5 * sign, 3),
                (x + 2 * sign, 4),
                (x, 6),
            ],
            fill=seam,
        )
        d.point((x + 3 * sign, 2), fill=rim)
        d.rectangle(
            (min(x, x + 3 * sign), lip, max(x, x + 3 * sign), lip + 4), fill=seam
        )
        d.line((x, b - 4, x + 2 * sign, b - 2), fill=seam)
    # The two fasteners bridge the lid seam. A gap separates the handle from the case.
    for x in (7, r - 10):
        d.rectangle((x, lip, x + 3, lip + 6), fill="#645a40")
        d.rectangle((x + 1, lip + 1, x + 2, lip + 4), fill="#cbac69")
        d.line((x + 1, lip + 1, x + 2, lip + 1), fill="#f1dba2")
    mid = width // 2
    d.line(
        [(mid - 4, lip + 4), (mid - 4, b - 2), (mid + 4, b - 2), (mid + 4, lip + 4)],
        fill="#363d38",
    )
    d.line((mid - 3, b - 3, mid + 3, b - 3), fill=seam)
    left, top = (width - len(PISTOL[0])) // 2, max(2, (lip - len(PISTOL)) // 2)
    for y, row in enumerate(PISTOL):
        for x, pixel in enumerate(row):
            if pixel == "#":
                d.point((left + x, top + y), fill="#f1e1bd")
    return image


if __name__ == "__main__":
    frames = [
        case(44, 24, ("#434b3e", "#72765b", "#8a916e", "#b0b496", "#535c49")),
        case(36, 22, SLATE),
        case(34, 21, ("#5c5042", "#9a8165", "#b29877", "#d3bd98", "#78654f")),
    ]
    atlas = Image.new("RGBA", (CELL[0] * len(frames), CELL[1]))
    for index, frame in enumerate(frames):
        atlas.paste(
            frame,
            (CELL[0] * index + (CELL[0] - frame.width) // 2, CELL[1] - frame.height),
        )
    atlas.save(HERE / "cases.png")

    # Shopfronts have a shallower display window than the actual room shelves.
    case(27, 19, SLATE).save(HERE / "art/window_case.png")
    shelf = Image.new("RGBA", (42, 9))
    d = ImageDraw.Draw(shelf)
    for x in (5, 33):
        d.polygon([(x, 2), (x + 5, 2), (x + 1, 8), (x, 8)], fill="#635d4e")
        d.line((x + 1, 3, x + 1, 6), fill="#97836b")
    d.rectangle((0, 0, 41, 3), fill="#b59b77", outline="#776d5b")
    d.line((1, 0, 40, 0), fill="#d0bd99")
    shelf.save(HERE / "shelf.png")
