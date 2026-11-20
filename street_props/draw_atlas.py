"""Regenerate the native-resolution street sprites with Python and Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw

atlas = Image.new("RGBA", (96, 96))
ink = "#82766d"
metal = "#bcae9e"
cream = "#fff0d5"
wood = "#e4b981"
wood_light = "#f0cb97"
wood_shade = "#c59968"

# Bench occupies the left 2 x 1 tiles. Its feet sit at (32, 26).
draw = ImageDraw.Draw(atlas)
for x in (15, 45):
    draw.rectangle((x, 10, x + 2, 25), fill=ink)
    draw.line((x + 1, 11, x + 1, 24), fill=metal)

draw.rounded_rectangle((11, 8, 52, 13), radius=1, fill=ink)
draw.rectangle((12, 9, 51, 11), fill=cream)
draw.line((12, 12, 51, 12), fill="#dfccad")
draw.polygon([(12, 16), (51, 16), (53, 19), (53, 21),
               (10, 21), (10, 19)], fill=ink)
draw.polygon([(13, 17), (50, 17), (52, 19), (11, 19)], fill=wood_light)
draw.line((12, 19, 51, 19), fill=wood)
draw.line((11, 20, 52, 20), fill=wood_shade)

# Lamp uses a 1 x 3 region. The bottom center (16, 78) is its map anchor.
# Each symbol is one opaque pixel. Dots leave the atlas transparent.
lamp_colors = {
    "o": ink, "c": "#faecd3", "w": "#fffbef", "s": "#cec4d6",
    "a": "#a2b0b1", "m": "#b8b1a7", "h": "#dad3c4",
    "g": "#adb69e", "l": "#c7ccb5", "d": "#949f8c",
}
globe = [
    ".......oooooo.......",
    ".....ooccccccoo.....",
    "....occcccccccco....",
    "...occwwcccccccco...",
    "..occwwwwcccccccco..",
    ".occcwwwcccccccccco.",
    ".occwwwccccccccccco.",
    "occccccccccccccccsso",
    "occccccccccccccccsso",
    "occccccccccccccccsso",
    "occcccccccccccccssso",
    "occcccccccccccccssso",
    "occccccccccccccsssso",
    ".occccccccccccsssso.",
    ".occcccccccccssssso.",
    "..occccccccsssssso..",
    "...occcccssssssso...",
    "....occsssssssso....",
    ".....oossssssoo.....",
    ".......oooooo.......",
]
collar = ["oooooo", "oaaaao", ".oooo."]
shaft = ["ohmo"] * 37
# The cap and bottom lip bracket one broad sage enamel face.
base = [
    "..oooooo..",
    ".ollllllo.",
    "ooggggggoo",
    "olggggggdo",
    "olggggggdo",
    "ogggggggdo",
    ".oddddddo.",
    ".oooooooo.",
]

def draw_rows(rows, top):
    for y, row in enumerate(rows, start=top):
        left = 80 - len(row) // 2
        for x, pixel in enumerate(row, start=left):
            if pixel != ".":
                draw.point((x, y), fill=lamp_colors[pixel])
    return top + len(rows)

top = 10
for part in (globe, collar, shaft, base):
    top = draw_rows(part, top)
# Flower box in cell (0, 1). Its feet meet the ground at local (16, 28).
planter = Image.new("RGBA", (32, 32))
box = ImageDraw.Draw(planter)
for x in (4, 24):
    box.rectangle((x, 25, x + 3, 27), fill=ink)
    box.line((x + 1, 26, x + 2, 26), fill=wood_shade)

box.rectangle((2, 16, 29, 25), fill=ink)
box.rectangle((3, 18, 28, 24), fill="#d89c7e")
box.rectangle((5, 18, 26, 23), fill="#e8ae99")
box.line((5, 21, 26, 21), fill="#d39886")
box.rounded_rectangle((1, 13, 30, 17), radius=1, fill=ink)
box.rectangle((2, 14, 29, 15), fill=wood_light)
box.line((2, 16, 29, 16), fill=wood_shade)

# Overlapping foliage masses share a silhouette. Two small daisies break it.
foliage = [
    (2, 8, 11, 14), (6, 4, 15, 14), (12, 7, 20, 15),
    (18, 5, 25, 14), (22, 9, 29, 14),
]
for bounds in foliage:
    box.rounded_rectangle(bounds, radius=3, fill="#728a74")
for left, top, right, bottom in foliage:
    box.rounded_rectangle((left + 1, top + 1, right - 1, bottom - 1),
                          radius=2, fill="#97bd96")
box.line((8, 6, 10, 6), fill="#b7d4a6")
box.line((15, 8, 17, 8), fill="#b7d4a6")
for x, y in ((10, 9), (21, 10)):
    box.line((x - 2, y, x + 2, y), fill="#fff5db")
    box.line((x, y - 2, x, y + 2), fill="#fff5db")
    box.point((x, y), fill="#daa54f")

atlas.paste(planter, (0, 32))
atlas.save(Path(__file__).with_name("street_props.png"))
