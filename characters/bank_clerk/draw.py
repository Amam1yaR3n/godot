"""City Bank waistcoat, drawn on the teller's existing portrait and hand rig."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from characters.ferry_clerk.draw import design as clerk_design
from PIL import Image, ImageColor
from resident_sprite import VIEWS, draw_head, draw_shirt, export, silhouette

# Local garment pixels, measured from the shoulder line.
front = silhouette([(4, 0), (8, 1), (10, 4), (10, 8), (8, 15),
                    (9, 19), (6, 20), (3, 21), (0, 19)])
side = silhouette([(3, 0), (5, 2), (6, 5), (6, 10), (5, 15), (5, 20), (2, 21)])

palette = {
    "C": "#263d38", "c": "#446153", "b": "#5b7764", "v": "#354e44",
    "a": "#f1dfba", "d": "#b4a387", "linen": "#d7c6a6",
    "scarf": "#a65743", "fold": "#773e34", "brass": "#c39a5c", "glint": "#efd093",
}
marks = {
    "front": [
        ("b", [(-9, 3), (-5, 0), (-3, 0), (-5, 8), (-8, 15)]),
        ("v", [(9, 3), (10, 7), (8, 20), (3, 21), (6, 15)]),
        ("a", [(-10, 4), (-7, 1), (-8, 4), (-10, 7)]),
        ("linen", [(7, 1), (10, 4), (10, 7), (8, 4)]),
        # The collar sits over the shirt opening; the two green lapels meet below it.
        ("v", [(-6, 1), (6, 1), (4, 6), (0, 12), (-4, 7)]),
        ("linen", [(-5, 1), (5, 1), (3, 6), (0, 10), (-3, 6)]),
        ("a", [(-5, 1), (0, 2), (-3, 5)]),
        ("a", [(1, 2), (5, 1), (3, 5)]),
        ("fold", [(-1, 2), (1, 2), (2, 7), (0, 8), (-1, 6)]),
        ("scarf", [(-1, 2), (1, 2), (0, 4), (1, 6), (0, 7)]),
        ("v", [(0, 11), (0, 19)]),
        ("brass", [(0, 12), (0, 12)]), ("brass", [(0, 16), (0, 16)]),
        ("v", [(4, 7), (7, 7)]), ("brass", [(4, 6), (7, 6)]),
        ("glint", [(4, 6), (5, 6)]),
    ],
    "back": [
        ("b", [(-9, 3), (-5, 0), (5, 1), (1, 4), (-6, 5), (-9, 12)]),
        ("v", [(9, 4), (9, 18), (5, 20), (6, 13)]),
        ("a", [(-9, 3), (-7, 1), (-8, 4), (-10, 7)]),
        ("linen", [(7, 1), (10, 4), (10, 7), (8, 4)]),
        ("v", [(-5, 1), (5, 1), (4, 4), (-3, 4)]),
        ("linen", [(-5, 1), (5, 1), (4, 3), (-4, 3)]),
        ("v", [(-6, 14), (6, 14), (6, 15), (-6, 15)]),
        ("brass", [(-1, 14), (1, 14)]), ("brass", [(1, 14), (1, 15)]),
    ],
    "side": [
        ("b", [(-5, 3), (-2, 1), (3, 2), (1, 5), (-3, 6), (-5, 11)]),
        ("v", [(5, 6), (6, 6), (5, 20), (2, 21), (3, 14)]),
        ("a", [(0, 1), (4, 1), (5, 3), (3, 4)]),
        ("fold", [(4, 3), (6, 5), (5, 7)]),
        ("scarf", [(4, 3), (5, 5)]),
        ("v", [(-5, 14), (-2, 14)]),
    ],
}

if __name__ == "__main__":
    _, height, _, _, heads, resident_palette, hand_size = clerk_design()
    profiles = {"front": front, "back": front, "side": side}
    colors = {**resident_palette, **palette}
    export(__file__, height, profiles, marks, heads, colors, hand_size)

    # Keep the original waistcoat and portrait separate for the shared fall animation.
    parts = Image.new("RGBA", (144, 65))
    for row, view in enumerate(VIEWS):
        parts.paste(draw_shirt(profiles[view], marks[view], colors), (row * 48, 0))
        head = draw_head(heads[view].splitlines(), colors)
        parts.paste(head, (row * 48 + 12 - head.width // 2, 32 + 22 - 14))
    for slot, key in enumerate([*"CcbvadHhlJste", "brass"], 1):
        parts.putpixel((slot, 64), ImageColor.getcolor(colors[key], "RGBA"))
    parts.save(Path(__file__).with_name("fall_parts.png"))
