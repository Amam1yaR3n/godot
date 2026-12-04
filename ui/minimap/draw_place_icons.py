"""Draw the shared building badges for the overview and compact maps."""
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "art/place_icons.txt"
CELL = 22
COLUMNS = 8


def draw():
    designs = SOURCE.read_text().strip().split("\n\n")
    height = CELL * ((len(designs) + COLUMNS - 1) // COLUMNS)
    sheet = Image.new("RGBA", (CELL * COLUMNS, height))
    silhouettes = Image.new("RGBA", sheet.size)
    compact = Image.new("RGBA", sheet.size)
    rail_pen = ImageDraw.Draw(silhouettes)
    compact_pen = ImageDraw.Draw(compact)
    for index, block in enumerate(designs):
        header, *rows = block.splitlines()
        category = header.split()[2]
        width = max(map(len, rows))
        assert width <= CELL - 2 and len(rows) <= CELL - 2
        dx, dy = (CELL - width) // 2, (CELL - len(rows)) // 2
        pixels = {(x + dx, y + dy): c for y, row in enumerate(rows)
                  for x, c in enumerate(row) if c != "."}
        badge = Image.new("RGBA", (CELL, CELL))
        ImageDraw.Draw(badge).rounded_rectangle((0, 0, CELL - 1, CELL - 1), radius=5,
                                                fill=category, outline="#263039")

        badge_ink = {"#": "#fffaf0", "+": "#eddab6", "x": category}
        badge_pen = ImageDraw.Draw(badge)
        for point, color in pixels.items():
            badge_pen.point(point, badge_ink[color])
        x, y = index % COLUMNS * CELL, index // COLUMNS * CELL
        sheet.paste(badge, (x, y))
        # A freestanding coloured glyph with a one-pixel keyline on the compact radar.
        mask = Image.new("L", (CELL, CELL))
        pen = ImageDraw.Draw(mask)
        for point, ink in pixels.items():
            if ink != "x":
                pen.point(point, fill=255)
        outline = mask.filter(ImageFilter.MaxFilter(3))
        compact.paste("#26252c", (x, y, x + CELL, y + CELL), outline)
        tint = ImageColor.getrgb(header.split()[1])
        bright = tuple(round(c * 0.68 + 255 * 0.32) for c in tint) + (255,)
        compact.paste(bright, (x, y, x + CELL, y + CELL), mask)
        detail = tuple(round(c * 0.54) for c in tint) + (255,)
        for (px, py), ink in pixels.items():
            if ink == "+":
                compact_pen.point((x + px, y + py), fill=detail)
            if ink != "x":
                rail_pen.point((x + px, y + py), fill="white")
    compact.save(HERE / "compact_blips.png", optimize=True)
    sheet.save(HERE / "place_icons.png", optimize=True)
    silhouettes.save(HERE / "legend_symbols.png", optimize=True)


if __name__ == "__main__":
    draw()
