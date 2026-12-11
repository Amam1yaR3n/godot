"""Local front-view variants of the existing clothesline, exchange table and carton.

Use the ShortClothesline and print/record references in yard_life/art and
shop_fittings/art, and the existing gang stencil. All additions are native pixels.
"""

from pathlib import Path

from draw_props import gull
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
PROPS = HERE.parent


def drying_line():
    # This courtyard uses the south-facing line. Keep the original clips, seams and pole anchors.
    source = Image.open(PROPS / "yard_life/ShortClothesline.png").convert("RGBA")
    cloth = source.crop((0, 0, source.width // 4, source.height))
    draw = ImageDraw.Draw(cloth)
    draw.rectangle((10, 25, 56, 42), fill=(0, 0, 0, 0))
    # The bottom hem follows the slack between three pegs. Two open folds read from the gate.
    sheet = [
        (9, 24),
        (18, 25),
        (28, 26),
        (38, 25),
        (42, 24),
        (43, 43),
        (37, 44),
        (29, 43),
        (20, 44),
        (10, 42),
    ]
    draw.polygon(sheet, fill="#956d7a", outline="#654c60")
    draw.line([(12, 40), (20, 42), (29, 41), (37, 42), (41, 41)], fill="#c49d98")
    draw.line([(17, 27), (19, 30), (20, 35)], fill="#805b70")
    draw.line([(37, 27), (34, 32), (34, 36)], fill="#ad8190")
    gull(draw, 20, 30, "#e0ccb0")
    draw.polygon(
        [(46, 25), (53, 23), (54, 36), (47, 37)], fill="#71898a", outline="#50676b"
    )
    draw.line([(48, 34), (52, 33)], fill="#c2baa2")
    for x, y in ((10, 23), (28, 25), (41, 23), (52, 23)):
        draw.rectangle((x, y, x + 1, y + 3), fill="#735c4e")
        draw.point((x, y), fill="#d7b58b")
    cloth.save(HERE / "line_cloth.png")
    source = Image.open(PROPS / "yard_life/ShortClothesline_shadow.png").convert("RGBA")
    shadow = source.crop((0, 0, source.width // 4, source.height))
    # Same near-vertical cast as the native wire and posts, using the yard renderer's sun projection.
    shade = ImageDraw.Draw(shadow)
    for outline in (sheet, [(46, 25), (53, 23), (54, 36), (47, 37)]):
        projected = []
        for x, y in outline:
            height = (49 - y) / 0.8
            projected.append((round(x + 0.098 * height), round(49 + 0.054 * height)))
        shade.polygon(projected, fill=(67, 61, 73, 69))
    shadow.save(HERE / "line_cloth_shadow.png")


def record_exchange():
    table = Image.open(PROPS / "community_life/ParkTableTennis.png").convert("RGBA")
    draw = ImageDraw.Draw(table)
    # Two offset piles leave the net upright. The sleeves lie flat on the green playing surface.
    for x, y, ink, cover in [
        (8, 12, "#514557", "#966c79"),
        (14, 14, "#67504d", "#c0946d"),
        (49, 12, "#435d63", "#779599"),
    ]:
        draw.polygon(
            [(x + 1, y + 1), (x + 16, y + 1), (x + 14, y + 9), (x - 1, y + 9)],
            fill="#57544e",
        )
        draw.polygon(
            [(x + 2, y), (x + 17, y), (x + 15, y + 7), (x, y + 7)],
            fill=cover,
            outline=ink,
        )
        draw.ellipse((x + 5, y + 1, x + 12, y + 5), fill="#4c4b51")
        draw.point((x + 9, y + 3), fill="#d4b989")
    draw.line((52, 18, 58, 18), fill="#d6c8a7")
    draw.rectangle((60, 18, 68, 23), fill="#b6a68c", outline="#796d62")
    draw.line((62, 20, 66, 20), fill="#796175")
    table.save(HERE / "exchange_top.png")


def carton_stencil():
    stamp = Image.new("RGBA", (17, 10))
    draw = ImageDraw.Draw(stamp)
    gull(draw, 1, 0, "#775265")
    draw.line((11, 8, 15, 8), fill="#886875")
    stamp.save(HERE / "crate_stamp.png")


if __name__ == "__main__":
    drying_line()
    record_exchange()
    carton_stencil()
