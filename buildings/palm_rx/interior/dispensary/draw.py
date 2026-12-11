"""Native wall cabinets and individual shelf stock. See ../art/fittings/ for the three studies."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
URI = "res://buildings/palm_rx/interior/dispensary"
CASES = {
    "Palm": (95, "#83a38c", "#4b6b60"),
    "East": (94, "#91a88b", "#526e58"),
    "West": (113, "#b98a73", "#805849"),
    "Hospital": (101, "#94adb3", "#526e77"),
}
WOOD = "#ae805d"
SHADE = "#755640"
HONEY = "#d7a97a"
IVORY = "#ead7b7"


def cabinet(width, enamel, trim):
    w = width
    im = Image.new("RGBA", (w, 46))
    p = ImageDraw.Draw(im)
    for x in (9, w - 14):
        p.rounded_rectangle((x, 0, x + 4, 5), 1, fill="#c19a61", outline=SHADE)
        p.point((x + 2, 2), fill=SHADE)
    p.rectangle((3, 6, w - 4, 43), fill="#947052", outline=SHADE)
    for x in range(8, w - 5, 13):
        p.line((x, 8, x, 34), fill="#88684f")
    for x in (2, w - 7):
        p.rectangle((x, 7, x + 4, 43), fill=enamel, outline=trim)
        p.line((x + 1, 9, x + 1, 41), fill="#c2c8ab")
    p.polygon(
        [(3, 4), (w - 4, 4), (w - 1, 7), (w - 1, 8), (0, 8), (0, 7)],
        fill=WOOD,
        outline=SHADE,
    )
    p.line((3, 6, w - 4, 6), fill=HONEY)
    for y in (20, 32):
        p.polygon(
            [
                (7, y - 2),
                (w - 8, y - 2),
                (w - 6, y),
                (w - 6, y + 2),
                (5, y + 2),
                (5, y),
            ],
            fill=IVORY,
            outline=SHADE,
        )
        p.line((7, y, w - 8, y), fill="#f5e4c6")
    for index in range(3):
        left, right = 6 + index * (w - 12) // 3, 5 + (index + 1) * (w - 12) // 3
        p.rectangle((left, 36, right, 43), fill=WOOD, outline=SHADE)
        p.line((left + 2, 37, right - 2, 37), fill=HONEY)
        mid = (left + right) // 2
        p.rounded_rectangle(
            (mid - 4, 38, mid + 4, 41), 1, fill="#c99d5e", outline=SHADE
        )
        p.line((mid - 2, 39, mid + 2, 39), fill="#f5d696")
    p.rectangle((2, 43, w - 3, 45), fill=WOOD, outline=SHADE)
    return im


def vial():
    im = Image.new("RGBA", (9, 12))
    p = ImageDraw.Draw(im)
    p.polygon(
        [
            (2, 1),
            (6, 1),
            (6, 3),
            (8, 5),
            (8, 10),
            (7, 11),
            (1, 11),
            (0, 10),
            (0, 5),
            (2, 3),
        ],
        fill="#a26a3b",
        outline="#644a37",
    )
    p.rectangle((2, 0, 6, 2), fill=IVORY, outline="#897861")
    p.line((3, 1, 5, 1), fill="#f7e7ca")
    p.point((2, 4), fill="#d8a466")
    p.rectangle((1, 6, 6, 9), fill=IVORY)
    p.line((1, 8, 6, 8), fill="#739683")
    p.line((2, 10, 6, 10), fill="#bf894c")
    return im


def carton(stripe):
    im = Image.new("RGBA", (13, 9))
    p = ImageDraw.Draw(im)
    p.polygon(
        [(2, 0), (12, 0), (12, 6), (10, 8), (0, 8), (0, 2)],
        fill=IVORY,
        outline="#84725d",
    )
    p.line((2, 1, 10, 1), fill="#fff0ce")
    p.line((11, 2, 11, 6), fill="#b89f7d")
    p.line((10, 3, 10, 7), fill="#c9af90")
    p.rectangle((5, 2, 7, 7), fill=stripe)
    p.line((6, 1, 8, 1), fill=stripe)
    p.point((2, 5), fill="#63846c")
    p.point((3, 4), fill="#63846c")
    return im


def build():
    products = {
        "AmberVial": vial(),
        "GreenCarton": carton("#648c78"),
        "CoralCarton": carton("#b5735c"),
    }
    for name, im in products.items():
        im.save(HERE / (name + ".png"))
    for key, (width, enamel, trim) in CASES.items():
        name = key + "Dispensary"
        cabinet(width, enamel, trim).save(HERE / (name + ".png"))
        lines = ["[gd_scene format=3]", ""]
        for asset in (name, *products):
            lines.append(
                f'[ext_resource type="Texture2D" path="{URI}/{asset}.png" id="{asset}"]'
            )
        lines.extend(
            [
                "",
                f'[node name="{name}" type="Sprite2D"]',
                "centered = false",
                f'texture = ExtResource("{name}")',
            ]
        )
        for row, stock in enumerate(
            (
                ("AmberVial", "AmberVial", "GreenCarton", "CoralCarton", "AmberVial"),
                (
                    "GreenCarton",
                    "CoralCarton",
                    "AmberVial",
                    "GreenCarton",
                    "CoralCarton",
                ),
            )
        ):
            for i, product in enumerate(stock):
                x = 7 + i * (width - 27) // 4
                lines.extend(
                    [
                        "",
                        f'[node name="{product}{row + 1}_{i + 1}" type="Sprite2D" parent="."]',
                        f"position = Vector2({x}, {20 + 12 * row - products[product].height})",
                        "centered = false",
                        f'texture = ExtResource("{product}")',
                    ]
                )
        (HERE / (name + ".tscn")).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    build()
